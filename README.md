# LungBioAI

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25614100.svg)](https://doi.org/10.5281/zenodo.25614100)
## Automated and Structured Extraction of Biomarkers from PubMed Using E-utilities and LLM: A Reproducible Pipeline

**LungBioAI – Lung Cancer Biomarker Intelligence Platform** is a modular research platform for retrieving lung cancer publications from PubMed, extracting biomarker-related information using a locally hosted Large Language Model (LLM), validating extracted records, storing structured data in SQLite, and exploring results through an interactive dashboard.

The project is designed to support a reproducible and traceable workflow for biomedical literature analysis.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Research Objectives](#research-objectives)
- [Project Scope](#project-scope)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Ollama Configuration](#ollama-configuration)
- [Running the Application](#running-the-application)
- [Research Workflow](#research-workflow)
- [Data Model](#data-model)
- [Validation and Quality Control](#validation-and-quality-control)
- [Testing](#testing)
- [Reproducibility](#reproducibility)
- [Current Development Snapshot](#current-development-snapshot)
- [Limitations](#limitations)
- [Future Development](#future-development)
- [Data Privacy](#data-privacy)
- [License](#license)
- [Citation](#citation)
- [Author](#author)
- [Disclaimer](#disclaimer)

---

## Project Overview

Biomedical literature contains a large amount of information about diagnostic, prognostic, predictive, and therapeutic biomarkers. However, extracting this information manually from scientific publications is time-consuming and difficult to standardize.

LungBioAI addresses this challenge through a structured pipeline that combines:

1. PubMed literature retrieval using NCBI E-utilities.
2. Article metadata and abstract extraction.
3. Text preprocessing and data quality checks.
4. Biomarker information extraction using a locally hosted LLM.
5. Evidence-based validation of extracted records.
6. Structured storage using SQLite.
7. Interactive analysis and reporting through Streamlit.

The initial research focus is lung cancer literature.

## Research Objectives

The primary objectives are:

- Retrieve relevant lung cancer publications from PubMed.
- Identify biomarker-related information in article titles and abstracts.
- Extract structured biomarker attributes using a local LLM.
- Preserve supporting evidence from the original abstract.
- Validate extracted records using predefined rules.
- Maintain traceability between biomarkers and their source publications.
- Store structured results in a relational database.
- Provide interactive summaries, visualizations, and exportable reports.
- Support reproducible research workflows.

## Project Scope

| Component           | Scope                          |
| ------------------- | ------------------------------ |
| Disease             | Lung cancer                    |
| Literature source   | PubMed                         |
| Retrieval interface | NCBI E-utilities               |
| Initial data        | Article metadata and abstracts |
| Extraction method   | Local Large Language Model     |
| LLM runtime         | Ollama                         |
| Database            | SQLite                         |
| User interface      | Streamlit                      |
| Data analysis       | Pandas and Plotly              |
| Testing             | Python unittest                |

The current pipeline primarily processes information available in PubMed records and abstracts. Full-text extraction is not currently implemented.

---

## Key Features

### 1. PubMed Search Engine
- Search PubMed using configurable queries.
- Use a predefined lung cancer and biomarker search strategy.
- Retrieve PubMed identifiers (PMIDs).
- Display total search results and retrieved record counts.

### 2. Article Retrieval
- Retrieve article metadata using NCBI E-utilities.
- Extract titles, abstracts, authors, journal information, publication dates, DOI values, and keywords.
- Save retrieved records as JSON.

### 3. Text Preprocessing
- Clean article text.
- Identify missing information.
- Detect duplicate records.
- Assess basic data quality.
- Export processed records to JSON and CSV.

### 4. AI-Based Biomarker Extraction
The extraction module uses a locally hosted LLM through Ollama.

The current default model is:

`qwen2.5:3b`

The extraction output includes:

| Field          | Description                             |
| -------------- | --------------------------------------- |
| PMID           | PubMed identifier                       |
| name           | Biomarker name                          |
| gene_symbol    | Associated gene symbol, when applicable |
| biomarker_type | Biomarker classification                |
| cancer_type    | Cancer type                             |
| sample_type    | Biological sample type                  |
| clinical_role  | Clinical role                           |
| regulation     | Upregulated, Downregulated, or null     |
| evidence       | Supporting sentence from the abstract   |
| confidence     | Model-reported confidence score         |

The extraction prompt instructs the model to avoid unsupported information, distinguish biomarkers from therapeutic targets and diagnostic methods, and return structured JSON.

### 5. Validation
- Check required fields.
- Check confidence values.
- Verify that evidence is present in the source abstract.
- Identify duplicate biomarker records.
- Distinguish invalid records from articles with no identified biomarker.

### 6. Database
- Store article metadata.
- Store extracted biomarker records.
- Maintain article-to-biomarker relationships.
- Track validation status.
- Provide database statistics.

### 7. Analytics
- Summarize articles and biomarkers.
- Explore biomarker type distributions.
- Review gene symbol availability.
- Analyze clinical roles and confidence scores.
- Visualize validation status and data quality.

### 8. Reports and Export
- Export article records to CSV and JSON.
- Export biomarker records to CSV and JSON.
- Generate a Markdown summary report.

---

## System Architecture

```text
                    PubMed
                      |
                      v
             NCBI E-utilities
                      |
                      v
               Article Retrieval
                      |
                      v
               Text Preprocessing
                      |
                      v
              Local LLM via Ollama
                      |
                      v
              Biomarker Extraction
                      |
                      v
                  Validation
                      |
                      v
                SQLite Database
                      |
             +--------+--------+
             |                 |
             v                 v
          Analytics         Reports
             |                 |
             +--------+--------+
                      |
                      v
              Streamlit Dashboard
```

## **Technology Stack**

| Technology       | Purpose                     |
| ---------------- | --------------------------- |
| Python 3.12      | Main programming language   |
| Streamlit        | Interactive web application |
| NCBI E-utilities | PubMed search and retrieval |
| Biopython        | Biomedical data utilities   |
| Requests         | HTTP communication          |
| Ollama           | Local LLM runtime           |
| Qwen2.5:3b       | Biomarker extraction model  |
| SQLite           | Relational database         |
| Pandas           | Data processing             |
| Plotly           | Interactive visualizations  |
| unittest         | Automated testing           |
| Git              | Version control             |

## **Repository Structure**

```
LungBioAI/
├── app.py
├── pages/
│   ├── 01_Search.py
│   ├── 02_Retrieval.py
│   ├── 03_Preprocessing.py
│   ├── 04_Extraction.py
│   ├── 05_Validation.py
│   ├── 06_Database.py
│   ├── 07_Analytics.py
│   └── 08_Reports.py
├── src/
│   ├── pubmed/
│   │   ├── search.py
│   │   └── retrieval.py
│   ├── preprocessing/
│   │   └── cleaning.py
│   ├── llm/
│   │   └── extraction.py
│   ├── validation/
│   │   └── validator.py
│   └── database/
│       └── db.py
├── models/
├── prompts/
├── data/
│   ├── raw/
│   └── processed/
├── database/
├── tests/
│   ├── test_pipeline.py
│   └── test_database.py
├── docs/
│   └── ROADMAP.md
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

Generated research data, local databases, model files, and temporary files are intended to remain outside version control unless explicitly selected for publication.

## **System Requirements**

The current development environment uses:

- Windows 11
- WSL2 with Ubuntu
- Python 3.12
- Conda environment
- Ollama running on Windows
- NVIDIA GPU available for local model inference

The application can also be adapted to other compatible Linux or Windows environments.

## **Installation**

### **1. Clone the repository**

Clone the public repository:

```
git clone https://github.com/AminMosallanejad339/LungBioAI_Lung_Cancer_Biomarker_Intelligence.git
cd LungBioAI_Lung_Cancer_Biomarker_Intelligence
```

### **2. Create and activate a Conda environment**

```
conda create -n lungbioai python=3.12 -y
conda activate lungbioai
```

Alternatively, use an existing compatible Python 3.12 environment.

### **3. Install Python dependencies**

```
python -m pip install -r requirements.txt
```

The current requirements are:

```
streamlit==1.60.0
pandas==2.2.3
requests==2.34.2
biopython==1.88
plotly==6.9.0
```

### **4. Configure NCBI contact information**

Configure your NCBI contact email through the `NCBI_EMAIL` environment variable. The application does not require a personal email address to be hard-coded in source files. NCBI recommends identifying your application and providing contact information when using E-utilities.

Linux / WSL:

```
export NCBI_EMAIL="your_email@example.com"
```

PowerShell:

```
$env:NCBI_EMAIL = "your_email@example.com"
```

If you have an NCBI API key, set it through `NCBI_API_KEY` in the same way. Never commit real email credentials or API keys to the repository.

## **Ollama Configuration**

LungBioAI uses Ollama to run the language model locally.

Install Ollama from:

[https://ollama.com/](https://ollama.com/?utm_source=chatgpt.com)

Download the default model:

```
ollama pull qwen2.5:3b
```

Verify the model:

```
ollama list
```

The application currently communicates with the Ollama API at:

```
http://localhost:11434/api/generate
```

The configured default model is:

```
qwen2.5:3b
```

When Ollama runs on Windows and the application runs inside WSL2, verify that the WSL environment can reach the Ollama API:

```
curl -sS http://localhost:11434/api/tags
```

The model must be available and the Ollama service must be running before starting AI extraction.

## **Running the Application**

Activate the project environment:

```
conda activate lungbioai
```

Navigate to the project directory:

```
cd ~/projects/LungBioAI_Lung_Cancer_Biomarker_Intelligence
```

Start the Streamlit application:

```
env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY \
    -u http_proxy -u https_proxy -u all_proxy \
    python -X faulthandler -m streamlit run app.py \
    --server.port 8503 \
    --server.fileWatcherType none
```

Open the application in a browser:

[http://localhost:8503](http://localhost:8503?utm_source=chatgpt.com)

Keep the terminal running while using the dashboard.

The proxy-variable cleanup and disabled file watcher are part of the current development workaround for the WSL environment.

## **Research Workflow**

The intended workflow is:

1. Open the Search Engine module.
2. Enter or select a PubMed query.
3. Retrieve the search results.
4. Open the Data Retrieval module and fetch article metadata and abstracts.
5. Run preprocessing to clean and organize the retrieved records.
6. Run AI Extraction to identify biomarker information.
7. Run Validation to assess the extracted records.
8. Import validated results into the SQLite database.
9. Explore the results in Analytics.
10. Generate reports and export structured data.

Each stage produces files that can be used by subsequent stages.

## **Data Model**

The current SQLite database contains two main tables.

### **Articles**

Stores publication-level information, including:

- PMID
- Title
- Abstract
- Authors
- Journal
- Publication date
- DOI
- Keywords
- Biomarker validation status

### **Biomarkers**

Stores extracted biomarker-level information, including:

- Article relationship
- Biomarker name
- Gene symbol
- Biomarker type
- Cancer type
- Sample type
- Clinical role
- Regulation
- Evidence
- Confidence
- Validation status

The relationship between articles and biomarkers preserves the source publication associated with each extracted record.

## **Validation and Quality Control**

Validation is performed using explicit programmatic rules.

The current validation process checks:

- Required biomarker fields.
- Non-empty biomarker names.
- Confidence values within the range of 0 to 1.
- Evidence availability.
- Evidence correspondence with the source abstract.
- Duplicate biomarker records.
- Articles for which no biomarker was identified.

A record marked as valid has passed the implemented validation checks. This does not establish that the biological interpretation is clinically correct.

Records requiring scientific interpretation should be reviewed by a qualified human researcher.

## **Testing**

The project uses Python's built-in `unittest` framework.

Run the test suite from the project root:

```
python -m unittest discover -s tests -v
```

Compile-check the application and source code:

```
python -m compileall -q app.py pages src tests
```

The current development test suite contains 20 tests covering pipeline and database functionality.

## **Reproducibility**

LungBioAI is designed to improve reproducibility through:

- A documented PubMed search strategy.
- Preservation of PMID identifiers.
- Structured JSON and CSV outputs.
- Explicit extraction prompts.
- A defined local LLM model.
- Programmatic validation rules.
- SQLite-based structured storage.
- Automated tests.
- A documented development roadmap.

For reproducible experiments, record the search query, retrieval date, model name and version, extraction configuration, and validation results.

PubMed search results can change over time as new publications are indexed. Re-running a query may therefore produce different results.

## **Current Development Snapshot**

The following values describe one local development dataset and are not benchmark results.

| Metric                                | Recorded value |
| ------------------------------------- | -------------- |
| Retrieved articles in database        | 10             |
| Extracted biomarker records           | 24             |
| Valid biomarker records               | 22             |
| Invalid biomarker records             | 2              |
| Articles with no identified biomarker | 1              |
| Automated tests passed                | 20             |

These values are a development snapshot. They may change when new articles are retrieved, extraction is repeated, or validation rules are updated.

## **Limitations**

The current implementation has several limitations:

1. **Abstract-based extraction:** The current pipeline primarily uses PubMed titles and abstracts, not complete article texts.
2. **LLM uncertainty:** Local language models may omit, misclassify, or incorrectly interpret biomedical information.
3. **Evidence limitations:** A supporting sentence from an abstract does not independently establish a biomarker's biological or clinical validity.
4. **Gene symbol coverage:** Gene symbols may be missing when the source text does not explicitly identify them.
5. **Human review:** Automated validation cannot replace expert biomedical review.
6. **Search coverage:** Results depend on the search query, PubMed indexing, and retrieval settings.
7. **Model dependency:** Extraction results may vary across models, model versions, and prompt configurations.
8. **Clinical interpretation:** The platform is a research-support tool and is not intended for clinical decision-making.

## **Future Development**

Planned development areas are documented in `docs/ROADMAP.md`.

Potential extensions include:

- Improved biomarker terminology normalization.
- Integration of additional biomedical databases.
- More comprehensive evidence assessment.
- Human-in-the-loop review.
- Improved entity resolution and duplicate detection.
- Support for additional lung cancer subtypes.
- Advanced analytical visualizations.
- More extensive evaluation of extraction accuracy.
- Expanded automated testing.
- Reproducible experiment configuration and logging.

## **Data Privacy**

The LLM inference component is designed to run locally through Ollama.

The project retrieves publicly available bibliographic information from PubMed. Users should not place confidential, identifiable, or otherwise sensitive information into prompts or local research datasets unless appropriate safeguards and permissions are in place.

API credentials, private configuration, and local research data should not be committed to a public repository.

## **License**

This project is distributed under the MIT License. See the LICENSE file for details.

The MIT License applies to this project's code. Third-party software, language models, dependencies, and external datasets remain subject to their respective licenses and terms of use.

## Citation

Please cite the archived v1.0.0 release as:

> Mosallanejad, A. (2026). *LungBioAI: AI-Powered Lung Cancer Biomarker Discovery and Literature Intelligence Platform* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.25614100

The DOI above identifies the archived v1.0.0 release. Later software releases may receive their own version-specific DOIs.

## **Author**

**Amin Mosallanejad**

GitHub: [AminMosallanejad339](https://github.com/AminMosallanejad339)


## Disclaimer

LungBioAI is intended for research and educational use. It does not provide medical advice, clinical diagnosis, or treatment recommendations. All extracted information must be independently reviewed by qualified researchers before scientific or clinical use.
