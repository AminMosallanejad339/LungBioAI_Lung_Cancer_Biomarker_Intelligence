"""
LungBioAI - Data Preprocessing Interface
"""

import pandas as pd
import streamlit as st

from src.preprocessing.cleaning import (
    load_latest_raw_data,
    preprocess_articles,
    save_processed_data,
)


st.set_page_config(
    page_title="Preprocessing | LungBioAI",
    layout="wide",
)

st.title("Data Preprocessing")

st.write(
    "Clean PubMed records, remove duplicates, "
    "and identify incomplete article data."
)

try:
    raw_data, source_path = load_latest_raw_data()
except FileNotFoundError as error:
    st.error(str(error))
    st.stop()
except Exception as error:
    st.error(f"Could not load retrieval data: {error}")
    st.stop()

articles = raw_data.get("articles", [])

st.caption(f"Source file: {source_path}")
st.metric("Input Records", len(articles))

if st.button("Run Preprocessing", type="primary"):
    result = preprocess_articles(articles)

    json_path, csv_path = save_processed_data(result)

    st.session_state["preprocessing_result"] = result
    st.session_state["preprocessing_json_path"] = str(json_path)
    st.session_state["preprocessing_csv_path"] = str(csv_path)

    st.success("Preprocessing completed successfully.")

result = st.session_state.get("preprocessing_result")

if result:
    st.divider()
    st.subheader("Preprocessing Results")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Input Records", result["input_records"])
    col2.metric("Processed Records", result["processed_records"])
    col3.metric("Duplicates Removed", result["duplicates_removed"])
    col4.metric(
        "Without Abstract",
        result["articles_without_abstract"],
    )

    df = pd.DataFrame(result["articles"])

    st.subheader("Processed Article Records")

    display_columns = [
        "pmid", "title", "journal",
        "publication_date", "doi", "data_quality",
    ]

    st.dataframe(
        df[display_columns],
        width="stretch",
        hide_index=True,
    )

    st.subheader("Data Quality")

    quality_counts = (
        df["data_quality"]
        .value_counts()
        .rename_axis("Quality")
        .reset_index(name="Records")
    )

    st.dataframe(
        quality_counts,
        width="stretch",
        hide_index=True,
    )

    st.success(
        f"JSON saved: {st.session_state['preprocessing_json_path']}"
    )
    st.success(
        f"CSV saved: {st.session_state['preprocessing_csv_path']}"
    )
