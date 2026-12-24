import tempfile
import unittest

from pathlib import Path

from src.preprocessing.cleaning import (
    clean_text,
    preprocess_articles,
    save_processed_data,
)
from src.validation.validator import (
    validate_biomarker,
    validate_extraction,
)
from src.llm.extraction import select_evidence


class TestPreprocessing(unittest.TestCase):

    def test_clean_text_removes_html_and_extra_spaces(self):
        result = clean_text("  EGFR <b>mutation</b>   detected ")
        self.assertEqual(result, "EGFR mutation detected")

    def test_clean_text_handles_none(self):
        self.assertEqual(clean_text(None), "")

    def test_preprocessing_removes_duplicate_pmids(self):
        articles = [
            {"pmid": "1001", "title": "Article A", "abstract": "Text"},
            {"pmid": "1001", "title": "Article B", "abstract": "Text"},
        ]

        result = preprocess_articles(articles)

        self.assertEqual(result["input_records"], 2)
        self.assertEqual(result["processed_records"], 1)
        self.assertEqual(result["duplicates_removed"], 1)

    def test_preprocessing_identifies_missing_abstract(self):
        result = preprocess_articles([
            {"pmid": "1002", "title": "Article without abstract"}
        ])

        article = result["articles"][0]

        self.assertFalse(article["has_abstract"])
        self.assertIn("abstract", article["missing_fields"])
        self.assertEqual(article["data_quality"], "Incomplete")

    def test_save_processed_data_creates_json_and_csv(self):
        data = preprocess_articles([
            {
                "pmid": "1003",
                "title": "Test article",
                "abstract": "Test abstract",
                "authors": ["Author A"],
                "journal": "Test Journal",
                "publication_date": "2026",
                "doi": "10.1000/test",
                "keywords": ["lung cancer"],
            }
        ])

        with tempfile.TemporaryDirectory() as temp_dir:
            json_path, csv_path = save_processed_data(data, temp_dir)

            self.assertTrue(json_path.exists())
            self.assertTrue(csv_path.exists())
            self.assertGreater(json_path.stat().st_size, 0)
            self.assertGreater(csv_path.stat().st_size, 0)


class TestEvidenceSelection(unittest.TestCase):

    def test_selects_exact_sentence(self):
        abstract = (
            "Lung cancer is common. "
            "EGFR mutations are important biomarkers. "
            "Treatment outcomes vary."
        )

        evidence = select_evidence(abstract, "EGFR")

        self.assertEqual(
            evidence,
            "EGFR mutations are important biomarkers."
        )

    def test_handles_abbreviations(self):
        abstract = (
            "Circulating tumor DNA (ctDNA), i.e., DNA shed from "
            "tumor cells, is a useful biomarker. "
            "Further research is needed."
        )

        evidence = select_evidence(abstract, "ctDNA")

        self.assertEqual(
            evidence,
            "Circulating tumor DNA (ctDNA), i.e., DNA shed from "
            "tumor cells, is a useful biomarker."
        )

    def test_returns_none_when_biomarker_is_missing(self):
        self.assertIsNone(
            select_evidence("Lung cancer study.", "EGFR")
        )


class TestValidation(unittest.TestCase):

    def setUp(self):
        self.abstract = (
            "EGFR mutations are associated with lung cancer."
        )

        self.biomarker = {
            "name": "EGFR",
            "gene_symbol": "EGFR",
            "biomarker_type": "genomic",
            "cancer_type": "lung cancer",
            "sample_type": None,
            "clinical_role": None,
            "regulation": None,
            "evidence": self.abstract,
            "confidence": 0.95,
        }

    def test_valid_biomarker(self):
        result = validate_biomarker(
            self.biomarker,
            self.abstract,
        )

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["issues"], [])

    def test_rejects_confidence_above_one(self):
        biomarker = self.biomarker.copy()
        biomarker["confidence"] = 1.5

        result = validate_biomarker(biomarker, self.abstract)

        self.assertFalse(result["is_valid"])
        self.assertTrue(
            any("between 0 and 1" in issue for issue in result["issues"])
        )

    def test_rejects_evidence_not_in_abstract(self):
        biomarker = self.biomarker.copy()
        biomarker["evidence"] = "This sentence is not in the abstract."

        result = validate_biomarker(biomarker, self.abstract)

        self.assertFalse(result["is_valid"])

    def test_identifies_article_without_biomarker(self):
        result = validate_extraction({
            "articles": [
                {
                    "pmid": "1001",
                    "title": "No biomarker article",
                    "abstract": "General lung cancer research.",
                    "biomarkers": [],
                }
            ]
        })

        self.assertEqual(result["no_biomarker_found"], 1)
        self.assertEqual(
            result["records"][0]["status"],
            "no_biomarker_found",
        )

    def test_identifies_duplicate_biomarker(self):
        article = {
            "pmid": "1002",
            "title": "Duplicate test",
            "abstract": self.abstract,
            "biomarkers": [
                self.biomarker,
                self.biomarker.copy(),
            ],
        }

        result = validate_extraction({"articles": [article]})

        self.assertEqual(result["total_records"], 2)
        self.assertEqual(result["valid_records"], 1)
        self.assertEqual(result["duplicate_records"], 1)
        self.assertFalse(result["records"][1]["is_valid"])


    def test_duplicate_biomarker_is_explicitly_invalid(self):
        article = {
            "pmid": "1003",
            "title": "Duplicate validity regression",
            "abstract": self.abstract,
            "biomarkers": [
                self.biomarker.copy(),
                self.biomarker.copy(),
            ],
        }

        result = validate_extraction({"articles": [article]})
        duplicate_record = result["records"][1]

        self.assertEqual(duplicate_record["status"], "duplicate")
        self.assertTrue(duplicate_record["is_duplicate"])
        self.assertFalse(duplicate_record["is_valid"])


if __name__ == "__main__":
    unittest.main()
