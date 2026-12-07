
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

            storage = save_classified_image(
                image_bytes,
                file.filename or "imagen.jpg",
                category,
                requires_review
            )

            with get_connection() as connection:
                cursor = connection.execute("""
                    INSERT INTO classified_images (
                        original_filename,
                        stored_filename,
                        storage_path,
                        predicted_category,
                        category,
                        confidence,
                        requires_review
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    file.filename or "imagen.jpg",
                    storage["stored_filename"],
                    storage["storage_path"],
                    category,
                    category,
                    confidence,
                    int(requires_review)
                ))

                image_id = cursor.lastrowid

            results.append({
                "id": image_id,
                "filename": file.filename,
                "predicted_category": category,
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
                "predicted_category": row["predicted_category"],
                "category": row["category"],
                "confidence": row["confidence"],
                "requires_review": bool(row["requires_review"]),
                "reviewed_at": row["reviewed_at"],
                "storage_path": row["storage_path"],
                "created_at": row["created_at"]
            }
            for row in rows
        ]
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