import os
import io
import uuid
import logging
from typing import Dict, Any, Optional
from PIL import Image

logger = logging.getLogger(__name__)

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
UPLOAD_DIR = "data/uploads"


def get_upload_dir() -> str:
    return os.getenv("RAILHELP_UPLOAD_DIR", UPLOAD_DIR)


def validate_image_bytes(
    file_bytes: bytes,
    original_filename: Optional[str] = None,
    require_extension: bool = True,
) -> Dict[str, Any]:
    """Validate image payload size, optional filename extension, and PIL image integrity."""
    file_size = len(file_bytes)
    if file_size == 0:
        return {"valid": False, "error": "Empty image upload."}
    if file_size > MAX_FILE_SIZE_BYTES:
        return {
            "valid": False,
            "error": f"File size ({round(file_size / (1024*1024), 2)} MB) exceeds maximum 5.0 MB limit.",
        }

    ext = os.path.splitext((original_filename or "").lower())[1]
    if require_extension and ext not in ALLOWED_EXTENSIONS:
        return {
            "valid": False,
            "error": f"Invalid extension '{ext}'. Only .jpg, .jpeg, and .png images are permitted.",
        }

    try:
        image = Image.open(io.BytesIO(file_bytes))
        fmt = (image.format or "").upper()
        image.verify()
        if fmt not in {"JPEG", "JPG", "PNG"}:
            return {"valid": False, "error": f"Unsupported image format '{fmt}'. Only JPEG and PNG are allowed."}

        reopened = Image.open(io.BytesIO(file_bytes))
        return {
            "valid": True,
            "file_size_bytes": file_size,
            "ext": ext or (".jpg" if fmt in {"JPEG", "JPG"} else ".png"),
            "mime_type": f"image/{'jpeg' if fmt in {'JPEG', 'JPG'} else 'png'}",
            "width": reopened.width,
            "height": reopened.height,
        }
    except Exception as e:
        logger.error(f"Image validation failed: {e}")
        return {"valid": False, "error": "Corrupted or unreadable image file."}


def validate_and_save_image(file_bytes: bytes, original_filename: str) -> Dict[str, Any]:
    """
    Safely validate image bytes, strip EXIF metadata, and save locally.
    Returns file metadata dictionary.
    """
    checked = validate_image_bytes(file_bytes, original_filename, require_extension=True)
    if not checked.get("valid"):
        return checked

    try:
        image = Image.open(io.BytesIO(file_bytes))
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")

        # Strip EXIF metadata by creating a fresh image buffer
        data_clean = list(image.getdata())
        clean_img = Image.new(image.mode, image.size)
        clean_img.putdata(data_clean)

        upload_dir = get_upload_dir()
        os.makedirs(upload_dir, exist_ok=True)
        unique_name = f"img_{uuid.uuid4().hex[:12]}{checked['ext']}"
        save_path = os.path.join(upload_dir, unique_name)
        clean_img.save(save_path)

        return {
            "valid": True,
            "file_path": save_path,
            "file_name": unique_name,
            "file_size_bytes": checked["file_size_bytes"],
            "mime_type": checked["mime_type"],
            "width": image.width,
            "height": image.height,
        }
    except Exception as e:
        logger.error(f"Image save failed: {e}")
        return {"valid": False, "error": "Failed to process and store image."}
