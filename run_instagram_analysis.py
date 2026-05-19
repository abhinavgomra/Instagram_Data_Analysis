"""Run Instagram analysis and export charts/CSVs for submission artifacts."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
FIG_DIR = OUT_DIR / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", palette="Set2")


def clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [
        c.strip().lower().replace(" ", "_").replace("/", "_").replace("__", "_")
        for c in df.columns
    ]
    return df


def add_datetime(df: pd.DataFrame, raw_col: str, dt_col: str) -> pd.DataFrame:
    if raw_col in df.columns:
        df[dt_col] = pd.to_datetime(df[raw_col], dayfirst=True, errors="coerce")
    return df


def main() -> int:
    tables = {}
    for csv_path in sorted(DATA_DIR.glob("*.csv")):
        tables[csv_path.stem] = clean_columns(pd.read_csv(csv_path))

    users = add_datetime(tables["users"], "created_time", "created_time_dt")
    photos = add_datetime(tables["photos"], "created_dat", "created_dt")
    likes = add_datetime(tables["likes"], "created_time", "created_time_dt")
    comments = add_datetime(tables["comments"], "created_timestamp", "created_time_dt")
    follows = add_datetime(tables["follows"], "created_time", "created_time_dt")
    photo_tags = tables["photo_tags"].copy()
    tags = add_datetime(tables["tags"], "created_time", "created_time_dt")

    for df, cols in [
        (users, ["id", "post_count"]),
        (photos, ["id", "user_id"]),
        (likes, ["user", "photo"]),
        (comments, ["id", "user_id", "photo_id", "hashtags_used_count"]),
        (follows, ["follower", "followee", "is_follower_active"]),
        (photo_tags, ["photo", "tag_id", "user_id"]),
        (tags, ["id"]),
    ]:
        for col in cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

    timestamp_audit = pd.DataFrame(
        {
            "table": ["users", "photos", "likes", "comments", "follows", "tags"],
            "unique_timestamps": [
                users["created_time_dt"].nunique(),
                photos["created_dt"].nunique(),
                likes["created_time_dt"].nunique(),
                comments["created_time_dt"].nunique(),
                follows["created_time_dt"].nunique(),
                tags["created_time_dt"].nunique(),
            ],
            "min_time": [
                users["created_time_dt"].min(),
                photos["created_dt"].min(),
                likes["created_time_dt"].min(),
                comments["created_time_dt"].min(),
                follows["created_time_dt"].min(),
                tags["created_time_dt"].min(),
            ],
            "max_time": [
                users["created_time_dt"].max(),
                photos["created_dt"].max(),
                likes["created_time_dt"].max(),
                comments["created_time_dt"].max(),
                follows["created_time_dt"].max(),
                tags["created_time_dt"].max(),
            ],
        }
    )

    fig, ax = plt.subplots(figsize=(8, 3.8))
    sns.barplot(data=timestamp_audit, x="table", y="unique_timestamps", hue="table", legend=False, ax=ax)
    ax.set_title("Timestamp variability by table")
    ax.set_ylabel("Unique timestamp values")
    ax.set_xlabel("")
    for i, v in enumerate(timestamp_audit["unique_timestamps"]):
        ax.text(i, v + 0.5, int(v), ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "01_timestamp_variability.png", dpi=140)
    plt.close(fig)

    follower_counts = (
        follows.dropna(subset=["follower", "followee"])
        .groupby("followee")["follower"]
        .nunique()
        .rename("follower_count")
    )
    following_counts = (
        follows.dropna(subset=["follower", "followee"])
        .groupby("follower")["followee"]
        .nunique()
        .rename("following_count")
    )

    likes_per_photo = likes.groupby("photo")["user"].count().rename("likes")
    comments_per_photo = comments.groupby("photo_id")["id"].count().rename("comments")
    hashtags_per_photo = photo_tags.groupby("photo").size().rename("hashtag_count")

    photo_metrics = photos.rename(columns={"id": "photo_id"})[
        ["photo_id", "user_id", "photo_type", "insta_filter_used", "created_dt"]
    ].copy()
    photo_metrics = (
        photo_metrics.merge(likes_per_photo, left_on="photo_id", right_index=True, how="left")
        .merge(comments_per_photo, left_on="photo_id", right_index=True, how="left")
        .merge(hashtags_per_photo, left_on="photo_id", right_index=True, how="left")
        .merge(follower_counts, left_on="user_id", right_index=True, how="left")
    )

    for col in ["likes", "comments", "hashtag_count", "follower_count"]:
        photo_metrics[col] = photo_metrics[col].fillna(0)

    photo_metrics["engagement_total"] = photo_metrics["likes"] + photo_metrics["comments"]
    photo_metrics["likes_per_follower_pct"] = np.where(
        photo_metrics["follower_count"] > 0,
        100 * photo_metrics["likes"] / photo_metrics["follower_count"],
        np.nan,
    )
    photo_metrics["comments_per_follower_pct"] = np.where(
        photo_metrics["follower_count"] > 0,
        100 * photo_metrics["comments"] / photo_metrics["follower_count"],
        np.nan,
    )
    photo_metrics["engagement_rate_pct"] = np.where(
        photo_metrics["follower_count"] > 0,
        100 * photo_metrics["engagement_total"] / photo_metrics["follower_count"],
        np.nan,
    )
    photo_metrics["hashtag_bucket"] = pd.cut(
        photo_metrics["hashtag_count"], bins=[-1, 0, 2, 4, 10], labels=["0", "1-2", "3-4", "5+"]
    )

    content_perf = (
        photo_metrics.groupby("photo_type")["engagement_rate_pct"]
        .agg(["count", "mean", "median"])
        .sort_values("mean", ascending=False)
    )
    fig, ax = plt.subplots(figsize=(7, 4))
    plot_df = content_perf.reset_index()
    sns.barplot(data=plot_df, x="photo_type", y="mean", hue="photo_type", legend=False, ax=ax)
    ax.set_title("Average engagement rate by content type")
    ax.set_ylabel("Engagement rate (% of followers)")
    ax.set_xlabel("Content type")
    for i, v in enumerate(plot_df["mean"]):
        ax.text(i, v + 0.2, f"{v:.2f}%", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "02_content_type_engagement.png", dpi=140)
    plt.close(fig)

    hashtag_perf = (
        photo_metrics.groupby("hashtag_bucket", observed=True)["engagement_rate_pct"]
        .agg(["count", "mean", "median"])
    )
    fig, ax = plt.subplots(figsize=(7, 4))
    plot_df = hashtag_perf.reset_index()
    sns.barplot(data=plot_df, x="hashtag_bucket", y="mean", hue="hashtag_bucket", legend=False, ax=ax)
    ax.set_title("Engagement rate by hashtag volume")
    ax.set_xlabel("Hashtag bucket per post")
    ax.set_ylabel("Engagement rate (% of followers)")
    for i, v in enumerate(plot_df["mean"]):
        ax.text(i, v + 0.2, f"{v:.2f}%", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "03_hashtag_bucket_engagement.png", dpi=140)
    plt.close(fig)

    tag_bridge = photo_tags.merge(tags[["id", "tag_text"]], left_on="tag_id", right_on="id", how="left")
    tag_freq = tag_bridge["tag_text"].value_counts().rename_axis("tag_text").reset_index(name="count")
    tag_eng = (
        tag_bridge.merge(photo_metrics[["photo_id", "engagement_rate_pct"]], left_on="photo", right_on="photo_id", how="left")
        .groupby("tag_text")["engagement_rate_pct"]
        .agg(["count", "mean"])
        .query("count >= 8")
        .sort_values("mean", ascending=False)
    )

    fig, ax = plt.subplots(figsize=(9, 5))
    plot_df = tag_freq.head(12).sort_values("count", ascending=True)
    ax.barh(plot_df["tag_text"], plot_df["count"], color="#4C78A8")
    ax.set_title("Top 12 hashtags by usage")
    ax.set_xlabel("Usage count")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "04_top_hashtags_usage.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    plot_df = tag_eng.head(12).sort_values("mean", ascending=True)
    ax.barh(plot_df.index, plot_df["mean"], color="#72B7B2")
    ax.set_title("Top hashtags by average engagement rate (min 8 uses)")
    ax.set_xlabel("Engagement rate (% of followers)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "05_top_hashtags_by_engagement.png", dpi=140)
    plt.close(fig)

    account_metrics = users[["id", "name", "created_time_dt", "post_count", "verified_status", "private_public"]].copy()
    account_metrics = (
        account_metrics.merge(follower_counts, left_on="id", right_index=True, how="left")
        .merge(following_counts, left_on="id", right_index=True, how="left")
    )

    agg_by_user = photo_metrics.groupby("user_id").agg(
        posts_in_dataset=("photo_id", "count"),
        avg_likes=("likes", "mean"),
        avg_comments=("comments", "mean"),
        avg_engagement=("engagement_total", "mean"),
        avg_engagement_rate=("engagement_rate_pct", "mean"),
        photo_share=("photo_type", lambda s: (s == "photo").mean()),
        video_share=("photo_type", lambda s: (s == "video").mean()),
        carousel_share=("photo_type", lambda s: (s == "carousel").mean()),
        filter_used_share=("insta_filter_used", lambda s: (s.astype(str).str.lower() == "yes").mean()),
    )
    account_metrics = account_metrics.merge(agg_by_user, left_on="id", right_index=True, how="left")

    for col in [
        "follower_count",
        "following_count",
        "posts_in_dataset",
        "avg_likes",
        "avg_comments",
        "avg_engagement",
        "avg_engagement_rate",
        "photo_share",
        "video_share",
        "carousel_share",
        "filter_used_share",
    ]:
        account_metrics[col] = account_metrics[col].fillna(0)

    snapshot_date = photos["created_dt"].max()
    account_metrics["account_age_days"] = (snapshot_date - account_metrics["created_time_dt"]).dt.days
    account_metrics["posts_per_30d"] = np.where(
        account_metrics["account_age_days"] > 0,
        account_metrics["post_count"] / account_metrics["account_age_days"] * 30,
        np.nan,
    )
    account_metrics["engagement_per_follower"] = np.where(
        account_metrics["follower_count"] > 0,
        account_metrics["avg_engagement"] / account_metrics["follower_count"],
        np.nan,
    )
    account_metrics["follower_following_ratio"] = np.where(
        account_metrics["following_count"] > 0,
        account_metrics["follower_count"] / account_metrics["following_count"],
        np.nan,
    )

    for col in ["engagement_per_follower", "posts_per_30d", "follower_following_ratio"]:
        account_metrics[f"{col}_pct_rank"] = account_metrics[col].rank(pct=True)
    account_metrics["growth_signal_score"] = (
        0.5 * account_metrics["engagement_per_follower_pct_rank"]
        + 0.3 * account_metrics["posts_per_30d_pct_rank"]
        + 0.2 * account_metrics["follower_following_ratio_pct_rank"]
    )

    fig, ax = plt.subplots(figsize=(7.5, 5))
    plot_df = account_metrics[account_metrics["posts_in_dataset"] > 0].copy()
    scatter = ax.scatter(
        plot_df["posts_per_30d"],
        plot_df["engagement_per_follower"],
        c=plot_df["growth_signal_score"],
        cmap="viridis",
        alpha=0.8,
    )
    ax.set_title("Growth proxy map: activity vs engagement efficiency")
    ax.set_xlabel("Posts per 30 days")
    ax.set_ylabel("Avg engagement per follower")
    plt.colorbar(scatter, ax=ax, label="Growth signal score")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "06_growth_proxy_scatter.png", dpi=140)
    plt.close(fig)

    unique_hours = photos["created_dt"].dt.hour.nunique()
    unique_weekdays = photos["created_dt"].dt.day_name().nunique()
    observed_hour = int(photos["created_dt"].dt.hour.mode().iat[0])
    observed_weekday = photos["created_dt"].dt.day_name().mode().iat[0]

    calendar = pd.DataFrame(
        {
            "day": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "primary_slot_ist": [f"{observed_hour:02d}:00-{(observed_hour + 1) % 24:02d}:00"] * 7,
            "secondary_test_slot_ist": [
                "12:30-13:30",
                "19:00-20:00",
                "12:30-13:30",
                "19:00-20:00",
                "12:30-13:30",
                "10:00-11:00",
                "18:30-19:30",
            ],
            "content_focus": [
                "Educational carousel",
                "Product photo",
                "Case-study carousel",
                "Team/behind-the-scenes photo",
                "Short video reel",
                "Community story + carousel",
                "Weekly recap video",
            ],
            "hashtag_target": ["3-5"] * 7,
        }
    )

    fig, ax = plt.subplots(figsize=(12, 3.2))
    ax.axis("off")
    tbl = ax.table(cellText=calendar.values, colLabels=calendar.columns, loc="center", cellLoc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    tbl.scale(1, 1.4)
    plt.title("Recommended weekly posting calendar (IST)", pad=12)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "07_recommended_calendar_table.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    photo_metrics.to_csv(OUT_DIR / "photo_metrics.csv", index=False)
    account_metrics.to_csv(OUT_DIR / "account_metrics.csv", index=False)
    content_perf.to_csv(OUT_DIR / "content_type_performance.csv")
    hashtag_perf.to_csv(OUT_DIR / "hashtag_bucket_performance.csv")
    tag_eng.reset_index().to_csv(OUT_DIR / "hashtag_engagement.csv", index=False)
    calendar.to_csv(OUT_DIR / "recommended_content_calendar.csv", index=False)
    timestamp_audit.to_csv(OUT_DIR / "timestamp_audit.csv", index=False)

    insights = {
        "dataset_rows": {
            "users": int(users.shape[0]),
            "photos": int(photos.shape[0]),
            "likes": int(likes.shape[0]),
            "comments": int(comments.shape[0]),
            "follows": int(follows.shape[0]),
        },
        "engagement_summary": {
            "avg_likes": round(float(photo_metrics["likes"].mean()), 3),
            "avg_comments": round(float(photo_metrics["comments"].mean()), 3),
            "avg_engagement_rate_pct": round(float(photo_metrics["engagement_rate_pct"].mean()), 3),
            "median_engagement_rate_pct": round(float(photo_metrics["engagement_rate_pct"].median()), 3),
        },
        "best_content_type_by_mean_engagement": str(content_perf.index[0]),
        "best_hashtag_bucket": str(hashtag_perf["mean"].idxmax()),
        "observed_baseline_slot": f"{observed_weekday} {observed_hour:02d}:00 IST",
        "schedule_confidence": "low" if unique_hours <= 1 or unique_weekdays <= 1 else "medium",
    }

    with open(OUT_DIR / "insights_summary.json", "w", encoding="utf-8") as f:
        json.dump(insights, f, indent=2)

    print("Analysis complete.")
    print("Outputs:", OUT_DIR)
    print("Key metrics:", json.dumps(insights["engagement_summary"], indent=2))
    print("Best content type:", insights["best_content_type_by_mean_engagement"])
    print("Best hashtag bucket:", insights["best_hashtag_bucket"])
    print("Observed slot:", insights["observed_baseline_slot"], "| confidence:", insights["schedule_confidence"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
