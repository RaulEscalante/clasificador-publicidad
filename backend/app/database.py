from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
STORAGE_DIR = BASE_DIR / "storage"

LOGOS_DIR = STORAGE_DIR / "logos"
CLASSIFIED_DIR = STORAGE_DIR / "clasificados"
REVIEW_DIR = STORAGE_DIR / "revision"

# Nuevos directorios
ORIGINALS_DIR = STORAGE_DIR / "originales"
PREVIEWS_DIR = STORAGE_DIR / "previews"

DATABASE_PATH = DATA_DIR / "logos.db"


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    LOGOS_DIR.mkdir(parents=True, exist_ok=True)
    CLASSIFIED_DIR.mkdir(parents=True, exist_ok=True)
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)

    ORIGINALS_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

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

                -- Datos del archivo original y su vista previa
                original_path TEXT,
                preview_path TEXT,
                original_format TEXT,
                original_size INTEGER,
                preview_size INTEGER,
                preview_status TEXT DEFAULT 'pending',

                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Migraciones para bases de datos existentes
        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(classified_images)"
            ).fetchall()
        }

        migrations = {
            "predicted_category": "ALTER TABLE classified_images ADD COLUMN predicted_category TEXT",
            "reviewed_at": "ALTER TABLE classified_images ADD COLUMN reviewed_at TEXT",
            "original_path": "ALTER TABLE classified_images ADD COLUMN original_path TEXT",
            "preview_path": "ALTER TABLE classified_images ADD COLUMN preview_path TEXT",
            "original_format": "ALTER TABLE classified_images ADD COLUMN original_format TEXT",
            "original_size": "ALTER TABLE classified_images ADD COLUMN original_size INTEGER",
            "preview_size": "ALTER TABLE classified_images ADD COLUMN preview_size INTEGER",
            "preview_status": "ALTER TABLE classified_images ADD COLUMN preview_status TEXT DEFAULT 'pending'"
        }

        for column, sql in migrations.items():
            if column not in columns:
                connection.execute(sql)

        # Conservar la categoría original de los registros anteriores
        connection.execute("""
            UPDATE classified_images
            SET predicted_category = category
            WHERE predicted_category IS NULL
        """)

        # Los registros anteriores utilizan el mismo archivo para visualizar
        # y descargar. No se modifican sus archivos ni sus rutas.
        connection.execute("""
            UPDATE classified_images
            SET
                original_path = storage_path,
                preview_path = storage_path,
                preview_status = 'legacy'
            WHERE original_path IS NULL
        """)

    print("Base de datos inicializada correctamente.")