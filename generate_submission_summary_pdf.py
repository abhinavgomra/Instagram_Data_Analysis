"""Generate a one-page submission summary PDF with links, charts, and executive summary."""
from __future__ import annotations

import json
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "outputs"
FIG_DIR = OUT_DIR / "figures"
INSIGHTS_PATH = OUT_DIR / "insights_summary.json"


class SummaryPDF(FPDF):
    def header(self) -> None:
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 8, "Instagram Analysis - Submission Summary", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.cell(0, 5, "Alfido Tech | Kaggle dataset: bhanupratapbiswas/instgram", new_x="LMARGIN", new_y="NEXT")


def main() -> int:
    if not INSIGHTS_PATH.exists():
        raise FileNotFoundError("Run run_instagram_analysis.py first to generate insights_summary.json")

    with open(INSIGHTS_PATH, "r", encoding="utf-8") as f:
        insights = json.load(f)

    pdf = SummaryPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(10, 10, 10)
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()

    usable_w = pdf.w - pdf.l_margin - pdf.r_margin

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Notebook and Artifact Links", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(usable_w, 4.5, "- Notebook: internship/Zomato/instagram/instagram_data_analysis.ipynb", new_x="LMARGIN", new_y="NEXT")
    pdf.multi_cell(usable_w, 4.5, "- Strategy one-pager: internship/Zomato/instagram/Alfido_Instagram_Strategy_OnePager.pdf", new_x="LMARGIN", new_y="NEXT")
    pdf.multi_cell(usable_w, 4.5, "- GitHub repo link: <add after push>", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Executive Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(
        usable_w,
        4.5,
        (
            f"Average engagement rate: {insights['engagement_summary']['avg_engagement_rate_pct']:.2f}% "
            f"(median {insights['engagement_summary']['median_engagement_rate_pct']:.2f}%). "
            f"Best content type: {insights['best_content_type_by_mean_engagement']}. "
            f"Best hashtag bucket: {insights['best_hashtag_bucket']} hashtags/post."
        ),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.multi_cell(
        usable_w,
        4.5,
        (
            f"Observed baseline posting slot: {insights['observed_baseline_slot']} "
            f"(schedule confidence: {insights['schedule_confidence']}). "
            "Recommendation: keep this slot as control and run A/B tests on midday/evening windows."
        ),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Key Charts", new_x="LMARGIN", new_y="NEXT")

    left_img = FIG_DIR / "02_content_type_engagement.png"
    right_img = FIG_DIR / "03_hashtag_bucket_engagement.png"
    if left_img.exists() and right_img.exists():
        y = pdf.get_y() + 1
        pdf.image(str(left_img), x=10, y=y, w=92)
        pdf.image(str(right_img), x=108, y=y, w=92)
        pdf.set_y(y + 66)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Recommended Posting Plan", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(
        usable_w,
        4.5,
        "Primary daily slot: 08:00-09:00 IST; secondary test slots: 12:30-13:30 and 19:00-20:00 IST. "
        "Use 60/20/20 content mix (photo/carousel/video) and 3-5 hashtags per post.",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    out = ROOT / "Instagram_Task_Submission_Summary.pdf"
    pdf.output(str(out))
    print(f"Wrote: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
