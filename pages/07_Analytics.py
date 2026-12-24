import pandas as pd
import plotly.express as px
import streamlit as st

from src.database.db import (
    get_biomarkers,
    get_database_statistics,
    initialize_database,
)


st.set_page_config(
    page_title="Analytics | LungBioAI",
    layout="wide",
)

st.title("Database Analytics")
st.caption("Statistical overview of extracted lung cancer biomarkers.")

initialize_database()

stats = get_database_statistics()
records = get_biomarkers()
df = pd.DataFrame(records)

st.subheader("Database Overview")

columns = st.columns(5)
metrics = [
    ("Articles", stats["articles"]),
    ("Biomarkers", stats["biomarkers"]),
    ("Valid", stats["valid"]),
    ("Invalid", stats["invalid"]),
    ("No Biomarker Articles", stats["no_biomarker"]),
]

for column, (label, value) in zip(columns, metrics):
    column.metric(label, value)

if df.empty:
    st.info("No biomarker records are available for analysis.")
    st.stop()


def clean_category(value):
    if pd.isna(value):
        return "Not specified"

    value = str(value).strip()

    if not value or value.casefold() in {"null", "none", "nan"}:
        return "Not specified"

    normalized = value.casefold()

    labels = {
        "biomarker": "Biomarker",
        "genomic": "Genomic",
        "mutation": "Mutation",
        "molecular marker": "Molecular marker",
        "gene expression marker": "Gene expression marker",
        "protein marker": "Protein marker",
        "mrna": "mRNA",
    }

    return labels.get(normalized, value)


def category_counts(series):
    cleaned = series.apply(clean_category)
    return cleaned.value_counts().rename_axis("Category").reset_index(name="Count")


st.divider()
st.subheader("Biomarker Type Distribution")

type_data = category_counts(df["biomarker_type"])

fig_type = px.bar(
    type_data,
    x="Category",
    y="Count",
    text="Count",
    title="Biomarkers by Type",
)
fig_type.update_layout(xaxis_title="", yaxis_title="Number of Records")
st.plotly_chart(fig_type, width="stretch")


col1, col2 = st.columns(2)

with col1:
    st.subheader("Gene Symbol Distribution")

    gene_data = category_counts(df["gene_symbol"])
    gene_data = gene_data.sort_values("Count", ascending=True)

    fig_genes = px.bar(
        gene_data,
        x="Count",
        y="Category",
        orientation="h",
        text="Count",
        title="Records by Gene Symbol",
    )
    fig_genes.update_layout(xaxis_title="Number of Records", yaxis_title="")
    st.plotly_chart(fig_genes, width="stretch")

with col2:
    st.subheader("Clinical Role Distribution")

    role_data = category_counts(df["clinical_role"])
    role_data = role_data.sort_values("Count", ascending=True)

    fig_roles = px.bar(
        role_data,
        x="Count",
        y="Category",
        orientation="h",
        text="Count",
        title="Records by Clinical Role",
    )
    fig_roles.update_layout(xaxis_title="Number of Records", yaxis_title="")
    st.plotly_chart(fig_roles, width="stretch")


st.divider()
st.subheader("AI Confidence Distribution")

df["confidence_numeric"] = pd.to_numeric(
    df["confidence"],
    errors="coerce",
)

confidence_data = df.dropna(subset=["confidence_numeric"])

if not confidence_data.empty:
    fig_confidence = px.histogram(
        confidence_data,
        x="confidence_numeric",
        nbins=10,
        title="Distribution of AI Confidence Scores",
    )
    fig_confidence.update_layout(
        xaxis_title="AI Confidence",
        yaxis_title="Number of Records",
    )
    st.plotly_chart(fig_confidence, width="stretch")
else:
    st.info("No numeric confidence scores are available.")


st.subheader("Validation Status")

status_data = pd.DataFrame({
    "Status": ["Valid", "Invalid"],
    "Count": [stats["valid"], stats["invalid"]],
})

fig_status = px.pie(
    status_data,
    names="Status",
    values="Count",
    title="Biomarker Validation Results",
    hole=0.4,
)
st.plotly_chart(fig_status, width="stretch")


st.divider()
st.subheader("Data Quality Notes")

missing_genes = df["gene_symbol"].apply(
    lambda value: clean_category(value) == "Not specified"
).sum()

st.write(
    f"Gene symbols not specified: {missing_genes} of {len(df)} records."
)
st.write(
    f"Articles without identified biomarkers: {stats['no_biomarker']}."
)
st.caption(
    "AI confidence scores are model-generated estimates, not clinical probabilities. "
    "Automated validation does not establish clinical validity."
)


with st.expander("View Stored Biomarker Records"):
    st.json(records, expanded=False)
