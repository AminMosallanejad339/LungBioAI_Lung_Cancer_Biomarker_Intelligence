"""
LungBioAI - Main Dashboard

Developed by Amin Mosallanejad
"""

from datetime import datetime

import streamlit as st

from src.database.db import (
    get_database_statistics,
    initialize_database,
)

st.set_page_config(
    page_title="LungBioAI",
    layout="wide",
    initial_sidebar_state="expanded",
)

initialize_database()
stats = get_database_statistics()

st.sidebar.title("LungBioAI")
st.sidebar.caption("Lung Cancer Biomarker Intelligence Platform")
st.sidebar.divider()

st.sidebar.markdown("### Research Platform")
st.sidebar.write("Automated biomarker extraction from PubMed.")

st.title("LungBioAI")
st.subheader("Lung Cancer Biomarker Intelligence Platform")

st.markdown("""
An automated and reproducible research platform for retrieving,
extracting, validating, and analyzing lung cancer biomarkers
from PubMed literature using a local Large Language Model.
""")

st.divider()

st.subheader("Project Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Literature Source", "PubMed")
col2.metric("Disease Domain", "Lung Cancer")
col3.metric("AI Architecture", "Local LLM")

st.divider()

st.subheader("Database Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Articles", stats["articles"])
col2.metric("Total Biomarkers", stats["biomarkers"])
col3.metric("Valid Biomarkers", stats["valid"])
col4.metric("Invalid Biomarkers", stats["invalid"])

st.divider()

st.subheader("Research Pipeline")

steps = [
    ("01", "Search Engine", "Search PubMed for relevant literature."),
    ("02", "Data Retrieval", "Retrieve article metadata and abstracts."),
    ("03", "Preprocessing", "Clean and prepare retrieved articles."),
    ("04", "AI Extraction", "Extract structured biomarker information."),
    ("05", "Validation", "Evaluate extraction quality and evidence."),
    ("06", "Database", "Store validated results in SQLite."),
    ("07", "Analytics", "Explore biomarkers and research trends."),
    ("08", "Reports & Export", "Export structured results and reports."),
]

for i in range(0, len(steps), 2):
    cols = st.columns(2)
    for col, item in zip(cols, steps[i:i + 2]):
        with col:
            with st.container(border=True):
                st.markdown(f"### {item[0]} | {item[1]}")
                st.write(item[2])

st.divider()

st.subheader("Project Information")

st.write("**Developer:** Amin Mosallanejad")
st.write("**Project:** LungBioAI")
st.write("**Technology:** Python, Streamlit, SQLite, PubMed E-utilities, Ollama")
st.write("**Research Focus:** Automated and Structured Extraction of Biomarkers from PubMed Using E-utilities and LLM")

st.divider()

st.caption(
    f"LungBioAI | Developed by Amin Mosallanejad | {datetime.now().year}"
)
