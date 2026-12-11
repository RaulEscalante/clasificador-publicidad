
from fastapi import APIRouter, UploadFile, File, HTTPException
from PIL import Image, UnidentifiedImageError
from io import BytesIO

from app.services.classifier import classify_image
from app.database import get_connection

from pydantic import BaseModel
from pathlib import Path
from datetime import datetime

from app.services.image_conversion_service import convert_to_webp
from app.services.image_storage_service import (
    save_original_file,
    save_preview_file,
    organize_classified_files,
    restore_classified_files
)

from fastapi.responses import Response
from urllib.parse import quote

from app.database import STORAGE_DIR
from app.services.image_export_service import export_image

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


@router.get("/classified/{image_id}/download")
async def download_classified_image(
    image_id: int,
    format: str
):
    # 1. Validar el formato solicitado.
    supported_formats = {
        "png": ("image/png", "png"),
        "jpg": ("image/jpeg", "jpg"),
        "jpeg": ("image/jpeg", "jpg"),
        "webp": ("image/webp", "webp"),
        "pdf": ("application/pdf", "pdf")
    }

    output_format = format.lower().strip()

    if output_format not in supported_formats:
        raise HTTPException(
            status_code=400,
            detail="Formato de descarga no permitido."
        )

    # 2. Buscar el registro en SQLite.
    with get_connection() as connection:
        row = connection.execute("""
            SELECT
                id,
                original_filename,
                original_path,
                storage_path
            FROM classified_images
            WHERE id = ?
        """, (image_id,)).fetchone()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="No se encontró la imagen solicitada."
        )

    # 3. Obtener la ruta del archivo original.
    original_path = row["original_path"] or row["storage_path"]

    if not original_path:
        raise HTTPException(
            status_code=404,
            detail="El archivo original no tiene una ruta registrada."
        )

    try:
        storage_root = STORAGE_DIR.resolve()
        file_path = Path(original_path)

        if not file_path.is_absolute():
            file_path = storage_root / file_path

        file_path = file_path.resolve()

        # Impedir el acceso a archivos fuera de storage.
        try:
            file_path.relative_to(storage_root)
        except ValueError:
            raise HTTPException(
                status_code=403,
                detail="La ruta del archivo no está permitida."
            )

        if not file_path.is_file():
            raise HTTPException(
                status_code=404,
                detail="El archivo original no existe en el almacenamiento."
            )

        # 4. Leer el original y convertirlo.
        original_bytes = file_path.read_bytes()

        converted_bytes = export_image(
            original_bytes,
            row["original_filename"],
            output_format
        )

        # 5. Preparar el nombre del archivo descargado.
        mime_type, extension = supported_formats[output_format]

        original_name = Path(row["original_filename"]).stem
        download_filename = f"{original_name}.{extension}"

        # 6. Devolver el archivo convertido.
        return Response(
            content=converted_bytes,
            media_type=mime_type,
            headers={
                "Content-Disposition": (
                    f"attachment; filename*=UTF-8''"
                    f"{quote(download_filename)}"
                )
            }
        )

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except OSError:
        raise HTTPException(
            status_code=500,
            detail="No se pudo leer el archivo original."
        )

    except Exception as error:
        print(f"Error al exportar imagen {image_id}: {error}")

        raise HTTPException(
            status_code=500,
            detail="Ocurrió un error al generar el archivo convertido."
        )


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

    organized = None
    previous_original_path = None
    previous_preview_path = None

    try:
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

            # La revisión requiere una vista previa disponible.
            if (
                row["preview_status"] != "ready"
                or not row["preview_path"]
            ):
                raise HTTPException(
                    status_code=400,
                    detail="No se puede revisar una imagen sin vista previa."
                )

            previous_original_path = (
                row["original_path"] or row["storage_path"]
            )

            previous_preview_path = row["preview_path"]

            # 1. Organizar físicamente los archivos.
            organized = organize_classified_files(
                previous_original_path,
                previous_preview_path,
                data.category
            )

            reviewed_at = datetime.now().isoformat(
                timespec="seconds"
            )

            # 2. Actualizar las rutas y la categoría en SQLite.
            connection.execute("""
                UPDATE classified_images
                SET
                    category = ?,
                    requires_review = 0,
                    reviewed_at = ?,
                    original_path = ?,
                    preview_path = ?,
                    storage_path = ?
                WHERE id = ?
            """, (
                data.category,
                reviewed_at,
                organized["original_path"],
                organized["preview_path"],
                organized["storage_path"],
                image_id
            ))

    except Exception as error:

        # 3. Si falla SQLite, restaurar los archivos.
        if organized:
            try:
                restore_classified_files(
                    organized["original_path"],
                    organized["preview_path"],
                    previous_original_path,
                    previous_preview_path
                )

            except Exception:
                raise HTTPException(
                    status_code=500,
                    detail="Falló la actualización y no se pudieron restaurar los archivos."
                )

        if isinstance(error, HTTPException):
            raise error

        raise HTTPException(
            status_code=500,
            detail="No se pudo completar la revisión de la imagen."
        )

    return {
        "message": "Imagen revisada y organizada correctamente.",
        "id": image_id,
        "predicted_category": row["predicted_category"],
        "category": data.category,
        "confidence": row["confidence"],
        "requires_review": False,
        "reviewed_at": reviewed_at,
        "original_path": organized["original_path"],
        "preview_path": organized["preview_path"],
        "storage_path": organized["storage_path"]
    }
