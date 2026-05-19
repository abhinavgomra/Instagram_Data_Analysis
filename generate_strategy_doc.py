"""Generate one-page strategy document PDF for Alfido Tech Instagram analysis."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "outputs"
INSIGHTS_PATH = OUT_DIR / "insights_summary.json"
CALENDAR_PATH = OUT_DIR / "recommended_content_calendar.csv"
CONTENT_PATH = OUT_DIR / "content_type_performance.csv"
HASHTAG_PATH = OUT_DIR / "hashtag_bucket_performance.csv"


def load_artifacts() -> tuple[dict, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if not INSIGHTS_PATH.exists():
        raise FileNotFoundError(
            "Missing insights_summary.json. Run the notebook first (or execute it with nbconvert)."
        )

    with open(INSIGHTS_PATH, "r", encoding="utf-8") as f:
        insights = json.load(f)

    calendar = pd.read_csv(CALENDAR_PATH)
    content = pd.read_csv(CONTENT_PATH)
    hashtags = pd.read_csv(HASHTAG_PATH)
    return insights, calendar, content, hashtags


class OnePager(FPDF):
    def header(self) -> None:
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 8, "Alfido Tech | Instagram Strategy One-Pager", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.set_text_color(70, 70, 70)
        self.cell(0, 5, "Dataset: Kaggle bhanupratapbiswas/instgram | Objective: Engagement and growth", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(1)


def build_pdf(insights: dict, calendar: pd.DataFrame, content: pd.DataFrame, hashtags: pd.DataFrame) -> Path:
    pdf = OnePager(orientation="P", unit="mm", format="A4")
    pdf.set_margins(10, 10, 10)
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()
    usable_w = pdf.w - pdf.l_margin - pdf.r_margin

    avg_er = insights["engagement_summary"]["avg_engagement_rate_pct"]
    med_er = insights["engagement_summary"]["median_engagement_rate_pct"]
    best_type = insights["best_content_type_by_mean_engagement"]
    best_hash_bucket = insights["best_hashtag_bucket"]
    baseline_slot = insights["observed_baseline_slot"]

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Executive Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9.5)
    summary_lines = [
        f"- Average engagement rate: {avg_er:.2f}% (median {med_er:.2f}%).",
        f"- Best observed content type: {best_type}.",
        f"- Best hashtag intensity: {best_hash_bucket} hashtags/post.",
        f"- Baseline posting slot from data: {baseline_slot}.",
        "- Timestamp variability is low in this dataset; use baseline slot + A/B tests for final optimization.",
    ]
    for line in summary_lines:
        pdf.multi_cell(usable_w, 4.6, line, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Recommended Weekly Posting Plan (IST)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 8.8)

    # Compact table-like lines to keep the document to one page.
    for _, row in calendar.iterrows():
        txt = (
            f"{row['day'][:3]} | Primary {row['primary_slot_ist']} | "
            f"Test {row['secondary_test_slot_ist']} | {row['content_focus']} | #{row['hashtag_target']}"
        )
        pdf.multi_cell(usable_w, 4.3, txt, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Five Strategies to Increase Engagement", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    strategies = [
        "1. Run a 4-week posting-time A/B test (08:00 vs 12:30 vs 19:00 IST) with fixed content themes.",
        "2. Keep a 60/20/20 mix: photos (reach), carousels (education), videos (retention/storytelling).",
        "3. Use 3-5 focused hashtags per post; pair brand tags with one high-performing thematic tag cluster.",
        "4. Build weekly series formats (case study, product tip, customer result) to improve repeat engagement.",
        "5. Track per-post engagement rate and per-account growth score weekly; double down on top quartile formats.",
    ]
    for s in strategies:
        pdf.multi_cell(usable_w, 4.5, s, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 5, "Submission Links (update after GitHub push)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 8.5)
    pdf.multi_cell(
        usable_w,
        4.2,
        "- Notebook: internship/Zomato/instagram/instagram_data_analysis.ipynb",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.multi_cell(
        usable_w,
        4.2,
        "- Strategy PDF: internship/Zomato/instagram/Alfido_Instagram_Strategy_OnePager.pdf",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.multi_cell(
        usable_w,
        4.2,
        "- GitHub repo link: <add after push>",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    out_pdf = ROOT / "Alfido_Instagram_Strategy_OnePager.pdf"
    pdf.output(str(out_pdf))
    return out_pdf


def build_markdown(insights: dict, calendar: pd.DataFrame) -> Path:
    md_lines = []
    md_lines.append("# Alfido Tech Instagram Strategy (One Page)")
    md_lines.append("")
    md_lines.append("## Executive Summary")
    md_lines.append(
        f"Average engagement rate is **{insights['engagement_summary']['avg_engagement_rate_pct']:.2f}%** "
        f"(median **{insights['engagement_summary']['median_engagement_rate_pct']:.2f}%**). "
        f"Best content type by average engagement is **{insights['best_content_type_by_mean_engagement']}** and "
        f"best hashtag range is **{insights['best_hashtag_bucket']} hashtags/post**."
    )
    md_lines.append(
        f"Observed baseline posting slot is **{insights['observed_baseline_slot']}**. "
        "Because the dataset has low timestamp variability, time recommendations should be validated with A/B tests."
    )
    md_lines.append("")
    md_lines.append("## Recommended Posting Plan (IST)")
    md_lines.append("| Day | Primary Slot | Secondary Test Slot | Content Focus | Hashtag Target |")
    md_lines.append("|---|---|---|---|---|")
    for _, row in calendar.iterrows():
        md_lines.append(
            f"| {row['day']} | {row['primary_slot_ist']} | {row['secondary_test_slot_ist']} | {row['content_focus']} | {row['hashtag_target']} |"
        )
    md_lines.append("")
    md_lines.append("## 5 Strategies")
    md_lines.append("1. Run 4-week posting-time A/B tests across morning, noon, and evening windows.")
    md_lines.append("2. Keep a 60/20/20 content mix: photo/carousel/video.")
    md_lines.append("3. Use 3-5 targeted hashtags and rotate thematic clusters weekly.")
    md_lines.append("4. Launch recurring weekly series to drive repeat engagement.")
    md_lines.append("5. Review growth score weekly and scale the top-quartile formats.")
    md_lines.append("")
    md_lines.append("## Submission Links")
    md_lines.append("- Notebook: `instagram_data_analysis.ipynb`")
    md_lines.append("- Strategy PDF: `Alfido_Instagram_Strategy_OnePager.pdf`")
    md_lines.append("- GitHub repo: `<add-after-push>`")

    out_md = ROOT / "Alfido_Instagram_Strategy_OnePager.md"
    out_md.write_text("\n".join(md_lines), encoding="utf-8")
    return out_md


def main() -> int:
    insights, calendar, content, hashtags = load_artifacts()
    pdf_path = build_pdf(insights, calendar, content, hashtags)
    md_path = build_markdown(insights, calendar)
    print(f"Wrote: {pdf_path}")
    print(f"Wrote: {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
