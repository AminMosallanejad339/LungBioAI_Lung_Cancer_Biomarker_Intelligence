
"""
LungBioAI - PubMed Search Interface
"""

import pandas as pd
import streamlit as st

from src.pubmed.search import (
    DEFAULT_QUERY,
    PubMedSearchError,
    search_pubmed,
)


st.set_page_config(
    page_title="PubMed Search | LungBioAI",
    page_icon=None,
    layout="wide",
)

st.title("PubMed Search Engine")

st.write(
    "Search PubMed for lung cancer biomarker publications "
    "using the NCBI E-utilities API."
)

st.divider()

st.subheader("Search Configuration")

query = st.text_area(
    "PubMed Search Query",
    value=DEFAULT_QUERY,
    height=230,
)

col1, col2 = st.columns(2)

with col1:
    max_results = st.number_input(
        "Maximum number of records",
        min_value=1,
        max_value=10000,
        value=100,
        step=10,
    )

with col2:
    sort_method = st.selectbox(
        "Sorting method",
        options=["relevance", "date", "pub_date"],
        index=0,
    )

search_button = st.button(
    "Search PubMed",
    type="primary",
)

if search_button:

    if not query.strip():
        st.error("Please enter a search query.")

    else:
        with st.spinner("Searching PubMed..."):

            try:
                result = search_pubmed(
                    query=query,
                    max_results=int(max_results),
                    sort=sort_method,
                )

                st.session_state["pubmed_search_result"] = result

            except PubMedSearchError as error:
                st.error(str(error))

            except Exception as error:
                st.error(f"Unexpected error: {error}")


result = st.session_state.get("pubmed_search_result")

if result:

    st.divider()
    st.subheader("Search Results")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Total Matching Publications",
        f"{result['total_results']:,}",
    )

    metric2.metric(
        "Retrieved Records",
        f"{result['retrieved_results']:,}",
    )

    metric3.metric(
        "Database",
        result["database"],
    )

    st.caption(
        f"Search date: {result['search_date']}"
    )

    st.subheader("Retrieved PubMed Identifiers")

    df = pd.DataFrame(
        {"PMID": result["pmids"]}
    )

    st.dataframe(
        df,
        width="stretch",
        hide_index=True,
    )

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download PMID List (CSV)",
        data=csv_data,
        file_name="lungbioai_pubmed_pmids.csv",
        mime="text/csv",
    )

    st.subheader("Search Query")

    st.code(
        result["query"],
        language="text",
    )
