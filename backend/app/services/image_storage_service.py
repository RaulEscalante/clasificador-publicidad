from pathlib import Path
from uuid import uuid4

from app.database import (
    CLASSIFIED_DIR,
    REVIEW_DIR,
    STORAGE_DIR,
    ORIGINALS_DIR,
    PREVIEWS_DIR
)


def save_classified_image(image_bytes, filename, category, requires_review):
    """
    Función anterior.
    Se mantiene para garantizar compatibilidad con el endpoint actual.
    """

    if requires_review:
        destination_dir = REVIEW_DIR
    else:
        destination_dir = CLASSIFIED_DIR / category

    destination_dir.mkdir(parents=True, exist_ok=True)

    extension = Path(filename).suffix.lower() or ".jpg"
    stored_filename = f"{uuid4().hex}{extension}"

    destination = destination_dir / stored_filename

    with open(destination, "wb") as image_file:
        image_file.write(image_bytes)

    return {
        "stored_filename": stored_filename,
        "storage_path": str(destination.relative_to(STORAGE_DIR))
    }


def save_original_file(image_bytes, filename):
    """
    Guarda el archivo original sin modificar sus bytes.
    Genera un identificador único para relacionarlo con su vista previa.
    """

    # Evitar que el nombre incluya rutas proporcionadas por el usuario.
    safe_filename = Path(
        filename.replace("\\", "/")
    ).name

    if not safe_filename:
        safe_filename = "archivo_sin_nombre"

    storage_key = uuid4().hex

    destination_dir = ORIGINALS_DIR / storage_key
    destination_dir.mkdir(parents=True, exist_ok=True)

    destination = destination_dir / safe_filename
    destination.write_bytes(image_bytes)

    return {
        "storage_key": storage_key,
        "original_filename": safe_filename,
        "original_path": str(destination.relative_to(STORAGE_DIR)),
        "original_format": Path(safe_filename).suffix.lower().lstrip("."),
        "original_size": len(image_bytes)
    }


def save_preview_file(preview_bytes, storage_key):
    """
    Guarda la vista previa optimizada en formato WebP.
    """

    destination_dir = PREVIEWS_DIR / storage_key
    destination_dir.mkdir(parents=True, exist_ok=True)

    destination = destination_dir / "preview.webp"
    destination.write_bytes(preview_bytes)

    return {
        "preview_path": str(destination.relative_to(STORAGE_DIR)),
        "preview_size": len(preview_bytes)
    }