"""
LungBioAI - Biomarker validation module.
"""

import re


REQUIRED_FIELDS = [
    "name",
    "gene_symbol",
    "biomarker_type",
    "cancer_type",
    "sample_type",
    "clinical_role",
    "regulation",
    "evidence",
    "confidence",
]


def normalize_text(value):
    return re.sub(r"\s+", " ", str(value)).strip().casefold()


def validate_biomarker(biomarker, abstract=""):
    issues = []

    for field in REQUIRED_FIELDS:
        if field not in biomarker:
            issues.append(f"Missing field: {field}")

    name = biomarker.get("name")
    if not isinstance(name, str) or not name.strip():
        issues.append("Biomarker name is missing or invalid.")

    confidence = biomarker.get("confidence")
    if confidence is None:
        issues.append("Confidence is missing.")
    else:
        try:
            confidence = float(confidence)
            if not 0 <= confidence <= 1:
                issues.append("Confidence must be between 0 and 1.")
        except (TypeError, ValueError):
            issues.append("Confidence must be numeric.")

    evidence = biomarker.get("evidence")
    if not isinstance(evidence, str) or not evidence.strip():
        issues.append("Evidence is missing.")
    elif not isinstance(abstract, str) or not abstract.strip():
        issues.append(
            "Source abstract is missing; evidence grounding could not be checked."
        )
    elif normalize_text(evidence) not in normalize_text(abstract):
        issues.append("Evidence was not found in the abstract after whitespace normalization.")

    return {
        "is_valid": len(issues) == 0,
        "issues": issues,
    }


def validate_extraction(extraction):
    validated = []
    seen = set()

    articles = extraction.get("articles", [])

    if not isinstance(articles, list):
        raise ValueError("Extraction articles must be a list.")

    no_biomarker_articles = 0

    for article in articles:
        if not isinstance(article, dict):
            continue

        abstract = article.get("abstract", "")
        biomarkers = article.get("biomarkers", [])

        if not isinstance(biomarkers, list):
            continue

        has_identifiable_biomarker = any(
            isinstance(item, dict)
            and any(
                isinstance(item.get(field), str) and item[field].strip()
                for field in ("name", "gene_symbol", "biomarker_type")
            )
            for item in biomarkers
        )

        if not has_identifiable_biomarker:
            no_biomarker_articles += 1
            validated.append({
                "pmid": article.get("pmid"),
                "title": article.get("title"),
                "biomarker": None,
                "status": "no_biomarker_found",
                "is_valid": None,
                "is_duplicate": False,
                "issues": [],
            })
            continue

        for biomarker in biomarkers:
            if not isinstance(biomarker, dict):
                continue

            if not any(
                isinstance(biomarker.get(field), str)
                and biomarker[field].strip()
                for field in ("name", "gene_symbol", "biomarker_type")
            ):
                continue
            if not isinstance(biomarker, dict):
                continue

            result = validate_biomarker(biomarker, abstract)

            key = (
                str(article.get("pmid", "")),
                str(biomarker.get("name") or "").casefold().strip(),
                str(biomarker.get("gene_symbol") or "").casefold().strip(),
            )

            duplicate = bool(key[1] or key[2]) and key in seen
            if key[1] or key[2]:
                seen.add(key)

            is_valid = result["is_valid"] and not duplicate

            validated.append({
                "pmid": article.get("pmid"),
                "title": article.get("title"),
                "biomarker": biomarker,
                "status": (
                    "invalid" if not result["is_valid"]
                    else "duplicate" if duplicate
                    else "valid"
                ),
                "is_valid": result["is_valid"],
                "is_duplicate": duplicate,
                "issues": result["issues"],
            })

    return {
        "total_records": len(validated),
        "valid_records": sum(
            item["status"] == "valid" for item in validated
        ),
        "invalid_records": sum(
            item["status"] == "invalid" for item in validated
        ),
        "duplicate_records": sum(
            item["status"] == "duplicate" for item in validated
        ),
        "no_biomarker_found": no_biomarker_articles,
        "records": validated,
    }
