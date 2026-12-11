
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

from PIL import Image, ImageOps, UnidentifiedImageError
import pymupdf
from psd_tools import PSDImage



EXPORT_FORMATS = {
    "png": "PNG",
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "webp": "WEBP",
    "pdf": "PDF"
}

WEBP_QUALITY = 95
JPEG_QUALITY = 95


def _load_raster(file_bytes):
    """Abre una imagen convencional conservando su resolución."""

    with Image.open(BytesIO(file_bytes)) as image:
        image.load()
        return ImageOps.exif_transpose(image).copy()


def _load_psd(file_bytes):
    """Obtiene la composición completa de un PSD."""

    psd = PSDImage.open(BytesIO(file_bytes))
    image = psd.composite()

    if image is None:
        raise ValueError("No se pudo obtener la composición del PSD.")

    return image


def _load_pdf(file_bytes):
    """Renderiza la primera página de un PDF a buena resolución."""

    try:
        document = pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        )

        if document.page_count == 0:
            raise ValueError("El PDF no contiene páginas.")

        page = document.load_page(0)

        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(2, 2),
            alpha=True
        )

        image = Image.frombytes(
            "RGBA",
            (pixmap.width, pixmap.height),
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


def _load_vector(file_bytes, extension):
    """Renderiza SVG o AI utilizando Inkscape."""

    try:
        with TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / f"original{extension}"
            output_path = Path(temp_dir) / "export.png"

            input_path.write_bytes(file_bytes)

            subprocess.run(
                [
                    "inkscape",
                    str(input_path),
                    "--export-dpi=300",
                    f"--export-filename={output_path}"
                ],
                capture_output=True,
                text=True,
                timeout=120,
                check=True
            )

            if not output_path.exists():
                raise ValueError(
                    "Inkscape no generó el archivo convertido."
                )

            with Image.open(output_path) as image:
                image.load()
                return image.copy()

    except FileNotFoundError as error:
        raise ValueError(
            "No se encontró Inkscape. Comprueba su instalación y PATH."
        ) from error

    except subprocess.TimeoutExpired as error:
        raise ValueError(
            "La conversión con Inkscape superó el tiempo permitido."
        ) from error

    except subprocess.CalledProcessError as error:
        details = (error.stderr or error.stdout or "").strip()

        raise ValueError(
            f"Inkscape no pudo procesar el archivo: {details[:500]}"
        ) from error


def _load_original(file_bytes, filename):
    """Obtiene la composición visual del archivo original."""

    extension = Path(filename).suffix.lower()

    if not file_bytes:
        raise ValueError("El archivo está vacío.")

    if extension in {".jpg", ".jpeg", ".png", ".webp"}:
        return _load_raster(file_bytes)

    if extension == ".psd":
        return _load_psd(file_bytes)

    if extension == ".pdf":
        return _load_pdf(file_bytes)

    if extension == ".svg":
        return _load_vector(file_bytes, extension)

    if extension == ".ai":
        if file_bytes.lstrip().startswith(b"%PDF"):
            return _load_pdf(file_bytes)

        return _load_vector(file_bytes, extension)

    raise ValueError(
        f"No se admite la conversión desde {extension or 'este formato'}."
    )


def _prepare_image(image, target_format):
    """Prepara la imagen según las características del formato destino."""

    if target_format == "JPEG":
        # JPEG no admite transparencia.
        background = Image.new("RGB", image.size, "white")

        if image.mode in ("RGBA", "LA") or "transparency" in image.info:
            rgba = image.convert("RGBA")
            background.paste(rgba, mask=rgba.getchannel("A"))
            return background

        return image.convert("RGB")

    if target_format in {"PNG", "WEBP"}:
        if image.mode not in ("RGB", "RGBA"):
            return image.convert("RGBA")

    return image


def export_image(file_bytes, filename, output_format):
    """
    Convierte un archivo original a PNG, JPG, WEBP o PDF.

    Devuelve los bytes del archivo convertido.
    """

    output_format = output_format.lower().strip()

    if output_format not in EXPORT_FORMATS:
        raise ValueError(
            "Formato de exportación no permitido."
        )

    extension = Path(filename).suffix.lower()
    target_format = EXPORT_FORMATS[output_format]

    # Si el original ya es PDF, no es necesario rasterizarlo
    # para volver a guardarlo como PDF.
    if extension == ".pdf" and target_format == "PDF":
        return file_bytes

    try:
        image = _load_original(file_bytes, filename)
        image = _prepare_image(image, target_format)

        output = BytesIO()

        if target_format == "JPEG":
            image.save(
                output,
                format="JPEG",
                quality=JPEG_QUALITY,
                optimize=True
            )

        elif target_format == "WEBP":
            image.save(
                output,
                format="WEBP",
                quality=WEBP_QUALITY,
                method=6
            )

        elif target_format == "PNG":
            image.save(
                output,
                format="PNG",
                optimize=True
            )

        elif target_format == "PDF":
            image.convert("RGB").save(
                output,
                format="PDF",
                resolution=300
            )

        return output.getvalue()

    except (UnidentifiedImageError, OSError) as error:
        raise ValueError(
            f"No se pudo convertir el archivo: {error}"
        ) from error
