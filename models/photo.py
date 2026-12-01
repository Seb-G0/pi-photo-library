from config import Config
from models.database import Database, Model
from models.tag import Tag
from utils.storage import Storage


class Photo(Model):
    table = "photos"
    select = "SELECT photos.*, users.username, users.display_name, users.has_avatar FROM photos JOIN users ON users.id = photos.uploader_id"
    sorts = {
        "new": "photos.id DESC",
        "old": "photos.id",
        "user": "users.display_name COLLATE NOCASE, photos.id DESC",
    }

    @classmethod
    def page(cls, tag=None, username=None, sort="new", page=1):
        conditions, params = [], []
        if tag:
            conditions.append("photos.id IN (SELECT photo_id FROM photo_tags JOIN tags ON tags.id = photo_tags.tag_id WHERE tags.name = ?)")
            params.append(tag)
        if username:
            conditions.append("users.username = ?")
            params.append(username)
        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        order = cls.sorts.get(sort, cls.sorts["new"])
        offset = max(page - 1, 0) * Config.PHOTOS_PER_PAGE
        photos = cls.fetch(f"{where} ORDER BY {order} LIMIT ? OFFSET ?", (*params, Config.PHOTOS_PER_PAGE + 1, offset))
        return photos[:Config.PHOTOS_PER_PAGE], len(photos) > Config.PHOTOS_PER_PAGE

    @staticmethod
    def ids_owned_by(user, photo_ids):
        rows = Database.all(f"SELECT id FROM photos WHERE uploader_id = ? AND id IN ({Database.placeholders(photo_ids)})", (user.id, *photo_ids))
        return [row["id"] for row in rows]

    @property
    def tags(self):
        return Tag.names_for(self.id)

    @property
    def original_path(self):
        return Storage.original(self.stored_name, self.original_ext)

    @property
    def display_path(self):
        return Storage.display(self.stored_name)

    @property
    def thumb_path(self):
        return Storage.thumb(self.stored_name)

    def editable_by(self, user):
        return user.id == self.uploader_id

    def deletable_by(self, user):
        return self.editable_by(user) or bool(user.is_admin)

    def edit(self, description, tags):
        self.update(description=description.strip())
        Tag.set_for_photo(self.id, Tag.parse(tags))

    def delete(self):
        for path in (self.original_path, self.display_path, self.thumb_path):
            path.unlink(missing_ok=True)
        super().delete()
        Tag.remove_orphans()
