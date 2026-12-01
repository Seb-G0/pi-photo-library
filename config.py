import os
from pathlib import Path


class Config:
    MB = 1024 * 1024

    SECRET_KEY = os.environ["SECRET_KEY"]
    MOUNT = Path(os.environ.get("SSD_MOUNT", "/mnt/ssd"))
    LIBRARY = MOUNT / "library"
    WTF_CSRF_TIME_LIMIT = None

    CHUNK_BYTES = 10 * MB
    MAX_CONTENT_LENGTH = CHUNK_BYTES + MB
    MAX_FILE_BYTES = 300 * MB

    PHOTOS_PER_PAGE = 60
    THUMB_PX = 400
    DISPLAY_PX = 2048
    AVATAR_PX = 256

    REGULAR_EXTENSIONS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp"}
    RAW_EXTENSIONS = {".cr2", ".cr3", ".nef", ".arw", ".dng", ".raf", ".orf", ".rw2"}
    EXTENSIONS = REGULAR_EXTENSIONS | RAW_EXTENSIONS
    UPLOAD_ACCEPT = ",".join(["image/*", *sorted(EXTENSIONS)])
