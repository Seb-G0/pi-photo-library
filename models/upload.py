import secrets
import shutil
from pathlib import Path

from config import Config
from models.database import Model
from models.photo import Photo
from utils.images import ImageProcessor
from utils.storage import Storage


class Upload(Model):
    table = "uploads"

    @classmethod
    def start(cls, user_id, filename, total_bytes):
        filename = Path(filename).name
        if cls.extension_of(filename) not in Config.EXTENSIONS:
            raise ValueError("Unsupported file type")
        if not 0 < total_bytes <= Config.MAX_FILE_BYTES:
            raise ValueError("File is empty or too large")
        upload = cls.insert(id=secrets.token_hex(16), user_id=user_id, original_filename=filename, total_bytes=total_bytes)
        upload.temp_path.touch()
        return upload

    @classmethod
    def remove_stale(cls):
        for upload in cls.fetch("WHERE created_at < datetime('now', '-1 day')"):
            upload.temp_path.unlink(missing_ok=True)
            upload.delete()

    def owned_by(self, user):
        return user.id == self.user_id

    @property
    def temp_path(self):
        return Storage.temp(self.id)

    @staticmethod
    def extension_of(filename):
        return Path(filename).suffix.lower()

    @property
    def extension(self):
        return self.extension_of(self.original_filename)

    def append(self, offset, stream):
        if offset > self.received_bytes:
            raise ValueError("Chunk is out of order")
        with self.temp_path.open("r+b") as file:
            file.seek(offset)
            file.truncate()
            shutil.copyfileobj(stream, file, Config.MB)
            received = file.tell()
        if received > self.total_bytes:
            raise ValueError("Received more data than expected")
        self.update(received_bytes=received)

    def finish(self):
        if self.received_bytes != self.total_bytes:
            raise ValueError("Upload is incomplete")
        stored_name = secrets.token_hex(16)
        is_raw = self.extension in Config.RAW_EXTENSIONS
        original = Storage.original(stored_name, self.extension)
        self.temp_path.replace(original)
        photo = Photo.insert(
            uploader_id=self.user_id,
            stored_name=stored_name,
            original_filename=self.original_filename,
            original_ext=self.extension,
            size_bytes=self.total_bytes,
            **ImageProcessor.create_previews(original, stored_name, is_raw),
        )
        self.delete()
        return photo
