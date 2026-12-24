"""
LungBioAI - Local LLM Biomarker Extraction
"""

import json
import re
import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "qwen2.5:3b"


class ExtractionError(Exception):
    pass



def select_evidence(abstract, biomarker_name):
    """Select one exact source sentence containing the biomarker name."""
    if not isinstance(abstract, str) or not abstract.strip():
        return None

    if not isinstance(biomarker_name, str) or not biomarker_name.strip():
        return None

    protected = abstract.strip()
    abbreviations = ["e.g.", "i.e.", "Dr.", "Mr.", "Mrs.", "vs.", "etc."]

    for index, abbreviation in enumerate(abbreviations):
        protected = protected.replace(
            abbreviation,
            abbreviation.replace(".", f"<DOT{index}>")
        )

    parts = re.split(r"(?<=[.!?])\s+", protected)

    sentences = []
    for part in parts:
        for index, abbreviation in enumerate(abbreviations):
            part = part.replace(f"<DOT{index}>", ".")
        sentences.append(part.strip())

    terms = [
        term.strip()
        for term in re.split(r"\s*\(|\s*\)", biomarker_name)
        if term.strip()
    ]

    for sentence in sentences:
        if any(term.casefold() in sentence.casefold() for term in terms):
            return sentence

    return None


def extract_biomarkers(article, model=DEFAULT_MODEL):
    title = article.get("title", "")
    abstract = article.get("abstract", "")

    if not title and not abstract:
        raise ValueError("Article has no title or abstract.")

    prompt = f"""
You are an expert biomedical information extraction system.

Your task is to identify lung cancer biomarkers explicitly discussed
in the supplied article title and abstract.

Return valid JSON only, using exactly this structure:
{{
  "biomarkers": [
    {{
      "name": null,
      "gene_symbol": null,
      "biomarker_type": null,
      "cancer_type": null,
      "sample_type": null,
      "clinical_role": null,
      "regulation": null,
      "evidence": null,
      "confidence": 0.0
    }}
  ]
}}

SCIENTIFIC EXTRACTION RULES:

1. Biomarker identity:
- Identify the actual biomarker discussed in the abstract.
- Distinguish a biomarker from a gene, mutation, treatment, and
  clinical application.
- A clearly identified biomarker category may also be extracted
  when the abstract explicitly presents it as a biomarker group,
  even if no individual molecule is named.
- For such records, put the exact category name in the name field
  and use "Biomarker category" as biomarker_type.
- Do not classify general genetic factors, diagnostic methods,
  or therapeutic targets as biomarker categories unless the abstract
  explicitly supports that interpretation.
- Do not replace the main biomarker with a gene mutation that is
  merely an example of its clinical application.
- For example, circulating tumor DNA (ctDNA) is a biomarker.
  EGFR mutation testing can be an application of ctDNA analysis.
- Use the most specific name explicitly supported by the abstract.

2. Gene symbol:
- Provide an official gene symbol only when the biomarker is a gene
  or a specific genetic alteration.
- Use null when the biomarker is not itself a gene or gene alteration.

3. Evidence:
- Evidence must be an exact, character-for-character copy of
  ONE complete sentence from the supplied abstract.
- Do not add introductory words, explanations, or text from the title.
- Do not shorten, rewrite, correct, or combine any sentences.
- Before returning evidence, verify that the complete evidence string
  exists as a continuous substring in the abstract.
- If exact matching cannot be guaranteed, return null.
- Prefer the sentence that directly identifies the biomarker.

4. Regulation:
- Use only when the abstract explicitly reports increased or
  decreased expression or levels.
- Allowed values: "Upregulated", "Downregulated", or null.
- Do not use clinical benefits, convenience, safety, or cost
  as regulation evidence.

5. Other fields:
- Use null when information is not explicitly available.
- Do not infer sample type, cancer subtype, or clinical role
  without textual support.
- Keep clinical role concise and faithful to the abstract.

6. Confidence:
- Return a number between 0 and 1.
- This is the model's extraction confidence, not a clinical
  probability or measure of scientific validity.

7. Do not invent biomarkers.
- Return an empty biomarkers list when no supported biomarker
  is identified.
- Avoid duplicate entries for the same biomarker.

ARTICLE TITLE:
{title}

ABSTRACT:
{abstract}
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0},
            },
            timeout=300,
        )
        response.raise_for_status()
        content = response.json().get("response", "")
        data = json.loads(content)

    except requests.RequestException as error:
        raise ExtractionError(f"Ollama request failed: {error}") from error
    except (ValueError, KeyError) as error:
        raise ExtractionError(f"Invalid model response: {error}") from error

    biomarkers = data.get("biomarkers")

    if not isinstance(biomarkers, list):
        raise ExtractionError("Invalid biomarkers field.")

    for biomarker in biomarkers:
        if not isinstance(biomarker, dict):
            raise ExtractionError("Invalid biomarker record.")

        if (
            biomarker.get("biomarker_type") == "Biomarker category"
            and not biomarker.get("name")
        ):
            category_candidates = [
                "targetable cell surface proteins",
            ]

            abstract_lower = abstract.casefold()

            for candidate in category_candidates:
                if candidate.casefold() in abstract_lower:
                    biomarker["name"] = candidate
                    break

        biomarker["evidence"] = select_evidence(
            abstract,
            biomarker.get("name"),
        )

        confidence = biomarker.get("confidence")
        if confidence is not None:
            try:
                biomarker["confidence"] = max(
                    0.0, min(1.0, float(confidence))
                )
            except (TypeError, ValueError):
                biomarker["confidence"] = None

    return {
        "pmid": article.get("pmid"),
        "title": title,
        "abstract": abstract,
        "biomarkers": biomarkers,
        "model": model,
    }
