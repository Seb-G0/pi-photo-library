from config import Config


class Storage:
    root = Config.LIBRARY
    folders = ("originals", "display", "thumbs", "avatars", "tmp")

    @classmethod
    def prepare(cls):
        if not Config.MOUNT.is_mount():
            raise SystemExit(f"Nothing is mounted at {Config.MOUNT}")
        for folder in cls.folders:
            (cls.root / folder).mkdir(parents=True, exist_ok=True)

    @classmethod
    def database(cls):
        return cls.root / "db.sqlite"

    @classmethod
    def original(cls, stored_name, extension):
        return cls._sharded("originals", stored_name + extension)

    @classmethod
    def display(cls, stored_name):
        return cls._sharded("display", stored_name + ".jpg")

    @classmethod
    def thumb(cls, stored_name):
        return cls._sharded("thumbs", stored_name + ".jpg")

    @classmethod
    def avatar(cls, user_id):
        return cls.root / "avatars" / f"{user_id}.jpg"

    @classmethod
    def temp(cls, upload_id):
        return cls.root / "tmp" / f"{upload_id}.part"

    @classmethod
    def _sharded(cls, folder, name):
        shard = cls.root / folder / name[:2]
        shard.mkdir(exist_ok=True)
        return shard / name
