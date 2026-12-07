from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

from PIL import Image, ImageOps, UnidentifiedImageError
import pymupdf
from psd_tools import PSDImage


# Configuración de las vistas previas
MAX_PREVIEW_SIZE = (1600, 1600)
WEBP_QUALITY = 85

SUPPORTED_FORMATS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".psd",
    ".ai",
    ".pdf",
    ".svg"
}


def _convert_raster_to_webp(image):
    """
    Ajusta las dimensiones y convierte una imagen PIL a WebP.
    Mantiene la transparencia cuando existe.
    """

    image = ImageOps.exif_transpose(image)

    has_transparency = (
        "A" in image.getbands()
        or "transparency" in image.info
    )

    if has_transparency:
        image = image.convert("RGBA")
    else:
        image = image.convert("RGB")

    image.thumbnail(
        MAX_PREVIEW_SIZE,
        Image.Resampling.LANCZOS
    )

    output = BytesIO()

    image.save(
        output,
        format="WEBP",
        quality=WEBP_QUALITY,
        method=6
    )

    return output.getvalue()


def _convert_pdf_to_image(file_bytes):
    """
    Renderiza la primera página de un PDF.
    """

    try:
        document = pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        )

        if document.page_count == 0:
            raise ValueError("El PDF no contiene páginas.")

        page = document.load_page(0)

        page_width = page.rect.width
        page_height = page.rect.height

        if page_width <= 0 or page_height <= 0:
            raise ValueError("El PDF tiene dimensiones inválidas.")

        scale = min(
            MAX_PREVIEW_SIZE[0] / page_width,
            MAX_PREVIEW_SIZE[1] / page_height
        )

        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(scale, scale),
            alpha=True
        )

        image = Image.frombytes(
            "RGBA",
            [pixmap.width, pixmap.height],
            pixmap.samples
        )

        document.close()

        return image

    except Exception as error:
        if isinstance(error, ValueError):
            raise

        raise ValueError(
            f"No se pudo procesar el PDF: {error}"
        ) from error


def _convert_psd_to_image(file_bytes):
    """
    Obtiene la composición combinada de un archivo PSD.
    """

    try:
        psd = PSDImage.open(BytesIO(file_bytes))
        image = psd.composite()

        if image is None:
            raise ValueError(
                "No se pudo obtener la composición del PSD."
            )

        return image

    except Exception as error:
        if isinstance(error, ValueError):
            raise

        raise ValueError(
            f"No se pudo procesar el PSD: {error}"
        ) from error


def _convert_with_inkscape(file_bytes, extension):
    """
    Utiliza Inkscape para convertir SVG o AI a PNG.
    """

    try:
        with TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / f"input{extension}"
            output_path = Path(temp_dir) / "preview.png"

            input_path.write_bytes(file_bytes)

            subprocess.run(
                [
                    "inkscape",
                    str(input_path),
                    f"--export-filename={output_path}",
                    f"--export-width={MAX_PREVIEW_SIZE[0]}"
                ],
                capture_output=True,
                text=True,
                timeout=60,
                check=True
            )

            if not output_path.exists():
                raise ValueError(
                    "Inkscape no generó la imagen de vista previa."
                )

            with Image.open(output_path) as image:
                return image.copy()

    except FileNotFoundError as error:
        raise ValueError(
            "No se encontró Inkscape. Comprueba que esté instalado "
            "y agregado al PATH."
        ) from error

    except subprocess.TimeoutExpired as error:
        raise ValueError(
            "La conversión con Inkscape superó el tiempo permitido."
        ) from error

    except subprocess.CalledProcessError as error:
        details = (error.stderr or error.stdout or "").strip()

        raise ValueError(
            f"Inkscape no pudo procesar el archivo. {details[:500]}"
        ) from error


def convert_to_webp(file_bytes, filename):
    """
    Identifica el formato original y genera una vista previa WebP.

    Formatos:
    JPG, JPEG, PNG, WEBP, PSD, PDF, SVG y AI.

    Devuelve los bytes de la imagen WebP.
    """

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(
            f"El formato {extension or 'desconocido'} no está permitido."
        )

    if not file_bytes:
        raise ValueError("El archivo está vacío.")

    try:

        # Imágenes convencionales
        if extension in {".jpg", ".jpeg", ".png", ".webp"}:

            with Image.open(BytesIO(file_bytes)) as image:
                image.load()
                return _convert_raster_to_webp(image)

        # Photoshop
        if extension == ".psd":
            image = _convert_psd_to_image(file_bytes)
            return _convert_raster_to_webp(image)

        # PDF
        if extension == ".pdf":
            image = _convert_pdf_to_image(file_bytes)
            return _convert_raster_to_webp(image)

        # SVG
        if extension == ".svg":
            image = _convert_with_inkscape(file_bytes, extension)
            return _convert_raster_to_webp(image)

        # Illustrator
        if extension == ".ai":

            # Algunos AI contienen un PDF compatible.
            if file_bytes.lstrip().startswith(b"%PDF"):
                image = _convert_pdf_to_image(file_bytes)
            else:
                image = _convert_with_inkscape(file_bytes, extension)

            return _convert_raster_to_webp(image)

    except (UnidentifiedImageError, OSError) as error:
        raise ValueError(
            f"No se pudo interpretar el archivo: {error}"
        ) from error

    raise ValueError("No se pudo generar la vista previa.")