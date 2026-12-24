"""
LungBioAI - AI Biomarker Extraction Interface
"""

import json
from datetime import datetime
from pathlib import Path

import streamlit as st

from src.llm.extraction import (
    DEFAULT_MODEL,
    ExtractionError,
    extract_biomarkers,
)


st.set_page_config(
    page_title="AI Extraction | LungBioAI",
    layout="wide",
)

st.title("AI Biomarker Extraction")

st.write(
    "Extract structured lung cancer biomarkers "
    "from PubMed abstracts using a local language model."
)

processed_files = sorted(
    Path("data/processed").glob("processed_articles_*.json"),
    key=lambda path: path.stat().st_mtime,
    reverse=True,
)

if not processed_files:
    st.error("No processed article data found. Run Preprocessing first.")
    st.stop()

with processed_files[0].open("r", encoding="utf-8") as file:
    processed_data = json.load(file)

articles = processed_data.get("articles", [])

if not articles:
    st.warning("No articles available for extraction.")
    st.stop()

st.metric("Available Articles", len(articles))
st.write(f"Model: `{DEFAULT_MODEL}`")

limit = st.selectbox(
    "Number of articles to process",
    options=[5, 10, 25, 50, 100],
    index=1,
)

if st.button("Start AI Extraction", type="primary"):
    results = []
    errors = []

    progress = st.progress(0)
    status = st.empty()

    selected_articles = articles[:limit]

    for index, article in enumerate(selected_articles):
        status.write(
            f"Processing article {index + 1} of {len(selected_articles)} "
            f"(PMID: {article.get('pmid', 'Unknown')})"
        )

        try:
            result = extract_biomarkers(article)
            results.append(result)
        except (ExtractionError, ValueError) as error:
            errors.append({
                "pmid": article.get("pmid"),
                "error": str(error),
            })

        progress.progress((index + 1) / len(selected_articles))

    output = {
        "model": DEFAULT_MODEL,
        "processing_date": datetime.now().astimezone().isoformat(),
        "input_articles": len(selected_articles),
        "successful_articles": len(results),
        "failed_articles": len(errors),
        "articles": results,
        "errors": errors,
    }

    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / (
        f"biomarker_extraction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(output, file, ensure_ascii=False, indent=2)

    st.session_state["extraction_result"] = output
    st.session_state["extraction_path"] = str(output_path)

    status.success("AI extraction completed.")


result = st.session_state.get("extraction_result")

if result:
    st.divider()
    st.subheader("Extraction Results")

    col1, col2, col3 = st.columns(3)
    col1.metric("Successful Articles", result["successful_articles"])
    col2.metric("Failed Articles", result["failed_articles"])
    col3.metric(
        "Extracted Biomarkers",
        sum(len(a["biomarkers"]) for a in result["articles"]),
    )

    rows = []

    for article in result["articles"]:
        for biomarker in article["biomarkers"]:
            rows.append({
                "PMID": article["pmid"],
                "Title": article["title"],
                "Biomarker": biomarker.get("name"),
                "Gene Symbol": biomarker.get("gene_symbol"),
                "Type": biomarker.get("biomarker_type"),
                "Cancer Type": biomarker.get("cancer_type"),
                "Sample Type": biomarker.get("sample_type"),
                "Clinical Role": biomarker.get("clinical_role"),
                "Regulation": biomarker.get("regulation"),
                "Confidence": biomarker.get("confidence"),
                "Evidence": biomarker.get("evidence"),
            })

    if rows:
        st.json(rows, expanded=False)
    else:
        st.info("No biomarkers were extracted from the processed articles.")

    if result["errors"]:
        st.subheader("Processing Errors")
        st.dataframe(
            pd.DataFrame(result["errors"]),
            width="stretch",
            hide_index=True,
        )

    st.success(f"Results saved to: {st.session_state['extraction_path']}")
