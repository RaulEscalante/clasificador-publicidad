
from fastapi import APIRouter, UploadFile, File, HTTPException
from PIL import Image, UnidentifiedImageError
from io import BytesIO

from app.services.classifier import classify_image
from app.services.image_storage_service import save_classified_image
from app.database import get_connection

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
            detail="Debes seleccionar al menos una imagen."
        )

    results = []

    for file in files:
        image_bytes = await file.read()

        try:
            image = Image.open(BytesIO(image_bytes))
            image.verify()

            prediction = classify_image(image_bytes)

            confidence = prediction["confidence"]
            category = prediction["category"]

            requires_review = confidence < CONFIDENCE_THRESHOLD

            # Guardar copia de la imagen.
            storage = save_classified_image(
                image_bytes,
                file.filename or "imagen.jpg",
                category,
                requires_review
            )

            # Registrar clasificación en SQLite.
            with get_connection() as connection:
                cursor = connection.execute("""
                    INSERT INTO classified_images (
                        original_filename,
                        stored_filename,
                        storage_path,
                        category,
                        confidence,
                        requires_review
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    file.filename or "imagen.jpg",
                    storage["stored_filename"],
                    storage["storage_path"],
                    category,
                    confidence,
                    int(requires_review)
                ))

                image_id = cursor.lastrowid

            results.append({
                "id": image_id,
                "filename": file.filename,
                "category": category,
                "confidence": confidence,
                "requires_review": requires_review,
                "storage_path": storage["storage_path"]
            })

        except (UnidentifiedImageError, OSError, ValueError):
            results.append({
                "filename": file.filename,
                "error": "El archivo no es una imagen válida."
            })

        finally:
            await file.close()

    return {
        "total": len(results),
        "threshold": CONFIDENCE_THRESHOLD,
        "results": results
    }


from pathlib import Path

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

    return {
        "total": len(rows),
        "images": [
            {
                "id": row["id"],
                "filename": row["original_filename"],
                "category": row["category"],
                "confidence": row["confidence"],
                "requires_review": bool(row["requires_review"]),
                "storage_path": row["storage_path"],
                "created_at": row["created_at"]
            }
            for row in rows
        ]
    }
