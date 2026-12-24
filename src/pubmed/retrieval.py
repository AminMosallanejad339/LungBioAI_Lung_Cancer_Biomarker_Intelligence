"""
PubMed article retrieval module for LungBioAI.
"""

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

import requests


BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
TOOL_NAME = "LungBioAI"


class PubMedRetrievalError(Exception):
    """Raised when PubMed article retrieval fails."""


def _get_text(element, path):
    node = element.find(path)
    return "".join(node.itertext()).strip() if node is not None else ""


def _parse_article(article):
    citation = article.find("MedlineCitation")
    if citation is None:
        return None

    article_data = citation.find("Article")
    if article_data is None:
        return None

    pmid = _get_text(citation, "PMID")
    title = _get_text(article_data, "ArticleTitle")

    abstract_parts = []
    for item in article_data.findall("Abstract/AbstractText"):
        text = "".join(item.itertext()).strip()
        section = item.attrib.get("Label") or item.attrib.get("NlmCategory")
        if text:
            abstract_parts.append(
                f"{section}: {text}" if section else text
            )

    authors = []
    for author in article_data.findall("AuthorList/Author"):
        collective = _get_text(author, "CollectiveName")
        if collective:
            authors.append(collective)
            continue

        last = _get_text(author, "LastName")
        first = _get_text(author, "ForeName")
        name = " ".join(part for part in [first, last] if part)
        if name:
            authors.append(name)

    journal = _get_text(article_data, "Journal/Title")
    pub_date = _get_text(article_data, "Journal/JournalIssue/PubDate/Year")

    if not pub_date:
        pub_date = _get_text(
            article_data, "Journal/JournalIssue/PubDate/MedlineDate"
        )

    doi = ""
    for item in article_data.findall("ELocationID"):
        if item.attrib.get("EIdType") == "doi":
            doi = "".join(item.itertext()).strip()
            break

    if not doi:
        for item in article.findall(
            "PubmedData/ArticleIdList/ArticleId"
        ):
            if item.attrib.get("IdType") == "doi":
                doi = "".join(item.itertext()).strip()
                break

    keywords = [
        "".join(item.itertext()).strip()
        for item in citation.findall("KeywordList/Keyword")
        if "".join(item.itertext()).strip()
    ]

    return {
        "pmid": pmid,
        "title": title,
        "abstract": "\n".join(abstract_parts),
        "authors": authors,
        "journal": journal,
        "publication_date": pub_date,
        "doi": doi,
        "keywords": keywords,
    }


def fetch_pubmed_articles(pmids):
    """Retrieve article metadata and abstracts for a list of PMIDs."""

    pmids = list(dict.fromkeys(str(p).strip() for p in pmids if str(p).strip()))

    if not pmids:
        raise ValueError("PMID list cannot be empty.")

    articles = []
    batch_size = 100

    params_base = {
        "db": "pubmed",
        "retmode": "xml",
        "tool": TOOL_NAME,
    }

    email = os.getenv("NCBI_EMAIL")
    api_key = os.getenv("NCBI_API_KEY")

    if email:
        params_base["email"] = email
    if api_key:
        params_base["api_key"] = api_key

    try:
        for start in range(0, len(pmids), batch_size):
            batch = pmids[start:start + batch_size]
            params = {
                **params_base,
                "id": ",".join(batch),
            }

            response = requests.get(
                f"{BASE_URL}/efetch.fcgi",
                params=params,
                timeout=60,
            )
            response.raise_for_status()

            root = ET.fromstring(response.content)

            for article in root.findall(".//PubmedArticle"):
                parsed = _parse_article(article)
                if parsed:
                    articles.append(parsed)

            if start + batch_size < len(pmids):
                time.sleep(0.4)

    except (requests.RequestException, ET.ParseError) as error:
        raise PubMedRetrievalError(
            f"PubMed retrieval failed: {error}"
        ) from error

    return {
        "database": "PubMed",
        "requested_records": len(pmids),
        "retrieved_records": len(articles),
        "retrieval_date": datetime.now(timezone.utc).isoformat(),
        "articles": articles,
    }


def save_articles(data, output_dir="data/raw"):
    """Save retrieved articles as a timestamped JSON file."""

    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = directory / f"pubmed_articles_{timestamp}.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    return output_path
