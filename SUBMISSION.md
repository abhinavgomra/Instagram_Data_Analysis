# Task Submission - Instagram Data Analysis

## Deliverables Created
- Notebook: `instagram_data_analysis.ipynb`
- Analysis runner: `run_instagram_analysis.py`
- One-page strategy document (PDF): `Alfido_Instagram_Strategy_OnePager.pdf`
- One-page strategy document (Markdown): `Alfido_Instagram_Strategy_OnePager.md`
- Submission summary (PDF with chart screenshots): `Instagram_Task_Submission_Summary.pdf`
- Output charts and tables: `outputs/` and `outputs/figures/`

## Executive Summary
This analysis used the Kaggle `bhanupratapbiswas/instgram` dataset to evaluate engagement performance by content type, hashtag usage, and account-level growth proxies. The strongest observed content type is **photo**, and the best hashtag intensity is **5+ hashtags** in this dataset, with an average engagement rate near **82.97%**. Timestamp coverage is limited (posts/likes/comments share one recorded time), so the posting calendar uses the observed baseline slot (`Thursday 08:00 IST`) plus practical A/B test windows for optimization.

## Notebook and Artifact Links
- GitHub repository: `<https://github.com/abhinavgomra/Instagram_Data_Analysis>`
- Notebook path in repo: `internship/Zomato/instagram/instagram_data_analysis.ipynb`
- Strategy PDF path in repo: `internship/Zomato/instagram/Alfido_Instagram_Strategy_OnePager.pdf`
- Submission summary PDF path in repo: `internship/Zomato/instagram/Instagram_Task_Submission_Summary.pdf`
- Optional Google Drive link for large artifacts: `<ADD_DRIVE_LINK_IF_NEEDED>`

## Figures Included
- `outputs/figures/01_timestamp_variability.png`
- `outputs/figures/02_content_type_engagement.png`
- `outputs/figures/03_hashtag_bucket_engagement.png`
- `outputs/figures/04_top_hashtags_usage.png`
- `outputs/figures/05_top_hashtags_by_engagement.png`
- `outputs/figures/06_growth_proxy_scatter.png`
- `outputs/figures/07_recommended_calendar_table.png`

## Commands Used
From `internship/Zomato/instagram`:

```bash
/home/abhinavgomra/project/internship/Zomato/loan/.venv/bin/python build_instagram_notebook.py
MPLCONFIGDIR=/tmp /home/abhinavgomra/project/internship/Zomato/loan/.venv/bin/python run_instagram_analysis.py
MPLCONFIGDIR=/tmp /home/abhinavgomra/project/internship/Zomato/loan/.venv/bin/python generate_strategy_doc.py
MPLCONFIGDIR=/tmp /home/abhinavgomra/project/internship/Zomato/loan/.venv/bin/python generate_submission_summary_pdf.py
```

## Final Submission Checklist
- [ ] Push notebook, scripts, and outputs to GitHub
- [ ] Add repository link in this file and in task submission portal
- [ ] Upload any oversized files to Google Drive (if needed)
- [ ] Paste links in Task Submission page with task number
