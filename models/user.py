import secrets

from werkzeug.security import check_password_hash, generate_password_hash

from models.database import Model
from utils.images import ImageProcessor
from utils.storage import Storage

PASSWORD_ALPHABET = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
PASSWORD_LENGTH = 14


class User(Model):
    table = "users"
    is_authenticated = True
    is_anonymous = False

    def get_id(self):
        return str(self.id)

    @classmethod
    def create(cls, first_name, last_name, is_admin=False):
        base = f"{first_name}{last_name}".replace(" ", "")
        username, number = base, 2
        while cls.find(username):
            username, number = f"{base}{number}", number + 1
        user = cls.insert(username=username, display_name=f"{first_name} {last_name}", password_hash="", is_admin=int(is_admin))
        return user, user.reset_password()

    @classmethod
    def find(cls, username):
        return cls.first("WHERE username = ?", (username,))

    @classmethod
    def everyone(cls):
        return cls.fetch("ORDER BY display_name COLLATE NOCASE")

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def reset_password(self):
        password = "".join(secrets.choice(PASSWORD_ALPHABET) for _ in range(PASSWORD_LENGTH))
        self.update(password_hash=generate_password_hash(password))
        return password

    def set_active(self, active):
        self.update(is_active=int(active))

    def set_avatar(self, source):
        ImageProcessor.create_avatar(source, Storage.avatar(self.id))
        self.update(has_avatar=1)

    def remove_avatar(self):
        Storage.avatar(self.id).unlink(missing_ok=True)
        self.update(has_avatar=0)
