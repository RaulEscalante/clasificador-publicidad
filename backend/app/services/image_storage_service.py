
from pathlib import Path
from uuid import uuid4

from app.database import CLASSIFIED_DIR, REVIEW_DIR


def save_classified_image(image_bytes, filename, category, requires_review):
    """
    Guarda una copia de la imagen clasificada.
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
        "storage_path": str(destination.relative_to(CLASSIFIED_DIR.parent))
    }
