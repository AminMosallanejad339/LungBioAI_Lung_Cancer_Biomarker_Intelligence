
"""
PubMed search module for LungBioAI.

This module provides functions to search PubMed using NCBI E-utilities
and retrieve matching PubMed identifiers (PMIDs).
"""

from datetime import datetime, timezone
from typing import Any
import os

import requests


# NCBI configuration
TOOL_NAME = "LungBioAI"
BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


DEFAULT_QUERY = """
(
    "Lung Neoplasms"[Mesh]
    OR "lung cancer"[tiab]
    OR "lung cancers"[tiab]
    OR "lung neoplasm"[tiab]
    OR "pulmonary cancer"[tiab]
)
AND
(
    "Biomarkers, Tumor"[Mesh]
    OR biomarker*[tiab]
    OR "tumor marker"[tiab]
    OR "tumour marker"[tiab]
    OR "molecular marker"[tiab]
)
""".strip()


class PubMedSearchError(Exception):
    """Raised when a PubMed search request fails."""


def search_pubmed(
    query: str,
    max_results: int = 100,
    sort: str = "relevance",
) -> dict[str, Any]:
    """
    Search PubMed and return matching PMIDs and search metadata.

    Parameters
    ----------
    query : str
        PubMed search query.
    max_results : int
        Maximum number of PMIDs to retrieve.
    sort : str
        PubMed sorting method.

    Returns
    -------
    dict
        Search metadata and a list of PMIDs.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if max_results < 1:
        raise ValueError("max_results must be greater than zero.")

    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "sort": sort,
        "retmode": "json",
        "tool": TOOL_NAME,
    }

    email = os.getenv("NCBI_EMAIL")
    api_key = os.getenv("NCBI_API_KEY")
    if email:
        params["email"] = email
    if api_key:
        params["api_key"] = api_key

    try:
        response = requests.get(
            f"{BASE_URL}/esearch.fcgi",
            params=params,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()

    except (requests.RequestException, ValueError) as error:
        raise PubMedSearchError(
            f"PubMed search request failed: {error}"
        ) from error

    search_result = data.get("esearchresult", {})

    if "error" in search_result:
        raise PubMedSearchError(search_result["error"])

    pmids = search_result.get("idlist", [])

    return {
        "query": query,
        "database": "PubMed",
        "total_results": int(search_result.get("count", 0)),
        "retrieved_results": len(pmids),
        "pmids": pmids,
        "sort": sort,
        "search_date": datetime.now(timezone.utc).isoformat(),
        "webenv": search_result.get("webenv"),
        "query_key": search_result.get("querykey"),
    }
