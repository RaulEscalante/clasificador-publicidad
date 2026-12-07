
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
STORAGE_DIR = BASE_DIR / "storage"

LOGOS_DIR = STORAGE_DIR / "logos"
CLASSIFIED_DIR = STORAGE_DIR / "clasificados"
REVIEW_DIR = STORAGE_DIR / "revision"

DATABASE_PATH = DATA_DIR / "logos.db"


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    LOGOS_DIR.mkdir(parents=True, exist_ok=True)
    CLASSIFIED_DIR.mkdir(parents=True, exist_ok=True)
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_database():
    with get_connection() as connection:

        # Empresas
        connection.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Logos registrados
        connection.execute("""
            CREATE TABLE IF NOT EXISTS company_logos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (company_id)
                REFERENCES companies(id)
                ON DELETE CASCADE
            )
        """)

        # Embeddings DINOv2
        connection.execute("""
            CREATE TABLE IF NOT EXISTS logo_embeddings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                logo_id INTEGER NOT NULL UNIQUE,
                embedding TEXT NOT NULL,
                model_name TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (logo_id)
                REFERENCES company_logos(id)
                ON DELETE CASCADE
            )
        """)

        # Diseños publicitarios clasificados
        connection.execute("""
            CREATE TABLE IF NOT EXISTS classified_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                original_filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL UNIQUE,
                storage_path TEXT NOT NULL,

                predicted_category TEXT,
                category TEXT NOT NULL,
                confidence REAL NOT NULL,
                requires_review INTEGER DEFAULT 0,
                reviewed_at TEXT,

                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Migración para bases de datos existentes
        columns = [
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(classified_images)"
            ).fetchall()
        ]

        if "predicted_category" not in columns:
            connection.execute("""
                ALTER TABLE classified_images
                ADD COLUMN predicted_category TEXT
            """)

        if "reviewed_at" not in columns:
            connection.execute("""
                ALTER TABLE classified_images
                ADD COLUMN reviewed_at TEXT
            """)

        # Conservar la categoría original de los registros anteriores
        connection.execute("""
            UPDATE classified_images
            SET predicted_category = category
            WHERE predicted_category IS NULL
        """)

    print("Base de datos inicializada correctamente.")
