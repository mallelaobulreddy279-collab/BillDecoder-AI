import io
import os
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
import pytesseract

# Explicit path works even when Windows PATH has not refreshed in this terminal.
configured = os.getenv("TESSERACT_CMD")
windows_default = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if configured:
    pytesseract.pytesseract.tesseract_cmd = configured
elif os.path.exists(windows_default):
    pytesseract.pytesseract.tesseract_cmd = windows_default


def _prepare(image):
    image = ImageOps.exif_transpose(image).convert("L")
    # Upscale small scans and improve contrast without destroying fine characters.
    if image.width < 1800:
        scale = min(2.0, 1800 / max(image.width, 1))
        image = image.resize((int(image.width * scale), int(image.height * scale)), Image.Resampling.LANCZOS)
    image = ImageEnhance.Contrast(image).enhance(1.6)
    return image.filter(ImageFilter.SHARPEN)


def extract_text(data: bytes) -> str:
    if data.startswith(b"%PDF"):
        import pypdfium2
        pages = [page.render(scale=3).to_pil() for page in pypdfium2.PdfDocument(data)]
    else:
        pages = [Image.open(io.BytesIO(data))]
    results = []
    for page in pages:
        prepared = _prepare(page)
        results.append(pytesseract.image_to_string(prepared, config="--oem 3 --psm 6"))
    return "\n".join(results)
