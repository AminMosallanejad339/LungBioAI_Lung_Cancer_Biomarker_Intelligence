"""
LungBioAI - SQLite database management.
"""

import sqlite3
from pathlib import Path


DEFAULT_DB_PATH = "database/lungbioai.db"


def get_connection(db_path=DEFAULT_DB_PATH):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database(db_path=DEFAULT_DB_PATH):
    with get_connection(db_path) as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pmid TEXT NOT NULL UNIQUE,
                title TEXT,
                biomarker_status TEXT NOT NULL DEFAULT 'unknown',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS biomarkers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER NOT NULL,
                name TEXT,
                gene_symbol TEXT,
                biomarker_type TEXT,
                cancer_type TEXT,
                sample_type TEXT,
                clinical_role TEXT,
                regulation TEXT,
                evidence TEXT,
                confidence REAL,
                is_valid INTEGER NOT NULL,
                is_duplicate INTEGER NOT NULL DEFAULT 0,
                validation_issues TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(article_id) REFERENCES articles(id),
                UNIQUE(article_id, name, gene_symbol)
            );

            CREATE INDEX IF NOT EXISTS idx_biomarker_name
            ON biomarkers(name);

            CREATE INDEX IF NOT EXISTS idx_biomarker_gene
            ON biomarkers(gene_symbol);

            CREATE INDEX IF NOT EXISTS idx_biomarker_valid
            ON biomarkers(is_valid);
        """)

        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(articles)"
            ).fetchall()
        }

        if "biomarker_status" not in columns:
            connection.execute("""
                ALTER TABLE articles
                ADD COLUMN biomarker_status TEXT NOT NULL DEFAULT 'unknown'
            """)


def import_validation_data(data, db_path=DEFAULT_DB_PATH):
    initialize_database(db_path)

    inserted_articles = 0
    inserted_biomarkers = 0
    updated_biomarkers = 0
    no_biomarker_articles = 0

    with get_connection(db_path) as connection:
        for record in data.get("records", []):
            pmid = str(record.get("pmid") or "").strip()

            if not pmid:
                continue

            status = record.get("status", "unknown")
            biomarker = record.get("biomarker") or {}

            if status == "no_biomarker_found":
                article_status = "no_biomarker_found"
                no_biomarker_articles += 1
            elif status == "valid":
                article_status = "has_biomarker"
            elif status == "invalid":
                article_status = "invalid_extraction"
            elif status == "duplicate":
                article_status = "has_biomarker"
            else:
                article_status = "unknown"

            article = connection.execute(
                "SELECT id FROM articles WHERE pmid = ?",
                (pmid,),
            ).fetchone()

            if article is None:
                cursor = connection.execute(
                    """
                    INSERT INTO articles (
                        pmid, title, biomarker_status
                    ) VALUES (?, ?, ?)
                    """,
                    (pmid, record.get("title"), article_status),
                )
                article_id = cursor.lastrowid
                inserted_articles += 1
            else:
                article_id = article["id"]
                connection.execute(
                    """
                    UPDATE articles
                    SET title = ?, biomarker_status = ?
                    WHERE id = ?
                    """,
                    (record.get("title"), article_status, article_id),
                )

            if status == "no_biomarker_found" or not biomarker:
                continue

            name = str(biomarker.get("name") or "").strip()
            gene_symbol = str(
                biomarker.get("gene_symbol") or ""
            ).strip()

            values = (
                article_id,
                name,
                gene_symbol,
                biomarker.get("biomarker_type"),
                biomarker.get("cancer_type"),
                biomarker.get("sample_type"),
                biomarker.get("clinical_role"),
                biomarker.get("regulation"),
                biomarker.get("evidence"),
                biomarker.get("confidence"),
                int(bool(record.get("is_valid"))),
                int(bool(record.get("is_duplicate"))),
                "; ".join(record.get("issues", [])),
            )

            existing = connection.execute(
                """
                SELECT id FROM biomarkers
                WHERE article_id = ?
                AND name IS ?
                AND COALESCE(gene_symbol, '') = ?
                """,
                (article_id, name or None, gene_symbol),
            ).fetchone()

            if existing is None:
                connection.execute(
                    """
                    INSERT INTO biomarkers (
                        article_id, name, gene_symbol, biomarker_type,
                        cancer_type, sample_type, clinical_role,
                        regulation, evidence, confidence, is_valid,
                        is_duplicate, validation_issues
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    values,
                )
                inserted_biomarkers += 1
            else:
                connection.execute(
                    """
                    UPDATE biomarkers SET
                        name = ?,
                        gene_symbol = ?,
                        biomarker_type = ?,
                        cancer_type = ?,
                        sample_type = ?,
                        clinical_role = ?,
                        regulation = ?,
                        evidence = ?,
                        confidence = ?,
                        is_valid = ?,
                        is_duplicate = ?,
                        validation_issues = ?
                    WHERE id = ?
                    """,
                    values[1:] + (existing["id"],),
                )
                updated_biomarkers += 1

    return {
        "inserted_articles": inserted_articles,
        "inserted_biomarkers": inserted_biomarkers,
        "updated_biomarkers": updated_biomarkers,
        "no_biomarker_articles": no_biomarker_articles,
    }


def get_database_statistics(db_path=DEFAULT_DB_PATH):
    initialize_database(db_path)

    with get_connection(db_path) as connection:
        articles = connection.execute(
            "SELECT COUNT(*) FROM articles"
        ).fetchone()[0]

        biomarkers = connection.execute(
            "SELECT COUNT(*) FROM biomarkers"
        ).fetchone()[0]

        valid = connection.execute(
            "SELECT COUNT(*) FROM biomarkers WHERE is_valid = 1"
        ).fetchone()[0]

        invalid = connection.execute(
            "SELECT COUNT(*) FROM biomarkers WHERE is_valid = 0"
        ).fetchone()[0]

        no_biomarker = connection.execute(
            """
            SELECT COUNT(*) FROM articles
            WHERE biomarker_status = 'no_biomarker_found'
            """
        ).fetchone()[0]

    return {
        "articles": articles,
        "biomarkers": biomarkers,
        "valid": valid,
        "invalid": invalid,
        "no_biomarker": no_biomarker,
    }


def get_biomarkers(db_path=DEFAULT_DB_PATH):
    initialize_database(db_path)

    with get_connection(db_path) as connection:
        rows = connection.execute("""
            SELECT
                a.pmid,
                a.title,
                a.biomarker_status,
                b.name,
                b.gene_symbol,
                b.biomarker_type,
                b.cancer_type,
                b.sample_type,
                b.clinical_role,
                b.regulation,
                b.evidence,
                b.confidence,
                b.is_valid,
                b.is_duplicate,
                b.validation_issues
            FROM biomarkers b
            JOIN articles a ON a.id = b.article_id
            ORDER BY b.name
        """).fetchall()

    return [dict(row) for row in rows]
