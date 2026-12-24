# LungBioAI — Project Roadmap

**Project Title:** Automated and Structured Extraction of Biomarkers from PubMed Using E-utilities and LLM: A Reproducible Pipeline

**Project Name:** LungBioAI
**Domain:** Lung Cancer Research
**Primary Literature Source:** PubMed
**Architecture:** Modular, reproducible, locally hosted AI pipeline
**Status:** Initial development

## 1. Project Vision

LungBioAI aims to develop an automated and reproducible platform for identifying, extracting, validating, storing, and analyzing lung cancer biomarkers from scientific literature indexed in PubMed.

The platform will combine NCBI E-utilities for literature retrieval, natural language processing, a locally hosted Large Language Model (LLM), rule-based validation, structured data storage, and interactive visualization.

The system is intended to support biomedical researchers by transforming unstructured scientific literature into structured, traceable, and analyzable biomarker evidence.

## 2. Main Objectives

1. Develop reproducible PubMed search strategies for lung cancer biomarkers.
2. Retrieve bibliographic metadata and abstracts using NCBI E-utilities.
3. Preprocess and standardize retrieved scientific literature.
4. Extract structured biomarker information using a local LLM.
5. Preserve evidence sentences and PMID references for traceability.
6. Validate extracted information using rule-based and human evaluation.
7. Store validated records in a relational database.
8. Analyze biomarker distributions, evidence types, and research trends.
9. Provide an interactive dashboard for researchers.
10. Support structured data export and reproducible reporting.

## 3. Project Scope

### Included

- Lung cancer literature
- Human studies
- In vitro studies
- Animal studies
- Experimental biomarker research
- PubMed metadata and abstracts
- Structured biomarker extraction
- Evidence traceability
- Human-in-the-loop validation
- Local LLM inference
- Database management
- Analytics and reporting

### Excluded from the initial version

- Automated clinical diagnosis
- Treatment recommendations
- Direct clinical decision-making
- Unverified claims of biomarker clinical utility
- Automatic full-text extraction from copyrighted sources
- Replacement of expert biomedical review

The initial pipeline will primarily use PubMed metadata and abstracts. Full-text processing may be considered in a later phase where access and licensing permit.

## 4. System Architecture

The platform will consist of eight main functional modules.

### Module 01 — PubMed Search Engine

**Purpose:** Search PubMed using reproducible and configurable search strategies.

Main functions:

- Define and edit search queries.
- Support MeSH and title/abstract terms.
- Execute searches through NCBI ESearch.
- Record query strings and execution dates.
- Retrieve result counts.
- Support date and publication-type filters.
- Save search history.

**Output:**

- Search query
- Search timestamp
- Number of results
- PMID list
- Search configuration

### Module 02 — Data Retrieval

**Purpose:** Retrieve bibliographic records and abstracts.

Main functions:

- Retrieve PMID records through EFetch.
- Parse PubMed XML.
- Extract article titles and abstracts.
- Extract authors and affiliations when available.
- Extract journal and publication information.
- Extract DOI and publication identifiers.
- Extract MeSH terms.
- Handle incomplete records and API errors.
- Save raw XML responses.

**Output:**
Structured article records with PMID-based traceability.

### Module 03 — Data Preprocessing

**Purpose:** Prepare literature records for downstream extraction.

Main functions:

- Remove duplicate records.
- Normalize text and metadata.
- Clean abstract formatting.
- Handle missing abstracts.
- Standardize publication dates.
- Normalize DOI and PMID fields.
- Identify article language.
- Preserve original text.
- Generate preprocessing logs.

**Output:**
Cleaned and standardized article dataset.

### Module 04 — AI Biomarker Extraction

**Purpose:** Extract structured biomarker evidence from article abstracts using a locally hosted LLM.

Initial candidate technology:

- Ollama
- A compact instruction-tuned language model
- JSON-based structured output

The final model will be selected after compatibility and extraction-quality testing.

**Target extraction fields:**

| Field                | Description                                  |
| -------------------- | -------------------------------------------- |
| PMID                 | PubMed identifier                            |
| Biomarker            | Extracted biomarker name                     |
| Normalized biomarker | Standardized biomarker name                  |
| Disease              | Associated cancer or disease                 |
| Cancer subtype       | Lung cancer subtype, if reported             |
| Biomarker type       | Gene, protein, RNA, mutation, etc.           |
| Biological role      | Diagnostic, prognostic, predictive, etc.     |
| Direction            | Increased, decreased, altered, or unclear    |
| Method               | Experimental or analytical method            |
| Sample type          | Tissue, blood, cell line, etc.               |
| Study type           | Human, in vitro, animal, other, unclear      |
| Model system         | Specific experimental or biological model    |
| Population           | Patient population, if applicable            |
| Evidence sentence    | Supporting sentence from the abstract        |
| Confidence           | Model-reported confidence, if supported      |
| Extraction status    | Pending, accepted, rejected, or needs review |

The extraction process must distinguish between evidence from human studies and experimental models.

An observed biomarker change in a cell line must not automatically be interpreted as a finding in human patients.

**Output:**
Structured JSON records with supporting evidence and PMID references.

### Module 05 — Extraction Validation

**Purpose:** Assess the reliability and scientific validity of extracted information.

Main functions:

- Validate JSON structure.
- Check required fields.
- Verify PMID references.
- Check evidence sentence traceability.
- Identify unsupported or incomplete claims.
- Normalize biomarker terminology.
- Detect contradictory records.
- Support manual expert review.

**Evaluation dataset:**

Create a manually annotated reference dataset of approximately 50–100 abstracts, subject to availability and annotation feasibility.

**Evaluation metrics:**

- Precision
- Recall
- F1-score
- Field-level accuracy
- Evidence sentence accuracy
- PMID traceability
- Agreement between human reviewers, where feasible

A rule-based baseline will be implemented to provide a comparison with LLM extraction.

**Output:**
Validated extraction records and evaluation reports.

### Module 06 — Database Management

**Purpose:** Store and manage literature and biomarker evidence.

Initial database:

- SQLite

Potential future database:

- PostgreSQL

Proposed entities:

- Articles
- Biomarkers
- Biomarker evidence
- Extraction runs
- Search history
- Validation records
- Model configurations

The database should preserve relationships between articles and extracted biomarker evidence.

Each extraction record should be traceable to its source PMID and extraction run.

### Module 07 — Research Analytics

**Purpose:** Explore biomarker evidence and literature trends.

Planned analyses:

- Most frequently reported biomarkers
- Biomarker distribution by study type
- Human versus experimental evidence
- Biomarker categories
- Lung cancer subtype distribution
- Diagnostic and prognostic biomarker trends
- Sample type distribution
- Experimental method distribution
- Publication trends over time
- Evidence coverage by biomarker

Visualization technology:

- Plotly
- Streamlit

All visualizations must distinguish between human and experimental evidence where relevant.

### Module 08 — Export and Reports

**Purpose:** Export structured results and generate reproducible research reports.

Supported formats:

- CSV
- JSON
- Excel
- Markdown reports

Planned reports:

- PubMed search report
- Literature retrieval report
- Biomarker extraction report
- Validation report
- Research analytics report
- Model evaluation report

Reports should include search parameters, retrieval dates, model information, and relevant pipeline configuration.

## 5. Technology Stack

| Component             | Technology                   |
| --------------------- | ---------------------------- |
| Programming language  | Python                       |
| User interface        | Streamlit                    |
| Literature source     | PubMed                       |
| Literature retrieval  | NCBI E-utilities             |
| XML parsing           | Python XML tools / Biopython |
| Data processing       | pandas                       |
| HTTP requests         | requests                     |
| Local LLM runtime     | Ollama (candidate)           |
| Structured extraction | JSON / JSON Schema           |
| Database              | SQLite                       |
| Database interface    | Python sqlite3 initially     |
| Visualization         | Plotly                       |
| Testing               | Python unittest              |
| Version control       | Git                          |
| Repository hosting    | GitHub                       |

Technology choices may be revised after compatibility and performance testing.

## 6. Proposed Repository Structure

```
LungBioAI/
│
├── app.py
│
├── pages/
│   ├── 01_Search.py
│   ├── 02_Retrieval.py
│   ├── 03_Preprocessing.py
│   ├── 04_Extraction.py
│   ├── 05_Validation.py
│   ├── 06_Database.py
│   ├── 07_Analytics.py
│   └── 08_Reports.py
│
├── src/
│   ├── pubmed/
│   ├── preprocessing/
│   ├── llm/
│   ├── validation/
│   ├── database/
│   └── reporting/
│
├── models/
│
├── prompts/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── database/
│
├── tests/
│
├── docs/
│   └── ROADMAP.md
│
├── requirements.txt
├── README.md
└── .gitignore
```

## 7. Development Phases and Milestones

### Phase 1 — Project Foundation

Tasks:

- Establish repository structure.
- Define coding conventions.
- Configure project documentation.
- Prepare the Python environment.
- Implement the initial Streamlit dashboard.
- Configure Git version control.

Deliverables:

- Functional project structure
- Initial dashboard
- README
- Development documentation

### Phase 2 — PubMed Search Engine

Tasks:

- Design the initial lung cancer biomarker query.
- Implement ESearch integration.
- Add configurable search parameters.
- Save search history.
- Record search result counts.
- Implement error handling.

Deliverables:

- Functional PubMed search module
- Search history
- Reproducible query records

### Phase 3 — Article Retrieval

Tasks:

- Implement EFetch integration.
- Parse PubMed XML.
- Extract bibliographic metadata.
- Extract abstracts.
- Save raw retrieval data.
- Handle missing and incomplete records.

Deliverables:

- Structured article dataset
- Raw XML archive
- Retrieval logs

### Phase 4 — Preprocessing

Tasks:

- Implement duplicate detection.
- Normalize metadata.
- Clean abstracts.
- Handle missing data.
- Create preprocessing reports.

Deliverables:

- Clean article dataset
- Preprocessing logs
- Data quality summary

### Phase 5 — Local LLM Integration

Tasks:

- Evaluate local LLM compatibility.
- Select an appropriate model.
- Configure Ollama if selected.
- Design extraction prompts.
- Define JSON output schema.
- Implement structured extraction.
- Handle invalid and incomplete model responses.
- Record model and prompt versions.

Deliverables:

- Working local LLM integration
- Structured biomarker extraction
- Versioned prompts
- Extraction logs

### Phase 6 — Validation and Evaluation

Tasks:

- Create a human-annotated reference dataset.
- Define annotation guidelines.
- Implement rule-based validation.
- Evaluate extraction performance.
- Compare LLM and baseline performance.
- Review false positives and false negatives.
- Document limitations.

Deliverables:

- Annotated reference dataset
- Validation module
- Precision, recall, and F1 reports
- Model evaluation documentation

### Phase 7 — Database Integration

Tasks:

- Design the relational schema.
- Implement SQLite storage.
- Connect extraction and validation modules.
- Implement data retrieval and filtering.
- Preserve provenance and extraction history.

Deliverables:

- Functional database
- Database management module
- Traceable biomarker records

### Phase 8 — Analytics and Visualization

Tasks:

- Develop biomarker frequency analysis.
- Analyze study types.
- Analyze biomarker categories.
- Compare human and experimental evidence.
- Develop interactive charts.
- Add filtering and exploration tools.

Deliverables:

- Research analytics dashboard
- Interactive visualizations
- Summary statistics

### Phase 9 — Export and Reporting

Tasks:

- Implement CSV export.
- Implement JSON export.
- Implement Excel export (planned; not available in the current release).
- Generate Markdown reports.
- Include reproducibility metadata.
- Document data limitations.

Deliverables:

- Export module
- Reproducible reports
- Research summaries

### Phase 10 — Testing and Release

Tasks:

- Write unit tests.
- Write integration tests.
- Test PubMed retrieval.
- Test extraction schema validation.
- Test database integrity.
- Test dashboard workflows.
- Document installation and usage.
- Prepare GitHub release.

Deliverables:

- Tested application
- Installation instructions
- User documentation
- GitHub repository
- Initial release

## 8. Scientific Quality and Reproducibility

Reproducibility is a core design requirement.

The platform should record:

- Exact PubMed query
- Search execution date and time
- NCBI retrieval parameters
- Retrieved PMID identifiers
- Original article metadata
- Preprocessing configuration
- LLM model identifier and version
- Prompt version
- Extraction timestamp
- Validation results
- Software and dependency versions

Every extracted biomarker claim should retain a link to its source article and supporting evidence sentence.

The system must distinguish between:

- Biomarker mentioned in an article
- Biomarker experimentally investigated
- Biomarker reported as statistically associated
- Biomarker proposed as a diagnostic, prognostic, or predictive candidate

These categories must not be treated as equivalent.

## 9. Data Quality and Scientific Limitations

The following limitations must be considered:

1. PubMed abstracts may not contain all experimental details.
2. Biomarker terminology may vary across publications.
3. LLM-generated outputs may contain unsupported statements.
4. Publication bias may affect observed biomarker frequencies.
5. Different study designs provide different levels and types of evidence.
6. Human and experimental findings must be analyzed separately.
7. Extraction performance must be evaluated against manually reviewed data.
8. Biomarker frequency must not be interpreted as clinical validity.

LungBioAI is a literature-mining and research-support platform, not a clinical diagnostic system.

## 10. Testing Strategy

Testing will be organized into four levels.

**Unit testing**

- PubMed XML parsing
- Text preprocessing
- JSON validation
- Biomarker normalization
- Database operations

**Integration testing**

- PubMed search and retrieval
- Retrieval and preprocessing
- LLM extraction and validation
- Validation and database storage

**System testing**

- Complete pipeline execution
- Dashboard navigation
- Data export
- Error handling

**Scientific evaluation**

- Human-annotated reference dataset
- Baseline comparison
- Precision, recall, and F1
- Evidence traceability

## 11. GitHub and Development Standards

The repository will follow these standards:

- English-only source code and documentation
- No emojis in the application interface
- PEP 8 coding conventions
- Descriptive function and variable names
- Modular architecture
- Clear docstrings
- Version-controlled prompts
- Reproducible configuration
- Automated testing
- Appropriate `.gitignore`
- No credentials or private API keys committed to GitHub
- No unnecessary large datasets or model weights committed to the repository

Raw data, generated outputs, local database files, and model artifacts should be managed separately from source code where appropriate.

## 12. Proposed Development Priorities

| Priority | Component                   | Importance |
| -------- | --------------------------- | ---------- |
| P0       | Project foundation          | Critical   |
| P0       | PubMed Search               | Critical   |
| P0       | Article Retrieval           | Critical   |
| P1       | Preprocessing               | High       |
| P1       | Local LLM extraction        | High       |
| P1       | Validation                  | High       |
| P1       | Database                    | High       |
| P2       | Analytics                   | Medium     |
| P2       | Export and Reports          | Medium     |
| P2       | Advanced dashboard features | Medium     |

## 13. Definition of Project Completion

The initial release will be considered complete when:

1. A user can execute a reproducible PubMed search.
2. The system can retrieve article metadata and abstracts.
3. Retrieved articles can be preprocessed and deduplicated.
4. A local LLM can extract structured biomarker information.
5. Each extraction contains source traceability.
6. Extraction results can be validated.
7. Validated records can be stored in SQLite.
8. Users can explore human and experimental evidence separately.
9. Results can be visualized and exported.
10. The entire workflow is documented and testable.

## 14. Long-Term Development Opportunities

Potential future extensions:

- Integration with additional literature databases
- Full-text analysis where legally accessible
- Biomedical entity normalization
- Integration with established biomedical ontologies
- Advanced biomarker relationship analysis
- Knowledge graph construction
- Comparative analysis across lung cancer subtypes
- Advanced evidence grading
- Multi-model extraction benchmarking
- PostgreSQL support
- Docker-based deployment
- Public research demonstration environment

## 15. Final Project Goal

The final objective is to deliver a modular, reproducible, and scientifically validated platform that converts PubMed lung cancer literature into structured biomarker evidence.

LungBioAI will combine biomedical literature retrieval, local artificial intelligence, evidence validation, structured data management, and interactive research analytics in a single software platform.

**Core principle: Every extracted biomarker claim must be traceable to its original scientific source and evaluated according to the type and strength of the available evidence.**

