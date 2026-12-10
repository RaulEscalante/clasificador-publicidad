from pathlib import Path
from uuid import uuid4
import shutil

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


def organize_classified_files(original_path, preview_path, category):
    """
    Mueve el archivo original y su vista previa a la carpeta
    de la categoría confirmada.

    Devuelve las nuevas rutas relativas a STORAGE_DIR.
    """

    allowed_categories = {
        "Flyer_publicitario",
        "Banner_publicitario",
        "redes"
    }

    if category not in allowed_categories:
        raise ValueError("La categoría indicada no es válida.")

    storage_root = STORAGE_DIR.resolve()

    def resolve_storage_path(relative_path):
        if not relative_path:
            return None

        path = (STORAGE_DIR / relative_path).resolve()

        if not path.is_relative_to(storage_root):
            raise ValueError("La ruta del archivo no es válida.")

        return path

    original_source = resolve_storage_path(original_path)
    preview_source = resolve_storage_path(preview_path)

    if original_source is None or not original_source.is_file():
        raise FileNotFoundError(
            "No se encontró el archivo original."
        )

    # El identificador se obtiene de la carpeta del original.
    storage_key = original_source.parent.name

    destination_dir = CLASSIFIED_DIR / category / storage_key
    destination_dir.mkdir(parents=True, exist_ok=True)

    original_destination = destination_dir / original_source.name
    preview_destination = (
        destination_dir / preview_source.name
        if preview_source and preview_source.is_file()
        else None
    )

    moved_files = []

    try:
        shutil.move(
            str(original_source),
            str(original_destination)
        )
        moved_files.append(
            (original_destination, original_source)
        )

        if preview_destination:
            shutil.move(
                str(preview_source),
                str(preview_destination)
            )
            moved_files.append(
                (preview_destination, preview_source)
            )

    except Exception:
        # Si falla algún movimiento, restauramos los archivos.
        for current_path, previous_path in reversed(moved_files):
            previous_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )
            shutil.move(
                str(current_path),
                str(previous_path)
            )

        raise

    return {
        "original_path": str(
            original_destination.relative_to(storage_root)
        ),
        "preview_path": (
            str(preview_destination.relative_to(storage_root))
            if preview_destination
            else None
        ),
        "storage_path": (
            str(preview_destination.relative_to(storage_root))
            if preview_destination
            else str(original_destination.relative_to(storage_root))
        )
    }


def restore_classified_files(
    current_original_path,
    current_preview_path,
    previous_original_path,
    previous_preview_path
):
    """
    Devuelve los archivos a sus ubicaciones anteriores
    si falla la actualización de SQLite.
    """

    storage_root = STORAGE_DIR.resolve()

    def resolve_storage_path(relative_path):
        if not relative_path:
            return None

        path = (STORAGE_DIR / relative_path).resolve()

        if not path.is_relative_to(storage_root):
            raise ValueError("La ruta del archivo no es válida.")

        return path

    files_to_restore = [
        (current_original_path, previous_original_path),
        (current_preview_path, previous_preview_path)
    ]

    for current_relative, previous_relative in files_to_restore:
        if not current_relative or not previous_relative:
            continue

        current_path = resolve_storage_path(current_relative)
        previous_path = resolve_storage_path(previous_relative)

        if current_path.exists():
            previous_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            shutil.move(
                str(current_path),
                str(previous_path)
            )
