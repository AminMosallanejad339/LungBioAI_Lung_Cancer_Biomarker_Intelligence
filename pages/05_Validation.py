import json
from datetime import datetime
from pathlib import Path

import streamlit as st

from src.validation.validator import validate_extraction


st.set_page_config(
    page_title="Validation | LungBioAI",
    layout="wide",
)

st.title("Biomarker Validation")

files = sorted(
    Path("data/processed").glob("biomarker_extraction_*.json"),
    key=lambda path: path.stat().st_mtime,
    reverse=True,
)

if not files:
    st.error("No extraction results found. Run AI Extraction first.")
    st.stop()

selected_file = st.selectbox(
    "Select extraction result",
    files,
    format_func=lambda path: path.name,
)

with selected_file.open("r", encoding="utf-8") as file:
    extraction = json.load(file)

st.caption(f"Source: {selected_file}")

if st.button("Run Validation", type="primary"):
    result = validate_extraction(extraction)

    output_path = Path("data/processed") / (
        f"validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)

    st.session_state["validation_result"] = result
    st.session_state["validation_path"] = str(output_path)

    st.success("Validation completed successfully.")

result = st.session_state.get("validation_result")

if result:
    st.divider()
    st.subheader("Validation Summary")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Records", result["total_records"])
    col2.metric("Valid", result["valid_records"])
    col3.metric("Invalid", result["invalid_records"])
    col4.metric("Duplicates", result["duplicate_records"])
    col5.metric(
        "No Biomarker Found",
        result.get("no_biomarker_found", 0),
    )

    st.divider()
    st.subheader("Validation Records")

    rows = []

    for record in result["records"]:
        biomarker = record.get("biomarker") or {}

        rows.append({
            "PMID": record.get("pmid"),
            "Title": record.get("title"),
            "Biomarker": biomarker.get("name"),
            "Gene Symbol": biomarker.get("gene_symbol"),
            "Type": biomarker.get("biomarker_type"),
            "Confidence": biomarker.get("confidence"),
            "Status": record.get("status", "unknown"),
            "Duplicate": record.get("is_duplicate"),
            "Issues": "; ".join(record.get("issues", [])),
        })

    st.json(rows, expanded=False)

    st.success(
        f"Results saved to: {st.session_state['validation_path']}"
    )
