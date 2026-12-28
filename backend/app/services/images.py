from __future__ import annotations

import io
from pathlib import Path
import time
from typing import Any
import uuid

from PIL import Image, ImageOps, UnidentifiedImageError

UPLOADS_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"

MAX_IMAGE_BYTES = 12 * 1024 * 1024  # 12 MB
DEFAULT_MAX_DIMENSION = 1200
WEBP_QUALITY = 80
WEBP_METHOD = 6

AUTO_MIN_RATIO = 0.68
AUTO_MAX_RATIO = 1.45

FIXED_ASPECT_RATIOS: dict[str, tuple[int, int]] = {
    "4:5": (4, 5),
    "1:1": (1, 1),
    "4:3": (4, 3),
}

VALID_ASPECT_MODES = {"auto", *FIXED_ASPECT_RATIOS.keys()}


class ImageProcessingError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def ensure_uploads_dir(uploads_dir: Path | None = None) -> Path:
    target = uploads_dir or UPLOADS_DIR
    target.mkdir(parents=True, exist_ok=True)
    return target


def _normalize_mode(img: Image.Image) -> Image.Image:
    if img.mode == "P":
        has_palette_alpha = "transparency" in img.info
        img = img.convert("RGBA" if has_palette_alpha else "RGB")
    elif img.mode in ("RGBA", "LA", "PA"):
        img = img.convert("RGBA")
    elif img.mode != "RGB":
        img = img.convert("RGB")

    if img.mode == "RGBA":
        alpha = img.getchannel("A")
        min_alpha, _ = alpha.getextrema()
        if min_alpha == 255:
            img = img.convert("RGB")

    return img


def _apply_aspect_and_resize(
    img: Image.Image,
    aspect_mode: str,
    max_dimension: int = DEFAULT_MAX_DIMENSION,
) -> Image.Image:
    width, height = img.size
    if width <= 0 or height <= 0:
        raise ImageProcessingError(400, "Dimensiones de imagen inválidas")

    resample = Image.Resampling.LANCZOS

    if aspect_mode in FIXED_ASPECT_RATIOS:
        num, den = FIXED_ASPECT_RATIOS[aspect_mode]
        target_ratio = num / den
        current_ratio = width / height

        if current_ratio > target_ratio:
            crop_h = height
            crop_w = max(1, round(height * target_ratio))
        else:
            crop_w = width
            crop_h = max(1, round(width / target_ratio))

        if max(crop_w, crop_h) > max_dimension:
            if num >= den:
                out_w = max_dimension
                out_h = max(1, round(max_dimension * den / num))
            else:
                out_h = max_dimension
                out_w = max(1, round(max_dimension * num / den))
        else:
            out_w, out_h = crop_w, crop_h

        return ImageOps.fit(img, (out_w, out_h), method=resample, centering=(0.5, 0.5))

    # aspect_mode == "auto": preserve natural orientation but clamp extreme aspect ratios
    current_ratio = width / height
    if current_ratio < AUTO_MIN_RATIO:
        target_h = max(1, round(width / AUTO_MIN_RATIO))
        img = ImageOps.fit(img, (width, target_h), method=resample, centering=(0.5, 0.5))
    elif current_ratio > AUTO_MAX_RATIO:
        target_w = max(1, round(height * AUTO_MAX_RATIO))
        img = ImageOps.fit(img, (target_w, height), method=resample, centering=(0.5, 0.5))

    width, height = img.size
    if max(width, height) > max_dimension:
        scale = max_dimension / max(width, height)
        new_w = max(1, round(width * scale))
        new_h = max(1, round(height * scale))
        img = img.resize((new_w, new_h), resample)

    return img


def process_and_save_image(
    data: bytes,
    *,
    aspect_mode: str = "auto",
    max_dimension: int = DEFAULT_MAX_DIMENSION,
    quality: int = WEBP_QUALITY,
    uploads_dir: Path | None = None,
) -> dict[str, Any]:
    if not data:
        raise ImageProcessingError(400, "El archivo de imagen está vacío")

    original_size = len(data)
    if original_size > MAX_IMAGE_BYTES:
        raise ImageProcessingError(
            413, "La imagen excede el tamaño máximo permitido de 12 MB"
        )

    mode_clean = (aspect_mode or "auto").strip().lower()
    if mode_clean not in VALID_ASPECT_MODES:
        raise ImageProcessingError(
            400,
            f"Modo de relación de aspecto inválido '{aspect_mode}'. Use uno de: auto, 4:5, 1:1, 4:3",
        )

    try:
        with Image.open(io.BytesIO(data)) as raw_img:
            raw_img.load()
            img = ImageOps.exif_transpose(raw_img)
            img = _normalize_mode(img)
            img = _apply_aspect_and_resize(
                img, aspect_mode=mode_clean, max_dimension=max_dimension
            )

            out_buf = io.BytesIO()
            img.save(out_buf, format="WEBP", quality=quality, method=WEBP_METHOD)
            webp_bytes = out_buf.getvalue()
            final_w, final_h = img.size
    except ImageProcessingError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageProcessingError(
            415, "El archivo no es una imagen válida o el formato no es compatible"
        ) from exc

    target_dir = ensure_uploads_dir(uploads_dir)
    filename = f"prod_{int(time.time())}_{uuid.uuid4().hex[:8]}.webp"
    out_path = target_dir / filename
    out_path.write_bytes(webp_bytes)

    size_bytes = len(webp_bytes)
    size_kb = round(size_bytes / 1024, 1)
    original_size_kb = round(original_size / 1024, 1)
    savings_pct = (
        round((1 - (size_bytes / original_size)) * 100, 1) if original_size > 0 else 0.0
    )

    return {
        "filename": filename,
        "path": f"/uploads/{filename}",
        "width": final_w,
        "height": final_h,
        "aspect_ratio": round(final_w / final_h, 3),
        "aspect_mode": mode_clean,
        "size_bytes": size_bytes,
        "size_kb": size_kb,
        "original_size_kb": original_size_kb,
        "savings_pct": savings_pct,
        "format": "webp",
    }
