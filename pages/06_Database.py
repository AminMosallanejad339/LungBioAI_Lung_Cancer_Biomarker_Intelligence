import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from src.database.db import (
    DEFAULT_DB_PATH,
    get_biomarkers,
    get_database_statistics,
    import_validation_data,
    initialize_database,
)


st.set_page_config(
    page_title="Database | LungBioAI",
    layout="wide",
)

st.title("Biomarker Database")

initialize_database()

st.write("SQLite database:", f"`{DEFAULT_DB_PATH}`")

files = sorted(
    Path("data/processed").glob("validation_*.json"),
    key=lambda path: path.stat().st_mtime,
    reverse=True,
)

if files:
    selected_file = st.selectbox(
        "Select validation result",
        files,
        format_func=lambda path: path.name,
    )

    if st.button("Import Validated Data", type="primary"):
        with selected_file.open("r", encoding="utf-8") as file:
            validation_data = json.load(file)

        result = import_validation_data(validation_data)

        st.session_state["database_import_result"] = result
        st.success("Database import completed.")

else:
    st.warning("No validation files found. Run Validation first.")

import_result = st.session_state.get("database_import_result")

if import_result:
    st.subheader("Latest Import")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("New Articles", import_result["inserted_articles"])
    col2.metric("New Biomarkers", import_result["inserted_biomarkers"])
    col3.metric("Updated Biomarkers", import_result["updated_biomarkers"])
    col4.metric(
        "No Biomarker Articles",
        import_result["no_biomarker_articles"],
    )

st.divider()
st.subheader("Database Statistics")

stats = get_database_statistics()

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Articles", stats["articles"])
col2.metric("Biomarkers", stats["biomarkers"])
col3.metric("Valid Biomarkers", stats["valid"])
col4.metric("Invalid Biomarkers", stats["invalid"])
col5.metric("No Biomarker Articles", stats["no_biomarker"])

records = get_biomarkers()

if records:
    st.subheader("Stored Biomarkers")

    st.json(records, expanded=False)

    df = pd.DataFrame(records)

    st.download_button(
        "Export Database Records (CSV)",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="lungbioai_database.csv",
        mime="text/csv",
    )
else:
    st.info("No biomarker records are currently stored.")

st.caption(
    f"Database last viewed: {datetime.now().astimezone().isoformat()}"
)
