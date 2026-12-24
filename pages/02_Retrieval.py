"""
LungBioAI - PubMed Data Retrieval Interface
"""

import json

import pandas as pd
import streamlit as st

from src.pubmed.retrieval import (
    PubMedRetrievalError,
    fetch_pubmed_articles,
    save_articles,
)


st.set_page_config(
    page_title="Data Retrieval | LungBioAI",
    layout="wide",
)

st.title("PubMed Data Retrieval")

st.write(
    "Retrieve article metadata and abstracts using PubMed EFetch."
)

search_result = st.session_state.get("pubmed_search_result")

if not search_result or not search_result.get("pmids"):
    st.warning("Run a PubMed search first in the Search Engine page.")
    st.stop()

pmids = search_result["pmids"]

st.metric("Available PMIDs", len(pmids))

if st.button("Retrieve Article Data", type="primary"):
    try:
        with st.spinner("Retrieving articles from PubMed..."):
            result = fetch_pubmed_articles(pmids)
            output_path = save_articles(result)

        st.session_state["pubmed_retrieval_result"] = result
        st.session_state["pubmed_retrieval_path"] = str(output_path)
        st.success(f"Retrieved data saved to: {output_path}")

    except PubMedRetrievalError as error:
        st.error(str(error))
    except Exception as error:
        st.error(f"Unexpected error: {error}")

result = st.session_state.get("pubmed_retrieval_result")

if result:
    st.divider()
    st.subheader("Retrieval Results")

    col1, col2 = st.columns(2)
    col1.metric("Requested Records", result["requested_records"])
    col2.metric("Retrieved Records", result["retrieved_records"])

    st.caption(f"Retrieval date: {result['retrieval_date']}")

    articles = result["articles"]
    df = pd.DataFrame([
        {
            "PMID": item["pmid"],
            "Title": item["title"],
            "Journal": item["journal"],
            "Publication Date": item["publication_date"],
            "DOI": item["doi"],
            "Abstract Available": bool(item["abstract"]),
        }
        for item in articles
    ])

    st.dataframe(df, width="stretch", hide_index=True)

    json_data = json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ).encode("utf-8")

    st.download_button(
        "Download Article Data (JSON)",
        data=json_data,
        file_name="lungbioai_pubmed_articles.json",
        mime="application/json",
    )

    st.subheader("Article Details")

    for article in articles:
        with st.expander(
            f"{article['pmid']} — {article['title'] or 'Title unavailable'}"
        ):
            st.write("**Authors:**", ", ".join(article["authors"]))
            st.write("**Journal:**", article["journal"])
            st.write("**Publication date:**", article["publication_date"])
            st.write("**DOI:**", article["doi"] or "Not available")
            st.write("**Abstract:**")
            st.write(article["abstract"] or "No abstract available.")
