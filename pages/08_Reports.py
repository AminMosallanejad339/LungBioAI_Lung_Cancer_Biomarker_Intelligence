import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from src.database.db import (
    DEFAULT_DB_PATH,
    get_biomarkers,
    get_database_statistics,
    initialize_database,
)

st.set_page_config(
    page_title="Reports | LungBioAI",
    layout="wide",
)

st.title("Reports & Export")
st.caption("Export biomarker records and generate database summaries.")

initialize_database()

records = get_biomarkers()
stats = get_database_statistics()

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
df = pd.DataFrame(records)

st.subheader("Database Summary")

metrics = [
    ("Articles", stats["articles"]),
    ("Biomarkers", stats["biomarkers"]),
    ("Valid", stats["valid"]),
    ("Invalid", stats["invalid"]),
    ("No Biomarker Articles", stats["no_biomarker"]),
]

columns = st.columns(5)
for column, (label, value) in zip(columns, metrics):
    column.metric(label, value)

st.caption(f"Database: {DEFAULT_DB_PATH}")

st.divider()
st.subheader("Export Data")

col1, col2 = st.columns(2)

with col1:
    articles_path = Path(DEFAULT_DB_PATH)

    import sqlite3

    with sqlite3.connect(articles_path) as connection:
        articles = pd.read_sql_query(
            """
            SELECT pmid, title, biomarker_status, created_at
            FROM articles
            ORDER BY pmid
            """,
            connection,
        )

    article_csv = articles.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "Download All Articles (CSV)",
        data=article_csv,
        file_name=f"lungbioai_articles_{timestamp}.csv",
        mime="text/csv",
        width="stretch",
    )

with col2:
    article_json = json.dumps(
        articles.to_dict(orient="records"),
        ensure_ascii=False,
        indent=2,
        default=str,
    )

    st.download_button(
        "Download All Articles (JSON)",
        data=article_json,
        file_name=f"lungbioai_articles_{timestamp}.json",
        mime="application/json",
        width="stretch",
    )

col3, col4 = st.columns(2)

with col3:
    biomarker_csv = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "Download Biomarkers (CSV)",
        data=biomarker_csv,
        file_name=f"lungbioai_biomarkers_{timestamp}.csv",
        mime="text/csv",
        width="stretch",
    )

with col4:
    biomarker_json = json.dumps(
        records,
        ensure_ascii=False,
        indent=2,
        default=str,
    )

    st.download_button(
        "Download Biomarkers (JSON)",
        data=biomarker_json,
        file_name=f"lungbioai_biomarkers_{timestamp}.json",
        mime="application/json",
        width="stretch",
    )

st.divider()
st.subheader("Generate Summary Report")

def clean_category(value):
    if pd.isna(value):
        return "Not specified"

    value = str(value).strip()

    if value.casefold() in {"", "null", "none", "nan"}:
        return "Not specified"

    return value


type_counts = (
    df["biomarker_type"]
    .apply(clean_category)
    .value_counts()
    .to_dict()
)

gene_counts = (
    df["gene_symbol"]
    .apply(clean_category)
    .value_counts()
    .to_dict()
)

missing_genes = sum(
    count for gene, count in gene_counts.items()
    if gene == "Not specified"
)

report = [
    "# LungBioAI - Biomarker Analysis Report",
    "",
    f"Generated: {datetime.now().astimezone().isoformat()}",
    "",
    "## Database Statistics",
    f"- Articles: {stats['articles']}",
    f"- Total biomarkers: {stats['biomarkers']}",
    f"- Valid biomarkers: {stats['valid']}",
    f"- Invalid biomarkers: {stats['invalid']}",
    f"- Articles without identified biomarkers: {stats['no_biomarker']}",
    "",
    "## Biomarker Type Distribution",
]

for biomarker_type, count in type_counts.items():
    report.append(f"- {biomarker_type}: {count}")

report.extend([
    "",
    "## Gene Symbol Summary",
    f"- Records without a specified gene symbol: {missing_genes}",
    "",
    "## Gene Symbol Distribution",
])

for gene, count in gene_counts.items():
    report.append(f"- {gene}: {count}")

report.extend([
    "",
    "## Data Quality and Scientific Limitations",
    "- AI-extracted records are preliminary research data.",
    "- Automated validation does not establish clinical validity.",
    "- AI confidence scores are not clinical probabilities.",
    "- Missing gene symbols should not be interpreted as extraction errors when the biomarker is not a gene.",
    "",
    "## Reproducibility",
    "- Source database: PubMed",
    "- Local database: SQLite",
    "- Platform: LungBioAI",
])

report_text = "\n".join(report)

st.download_button(
    "Download Summary Report (Markdown)",
    data=report_text,
    file_name=f"lungbioai_report_{timestamp}.md",
    mime="text/markdown",
    width="stretch",
)

with st.expander("Preview Report"):
    st.markdown(report_text)

st.divider()
st.subheader("Stored Biomarker Records")
st.write(f"Total records: {len(records)}")
st.json(records, expanded=False)

st.divider()
st.subheader("Stored Article Records")
st.write(f"Total articles: {len(articles)}")
st.json(articles.to_dict(orient="records"), expanded=False)

st.caption("LungBioAI | Reproducible Biomarker Extraction Pipeline")
