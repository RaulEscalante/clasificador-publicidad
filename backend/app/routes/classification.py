
from fastapi import APIRouter, UploadFile, File, HTTPException
from PIL import Image, UnidentifiedImageError
from io import BytesIO

from app.services.classifier import classify_image
from app.services.image_storage_service import save_classified_image
from app.database import get_connection

from pydantic import BaseModel
from pathlib import Path
from datetime import datetime
import shutil

from app.services.image_conversion_service import convert_to_webp
from app.services.image_storage_service import (
    save_original_file,
    save_preview_file
)

from app.database import CLASSIFIED_DIR, REVIEW_DIR

router = APIRouter(
    prefix="/api",
    tags=["Clasificación"]
)

CONFIDENCE_THRESHOLD = 70.0



@router.post("/classify")
async def classify_images(files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(
            status_code=400,
            detail="Debes seleccionar al menos un archivo."
        )

    allowed_extensions = {
        ".jpg", ".jpeg", ".png", ".webp",
        ".psd", ".ai", ".pdf", ".svg"
    }

    max_file_size = 30 * 1024 * 1024  # 30 MB

    results = []

    for file in files:
        try:
            filename = file.filename or "archivo_sin_nombre"
            extension = Path(filename).suffix.lower()

            if extension not in allowed_extensions:
                results.append({
                    "filename": filename,
                    "error": "Formato de archivo no permitido."
                })
                continue

            file_bytes = await file.read()

            if not file_bytes:
                results.append({
                    "filename": filename,
                    "error": "El archivo está vacío."
                })
                continue

            if len(file_bytes) > max_file_size:
                results.append({
                    "filename": filename,
                    "error": "El archivo supera el límite de 30 MB."
                })
                continue

            # 1. Guardar el original sin modificarlo.
            original = save_original_file(file_bytes, filename)

            # Identificador único para relacionar original y vista previa.
            storage_key = original["storage_key"]

            # 2. Generar la vista previa WebP.
            try:
                preview_bytes = convert_to_webp(file_bytes, filename)

                preview = save_preview_file(
                    preview_bytes,
                    storage_key
                )

                preview_status = "ready"

            except Exception as conversion_error:
                preview = {
                    "preview_path": None,
                    "preview_size": None
                }

                preview_status = "failed"

            # Valores predeterminados si no se puede clasificar.
            predicted_category = None
            category = "revision"
            confidence = 0.0
            requires_review = True
            classification_error = None

            # 3. Clasificar utilizando la vista previa.
            if preview_status == "ready":
                try:
                    prediction = classify_image(preview_bytes)

                    predicted_category = prediction["category"]
                    category = predicted_category
                    confidence = prediction["confidence"]
                    requires_review = (
                        confidence < CONFIDENCE_THRESHOLD
                    )

                    if requires_review:
                        category = "revision"

                except Exception as classification_error:
                    classification_error = str(classification_error)

            # 4. Registrar la información en SQLite.
            stored_filename = f"{storage_key}{extension}"

            with get_connection() as connection:
                cursor = connection.execute("""
                    INSERT INTO classified_images (
                        original_filename,
                        stored_filename,
                        storage_path,
                        predicted_category,
                        category,
                        confidence,
                        requires_review,
                        original_path,
                        preview_path,
                        original_format,
                        original_size,
                        preview_size,
                        preview_status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    original["original_filename"],
                    stored_filename,
                    original["original_path"],
                    predicted_category,
                    category,
                    confidence,
                    int(requires_review),
                    original["original_path"],
                    preview["preview_path"],
                    original["original_format"],
                    original["original_size"],
                    preview["preview_size"],
                    preview_status
                ))

                image_id = cursor.lastrowid

            results.append({
                "id": image_id,
                "filename": original["original_filename"],
                "predicted_category": predicted_category,
                "category": category,
                "confidence": confidence,
                "requires_review": requires_review,
                "original_path": original["original_path"],
                "preview_path": preview["preview_path"],
                "preview_status": preview_status,
                "error": (
                    "No se pudo generar la vista previa."
                    if preview_status == "failed"
                    else (
                        "No se pudo clasificar el archivo."
                        if classification_error
                        else None
                    )
                )
            })

        except Exception as error:
            results.append({
                "filename": file.filename,
                "error": f"No se pudo procesar el archivo: {str(error)}"
            })

        finally:
            await file.close()

    return {
        "total": len(results),
        "threshold": CONFIDENCE_THRESHOLD,
        "results": results
    }

from app.database import STORAGE_DIR


@router.get("/classified")
async def get_classified_images(category: str | None = None):
    with get_connection() as connection:
        if category:
            cursor = connection.execute("""
                SELECT *
                FROM classified_images
                WHERE category = ?
                ORDER BY created_at DESC
            """, (category,))
        else:
            cursor = connection.execute("""
                SELECT *
                FROM classified_images
                ORDER BY created_at DESC
            """)

        rows = cursor.fetchall()

    images = []

    for row in rows:
        # Los registros nuevos muestran el WebP.
        # Los antiguos conservan su ruta original como alternativa.
        preview_path = row["preview_path"] or row["storage_path"]

        images.append({
            "id": row["id"],
            "filename": row["original_filename"],

            "predicted_category": row["predicted_category"],
            "category": row["category"],
            "confidence": row["confidence"],
            "requires_review": bool(row["requires_review"]),
            "reviewed_at": row["reviewed_at"],

            # Ruta utilizada para visualizar la imagen.
            "storage_path": preview_path,

            # Rutas y datos del archivo original.
            "original_path": row["original_path"] or row["storage_path"],
            "original_format": row["original_format"],
            "original_size": row["original_size"],

            # Información de la vista previa.
            "preview_path": row["preview_path"],
            "preview_size": row["preview_size"],
            "preview_status": row["preview_status"],

            "created_at": row["created_at"]
        })

    return {
        "total": len(images),
        "images": images
    }

CATEGORIES = [
    "Flyer_publicitario",
    "Banner_publicitario",
    "redes"
]


class ReviewRequest(BaseModel):
    category: str


@router.put("/classified/{image_id}/review")
async def review_classified_image(
    image_id: int,
    data: ReviewRequest
):
    if data.category not in CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail="La categoría seleccionada no es válida."
        )

    with get_connection() as connection:

        row = connection.execute("""
            SELECT *
            FROM classified_images
            WHERE id = ?
        """, (image_id,)).fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail="No se encontró la imagen."
            )

        old_path = Path(row["storage_path"])

        source = STORAGE_DIR / old_path

        if not source.exists():
            raise HTTPException(
                status_code=404,
                detail="No se encontró el archivo de imagen."
            )

        destination_dir = CLASSIFIED_DIR / data.category
        destination_dir.mkdir(parents=True, exist_ok=True)

        destination = destination_dir / row["stored_filename"]

        if source.resolve() != destination.resolve():
            shutil.move(str(source), str(destination))

        new_storage_path = str(
            destination.relative_to(STORAGE_DIR)
        )

        connection.execute("""
            UPDATE classified_images
            SET
                category = ?,
                requires_review = 0,
                reviewed_at = ?
                ,
                storage_path = ?
            WHERE id = ?
        """, (
            data.category,
            datetime.now().isoformat(timespec="seconds"),
            new_storage_path,
            image_id
        ))

    return {
        "message": "Imagen revisada correctamente.",
        "id": image_id,
        "predicted_category": row["predicted_category"],
        "category": data.category,
        "requires_review": False,
        "storage_path": new_storage_path
    }