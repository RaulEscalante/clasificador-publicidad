
from pathlib import Path
from uuid import uuid4
import shutil

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.logo_embedding_service import generate_and_save_embedding
from app.database import get_connection, LOGOS_DIR

from app.ml.dinov2 import generate_embedding
from app.services.logo_comparison_service import compare_logo_embedding

router = APIRouter(
    prefix="/api/logos",
    tags=["Logos de empresas"]
)

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post("/companies")
async def create_company(
    name: str = Form(...),
    files: list[UploadFile] = File(...)
):
    name = name.strip()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="El nombre de la empresa es obligatorio."
        )

    if not files:
        raise HTTPException(
            status_code=400,
            detail="Debes cargar al menos un logo."
        )

    for file in files:
        extension = Path(file.filename or "").suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Formato no permitido: {file.filename}"
            )

    saved_files = []

    with get_connection() as connection:

        existing = connection.execute(
            "SELECT id FROM companies WHERE name = ? COLLATE NOCASE",
            (name,)
        ).fetchone()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Esta empresa ya se encuentra registrada."
            )

        cursor = connection.execute(
            "INSERT INTO companies (name) VALUES (?)",
            (name,)
        )

        company_id = cursor.lastrowid
        company_dir = LOGOS_DIR / str(company_id)
        company_dir.mkdir(parents=True, exist_ok=True)

        try:
            for file in files:
                content = await file.read()

                if len(content) > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=400,
                        detail=f"El archivo {file.filename} supera los 5 MB."
                    )

                stored_filename = (
                    f"{uuid4().hex}{Path(file.filename).suffix.lower()}"
                )

                destination = company_dir / stored_filename

                with destination.open("wb") as buffer:
                    buffer.write(content)

                saved_files.append(destination)

                cursor = connection.execute(
                    """
                    INSERT INTO company_logos
                    (company_id, filename, stored_filename)
                    VALUES (?, ?, ?)
                    """,
                    (
                        company_id,
                        file.filename or stored_filename,
                        stored_filename
                    )
                )

                logo_id = cursor.lastrowid

                generate_and_save_embedding(
                    connection,
                    logo_id,
                    destination
                )

        except Exception:
            for path in saved_files:
                if path.exists():
                    path.unlink()

            if company_dir.exists():
                shutil.rmtree(company_dir)

            raise

    return {
        "message": "Empresa registrada correctamente.",
        "company_id": company_id,
        "name": name,
        "total_logos": len(saved_files)
    }

@router.post("/companies/{company_id}/logos")
async def add_company_logos(
    company_id: int,
    files: list[UploadFile] = File(...)
):
    if not files:
        raise HTTPException(
            status_code=400,
            detail="Debes seleccionar al menos un logo."
        )

    # Validar extensiones
    for file in files:
        extension = Path(file.filename or "").suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Formato no permitido: {file.filename}"
            )

    saved_files = []

    with get_connection() as connection:

        # Comprobar que la empresa existe
        company = connection.execute(
            "SELECT id, name FROM companies WHERE id = ?",
            (company_id,)
        ).fetchone()

        if not company:
            raise HTTPException(
                status_code=404,
                detail="La empresa no existe."
            )

        company_dir = LOGOS_DIR / str(company_id)
        company_dir.mkdir(parents=True, exist_ok=True)

        try:
            for file in files:

                # Leer como máximo 5 MB + 1 byte
                content = await file.read(MAX_FILE_SIZE + 1)

                if len(content) > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=400,
                        detail=f"El archivo {file.filename} supera los 5 MB."
                    )

                stored_filename = (
                    f"{uuid4().hex}{Path(file.filename).suffix.lower()}"
                )

                destination = company_dir / stored_filename

                with destination.open("wb") as buffer:
                    buffer.write(content)

                saved_files.append(destination)

                cursor = connection.execute(
                    """
                    INSERT INTO company_logos
                    (company_id, filename, stored_filename)
                    VALUES (?, ?, ?)
                    """,
                    (
                        company_id,
                        file.filename or stored_filename,
                        stored_filename
                    )
                )

                logo_id = cursor.lastrowid

                generate_and_save_embedding(
                    connection,
                    logo_id,
                    destination
                )

        except Exception:
            # Eliminar únicamente los archivos de esta operación
            for path in saved_files:
                if path.exists():
                    path.unlink()

            # Eliminar la carpeta solo si quedó vacía
            try:
                company_dir.rmdir()
            except OSError:
                pass

            raise

    return {
        "message": "Logos agregados correctamente.",
        "company_id": company_id,
        "name": company["name"],
        "total_logos_added": len(saved_files)
    }

@router.get("/companies")
def get_companies():

    with get_connection() as connection:

        companies = connection.execute("""
            SELECT
                c.id,
                c.name,
                c.created_at,
                l.id AS logo_id,
                l.filename,
                l.stored_filename
            FROM companies c
            LEFT JOIN company_logos l
                ON c.id = l.company_id
            ORDER BY c.id DESC, l.id ASC
        """).fetchall()

    result = {}

    for row in companies:

        company_id = row["id"]

        if company_id not in result:
            result[company_id] = {
                "id": company_id,
                "name": row["name"],
                "created_at": row["created_at"],
                "logos": []
            }

        if row["logo_id"] is not None:
            result[company_id]["logos"].append({
                "id": row["logo_id"],
                "filename": row["filename"],
                "url": (
                    f"/storage/logos/{company_id}/"
                    f"{row['stored_filename']}"
                )
            })

    return {
        "total": len(result),
        "companies": list(result.values())
    }


@router.post("/compare")
async def compare_logo(file: UploadFile = File(...)):
    """
    Recibe un logo y lo compara con los logos registrados.
    """

    if file.content_type not in [
        "image/png",
        "image/jpeg",
        "image/webp"
    ]:
        raise HTTPException(
            status_code=400,
            detail="El archivo debe ser una imagen PNG, JPG o WEBP."
        )

    try:
        image_bytes = await file.read()

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="El archivo está vacío."
            )

        import io
        from PIL import Image

        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        # Generar embedding de la imagen recibida.
        embedding = generate_embedding(image)

        # Comparar contra los logos registrados.
        with get_connection() as connection:
            matches = compare_logo_embedding(
                connection,
                embedding.cpu().numpy()
            )

        return {
            "success": True,
            "total_matches": len(matches),
            "matches": matches
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Error al comparar el logo: {str(error)}"
        )
