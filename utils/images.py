import json
import subprocess
from io import BytesIO

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

from config import Config
from utils.storage import Storage

register_heif_opener()

ORIENTATION = 0x0112
DATE_TIME = 0x0132
DATE_TIME_ORIGINAL = 0x9003
EXIF_IFD = 0x8769
JPEG_QUALITY = 85


class ImageProcessor:
    @classmethod
    def create_previews(cls, source, stored_name, is_raw):
        try:
            image, taken_at = cls._open_raw(source) if is_raw else cls._open(source)
        except OSError:
            return {"has_preview": 0, "taken_at": None}
        with image:
            image.draft("RGB", (Config.DISPLAY_PX, Config.DISPLAY_PX))
            preview = cls._upright(image)
        for size, path in ((Config.DISPLAY_PX, Storage.display(stored_name)), (Config.THUMB_PX, Storage.thumb(stored_name))):
            preview.thumbnail((size, size))
            preview.save(path, quality=JPEG_QUALITY)
        return {"has_preview": 1, "taken_at": taken_at}

    @classmethod
    def create_avatar(cls, source, path):
        with Image.open(source) as image:
            ImageOps.fit(cls._upright(image), (Config.AVATAR_PX, Config.AVATAR_PX)).save(path, quality=JPEG_QUALITY)

    @classmethod
    def _open(cls, source):
        image = Image.open(source)
        exif = image.getexif()
        return image, cls._iso(exif.get_ifd(EXIF_IFD).get(DATE_TIME_ORIGINAL) or exif.get(DATE_TIME))

    @classmethod
    def _open_raw(cls, source):
        metadata = json.loads(cls._exiftool("-j", "-n", "-Orientation", "-DateTimeOriginal", source))[0]
        jpeg = cls._exiftool("-b", "-JpgFromRaw", source) or cls._exiftool("-b", "-PreviewImage", source)
        image = Image.open(BytesIO(jpeg))
        image.getexif()[ORIENTATION] = metadata.get("Orientation", 1)
        return image, cls._iso(metadata.get("DateTimeOriginal"))

    @staticmethod
    def _exiftool(*args):
        return subprocess.run(["exiftool", *map(str, args)], capture_output=True).stdout

    @staticmethod
    def _upright(image):
        return ImageOps.exif_transpose(image).convert("RGB")

    @staticmethod
    def _iso(exif_date):
        return str(exif_date).strip("\x00 ").replace(":", "-", 2) if exif_date else None
