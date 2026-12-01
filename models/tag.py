from models.database import Database

TAGS_WITH_PHOTOS = "FROM tags JOIN photo_tags ON photo_tags.tag_id = tags.id"


class Tag:
    @staticmethod
    def parse(text):
        return sorted({name.strip().lower() for name in text.split(",") if name.strip()})

    @staticmethod
    def with_counts():
        return Database.all(f"SELECT tags.name, COUNT(*) AS count {TAGS_WITH_PHOTOS} GROUP BY tags.id ORDER BY tags.name")

    @staticmethod
    def names_for(photo_id):
        rows = Database.all(f"SELECT tags.name {TAGS_WITH_PHOTOS} WHERE photo_tags.photo_id = ? ORDER BY tags.name", (photo_id,))
        return [row["name"] for row in rows]

    @staticmethod
    def add(photo_ids, names):
        Database.execute_many("INSERT OR IGNORE INTO tags (name) VALUES (?)", [(name,) for name in names])
        rows = [(photo_id, name) for photo_id in photo_ids for name in names]
        Database.execute_many("INSERT OR IGNORE INTO photo_tags (photo_id, tag_id) SELECT ?, id FROM tags WHERE name = ?", rows)

    @classmethod
    def set_for_photo(cls, photo_id, names):
        Database.execute("DELETE FROM photo_tags WHERE photo_id = ?", (photo_id,))
        cls.add([photo_id], names)
        cls.remove_orphans()

    @staticmethod
    def remove_orphans():
        Database.execute("DELETE FROM tags WHERE id NOT IN (SELECT tag_id FROM photo_tags)")
