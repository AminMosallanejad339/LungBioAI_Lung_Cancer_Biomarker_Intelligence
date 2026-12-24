import tempfile
import unittest
from pathlib import Path

from src.database.db import (
    initialize_database,
    import_validation_data,
    get_database_statistics,
    get_biomarkers,
)


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.temp_dir.name) / "test.db")
        initialize_database(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def sample_record(self):
        return {
            "pmid": "1001",
            "title": "EGFR in lung cancer",
            "status": "valid",
            "is_valid": True,
            "is_duplicate": False,
            "issues": [],
            "biomarker": {
                "name": "EGFR",
                "gene_symbol": "EGFR",
                "biomarker_type": "Genomic",
                "cancer_type": "Lung cancer",
                "sample_type": "Tissue",
                "clinical_role": "Diagnostic",
                "regulation": None,
                "evidence": "EGFR mutations are associated with lung cancer.",
                "confidence": 0.95,
            },
        }

    def test_database_initialization(self):
        stats = get_database_statistics(self.db_path)
        self.assertEqual(stats["articles"], 0)
        self.assertEqual(stats["biomarkers"], 0)

    def test_imports_article_and_biomarker(self):
        result = import_validation_data(
            {"records": [self.sample_record()]},
            self.db_path,
        )

        self.assertEqual(result["inserted_articles"], 1)
        self.assertEqual(result["inserted_biomarkers"], 1)

        stats = get_database_statistics(self.db_path)
        self.assertEqual(stats["articles"], 1)
        self.assertEqual(stats["biomarkers"], 1)

    def test_import_updates_existing_biomarker(self):
        record = self.sample_record()
        import_validation_data({"records": [record]}, self.db_path)

        record["biomarker"]["confidence"] = 0.99
        result = import_validation_data(
            {"records": [record]},
            self.db_path,
        )

        self.assertEqual(result["inserted_articles"], 0)
        self.assertEqual(result["inserted_biomarkers"], 0)
        self.assertEqual(result["updated_biomarkers"], 1)

        biomarkers = get_biomarkers(self.db_path)
        self.assertEqual(len(biomarkers), 1)
        self.assertAlmostEqual(biomarkers[0]["confidence"], 0.99)

    def test_imports_article_without_biomarker(self):
        record = {
            "pmid": "1002",
            "title": "Lung cancer study",
            "status": "no_biomarker_found",
            "biomarker": None,
            "is_valid": None,
            "is_duplicate": False,
            "issues": [],
        }

        result = import_validation_data(
            {"records": [record]},
            self.db_path,
        )

        self.assertEqual(result["inserted_articles"], 1)
        self.assertEqual(result["no_biomarker_articles"], 1)
        self.assertEqual(result["inserted_biomarkers"], 0)

        stats = get_database_statistics(self.db_path)
        self.assertEqual(stats["no_biomarker"], 1)
        self.assertEqual(stats["biomarkers"], 0)

    def test_skips_records_without_pmid(self):
        record = self.sample_record()
        record["pmid"] = ""

        result = import_validation_data(
            {"records": [record]},
            self.db_path,
        )

        self.assertEqual(result["inserted_articles"], 0)
        self.assertEqual(
            get_database_statistics(self.db_path)["articles"],
            0,
        )

    def test_get_biomarkers_returns_article_information(self):
        import_validation_data(
            {"records": [self.sample_record()]},
            self.db_path,
        )

        records = get_biomarkers(self.db_path)

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["pmid"], "1001")
        self.assertEqual(records[0]["name"], "EGFR")
        self.assertEqual(records[0]["biomarker_status"], "has_biomarker")


if __name__ == "__main__":
    unittest.main()
