import os
import json
import shutil
import uuid
import base64
import io
import cv2
import numpy as np
from PIL import Image, UnidentifiedImageError
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
from app.config import UPLOADS_DIR

ALLOWED_IMAGE_MIME_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
ALLOWED_PIL_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB
MIN_IMAGE_DIM = 64
MAX_IMAGE_DIM = 6000


def validate_image_upload(file_bytes: bytes, content_type: Optional[str] = None) -> Tuple[int, int]:
    """
    Validates uploaded image bytes for size, MIME type, binary format, and dimensions.
    Raises ValueError on invalid uploads before any file is written to disk.
    """
    if not file_bytes:
        raise ValueError("Empty image upload is not allowed.")
    if len(file_bytes) > MAX_IMAGE_BYTES:
        raise ValueError(f"Image exceeds maximum allowed size of {MAX_IMAGE_BYTES // (1024 * 1024)} MB.")
    if content_type:
        mime = content_type.split(";")[0].strip().lower()
        if mime not in ALLOWED_IMAGE_MIME_TYPES:
            raise ValueError(f"Unsupported image MIME type '{mime}'. Allowed: JPEG, PNG, WEBP.")

    try:
        with Image.open(io.BytesIO(file_bytes)) as img:
            fmt = (img.format or "").upper()
            if fmt not in ALLOWED_PIL_FORMATS:
                raise ValueError(f"Unsupported image format '{fmt or 'unknown'}'. Allowed: JPEG, PNG, WEBP.")
            img.verify()

        with Image.open(io.BytesIO(file_bytes)) as img:
            width, height = img.size
    except ValueError:
        raise
    except (UnidentifiedImageError, Exception) as exc:
        raise ValueError("Corrupted or unreadable image file.") from exc

    if width < MIN_IMAGE_DIM or height < MIN_IMAGE_DIM:
        raise ValueError(f"Image dimensions too small ({width}x{height}). Minimum is {MIN_IMAGE_DIM}x{MIN_IMAGE_DIM}.")
    if width > MAX_IMAGE_DIM or height > MAX_IMAGE_DIM:
        raise ValueError(f"Image dimensions too large ({width}x{height}). Maximum is {MAX_IMAGE_DIM}x{MAX_IMAGE_DIM}.")
    return width, height


def save_image_bytes(
    file_bytes: bytes,
    subfolder: str = "scans",
    prefix: str = "img",
    content_type: Optional[str] = None,
) -> str:
    """
    Validates and saves image bytes to disk, standardizing to JPEG format.
    Raises ValueError if image validation fails (never writes invalid raw bytes).
    """
    validate_image_upload(file_bytes, content_type=content_type)

    target_dir = UPLOADS_DIR / subfolder
    target_dir.mkdir(parents=True, exist_ok=True)

    unique_name = f"{prefix}_{uuid.uuid4().hex[:10]}.jpg"
    file_path = target_dir / unique_name

    with Image.open(io.BytesIO(file_bytes)) as raw_img:
        img = raw_img.convert("RGB")
        img.thumbnail((1280, 1280))
        img.save(file_path, "JPEG", quality=88, optimize=True)
    return f"/uploads/{subfolder}/{unique_name}"


def delete_uploaded_file(relative_url: Optional[str]) -> None:
    """Safely removes an uploaded file inside UPLOADS_DIR (used for failure rollback)."""
    if not relative_url:
        return
    clean_path = relative_url.lstrip("/").replace("uploads/", "", 1)
    try:
        uploads_root = UPLOADS_DIR.resolve()
        full_path = (UPLOADS_DIR / clean_path).resolve()
        if full_path.is_relative_to(uploads_root) and full_path.is_file():
            full_path.unlink()
            if full_path.parent != uploads_root and full_path.parent.name.startswith("scan_"):
                try:
                    full_path.parent.rmdir()
                except OSError:
                    pass
    except Exception:
        pass

def save_base64_image(b64_string: str, subfolder: str = "scans", prefix: str = "b64") -> str:
    """Decodes base64 Data URI, saves to disk, and returns relative URL path."""
    if not b64_string:
        return ""
    if "," in b64_string:
        b64_string = b64_string.split(",")[1]
    try:
        img_data = base64.b64decode(b64_string)
        return save_image_bytes(img_data, subfolder=subfolder, prefix=prefix)
    except Exception:
        return ""

def load_cv2_image_from_path(relative_url: Optional[str]):
    """Loads an OpenCV BGR image from a relative upload URL safely."""
    if not relative_url:
        return None
    clean_path = relative_url.lstrip("/").replace("uploads/", "", 1)
    full_path = (UPLOADS_DIR / clean_path).resolve()
    if not full_path.is_relative_to(UPLOADS_DIR.resolve()) or not full_path.exists():
        return None
    return cv2.imread(str(full_path))

def cv2_to_file(img: np.ndarray, subfolder: str = "heatmaps", prefix: str = "overlay") -> str:
    """Encodes OpenCV image and writes directly to disk, returning relative URL."""
    if img is None:
        return ""
    target_dir = UPLOADS_DIR / subfolder
    target_dir.mkdir(parents=True, exist_ok=True)
    
    unique_name = f"{prefix}_{uuid.uuid4().hex[:10]}.jpg"
    file_path = target_dir / unique_name
    cv2.imwrite(str(file_path), img, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return f"/uploads/{subfolder}/{unique_name}"


def save_scan_metadata(subfolder: str, filename: str, payload: Dict[str, Any]) -> str:
    """Writes scan-scoped JSON metadata inside UPLOADS_DIR and returns its relative URL."""
    target_dir = (UPLOADS_DIR / subfolder).resolve()
    uploads_root = UPLOADS_DIR.resolve()
    if not target_dir.is_relative_to(uploads_root):
        raise ValueError("Invalid metadata directory outside UPLOADS_DIR.")
    target_dir.mkdir(parents=True, exist_ok=True)
    file_path = target_dir / filename
    file_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return f"/uploads/{subfolder}/{filename}"


def load_scan_metadata(reference_image_url: Optional[str], filename: str = "multi_angle_analysis.json") -> Optional[Dict[str, Any]]:
    """Loads scan-scoped JSON metadata sibling to a stored scan image if present."""
    if not reference_image_url:
        return None
    clean_path = reference_image_url.lstrip("/").replace("uploads/", "", 1)
    try:
        uploads_root = UPLOADS_DIR.resolve()
        ref_path = (UPLOADS_DIR / clean_path).resolve()
        if not ref_path.is_relative_to(uploads_root):
            return None
        meta_path = ref_path.parent / filename
        if not meta_path.is_relative_to(uploads_root) or not meta_path.is_file():
            return None
        return json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception:
        return None


def safe_patient_dir_name(patient_id: Optional[str], fallback_user_id: Optional[int] = None) -> str:
    raw = patient_id or (f"user_{fallback_user_id}" if fallback_user_id is not None else "unknown")
    return "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in raw)


def delete_scan_directory(patient_id: Optional[str], fallback_user_id: Optional[int] = None, scan_id: Optional[int] = None) -> None:
    """Safely removes a scan directory (or entire patient scan folder when scan_id is None) inside UPLOADS_DIR/scans."""
    try:
        scans_root = (UPLOADS_DIR / "scans").resolve()
        safe_pid = safe_patient_dir_name(patient_id, fallback_user_id)
        patient_dir = (scans_root / safe_pid).resolve()
        if not patient_dir.is_relative_to(scans_root) or patient_dir == scans_root:
            return

        target_dir = (patient_dir / f"scan_{scan_id}").resolve() if scan_id is not None else patient_dir
        if target_dir.is_relative_to(scans_root) and target_dir != scans_root and target_dir.is_dir():
            shutil.rmtree(target_dir, ignore_errors=False)

        if scan_id is not None and patient_dir.is_dir():
            try:
                patient_dir.rmdir()  # Only removes if now empty
            except OSError:
                pass
    except Exception:
        pass
