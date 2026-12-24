"""
Text cleaning and preprocessing module for LungBioAI.
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path


def clean_text(value):
    """Normalize whitespace and remove unwanted control characters."""
    if not value:
        return ""

    text = str(value)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def preprocess_articles(articles):
    """Clean article records, remove duplicates, and flag missing fields."""

    processed = []
    seen_pmids = set()
    seen_titles = set()

    duplicate_count = 0

    for article in articles:
        item = {
            "pmid": clean_text(article.get("pmid")),
            "title": clean_text(article.get("title")),
            "abstract": clean_text(article.get("abstract")),
            "authors": [
                clean_text(author)
                for author in article.get("authors", [])
                if clean_text(author)
            ],
            "journal": clean_text(article.get("journal")),
            "publication_date": clean_text(
                article.get("publication_date")
            ),
            "doi": clean_text(article.get("doi")),
            "keywords": [
                clean_text(keyword)
                for keyword in article.get("keywords", [])
                if clean_text(keyword)
            ],
        }

        normalized_title = item["title"].casefold()
        pmid = item["pmid"]

        if pmid and pmid in seen_pmids:
            duplicate_count += 1
            continue

        if not pmid and normalized_title and normalized_title in seen_titles:
            duplicate_count += 1
            continue

        if pmid:
            seen_pmids.add(pmid)

        if normalized_title:
            seen_titles.add(normalized_title)

        missing_fields = [
            field
            for field in ("title", "abstract", "authors", "journal",
                          "publication_date", "doi")
            if not item[field]
        ]

        item["has_abstract"] = bool(item["abstract"])
        item["missing_fields"] = missing_fields
        item["data_quality"] = (
            "Complete" if not missing_fields else "Incomplete"
        )

        processed.append(item)

    return {
        "pipeline": "LungBioAI Preprocessing",
        "processing_date": datetime.now(timezone.utc).isoformat(),
        "input_records": len(articles),
        "processed_records": len(processed),
        "duplicates_removed": duplicate_count,
        "articles_without_abstract": sum(
            not item["has_abstract"] for item in processed
        ),
        "articles": processed,
    }


def load_latest_raw_data(input_dir="data/raw"):
    """Load the most recently saved PubMed JSON file."""

    files = sorted(
        Path(input_dir).glob("pubmed_articles_*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    if not files:
        raise FileNotFoundError(
            "No PubMed retrieval files found in data/raw."
        )

    with files[0].open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data, files[0]


def save_processed_data(data, output_dir="data/processed"):
    """Save processed records as JSON and CSV."""

    import csv

    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    json_path = directory / f"processed_articles_{timestamp}.json"
    csv_path = directory / f"processed_articles_{timestamp}.csv"

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    fields = [
        "pmid", "title", "abstract", "authors", "journal",
        "publication_date", "doi", "keywords",
        "has_abstract", "missing_fields", "data_quality",
    ]

    with csv_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for article in data["articles"]:
            row = article.copy()
            row["authors"] = "; ".join(row["authors"])
            row["keywords"] = "; ".join(row["keywords"])
            row["missing_fields"] = "; ".join(row["missing_fields"])
            writer.writerow(row)

    return json_path, csv_path
