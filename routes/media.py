from flask import Blueprint, send_file

from models.photo import Photo
from utils.storage import Storage

bp = Blueprint("media", __name__)


@bp.get("/img/thumb/<int:photo_id>")
def thumb(photo_id):
    return send_file(Photo.get_or_404(photo_id).thumb_path)


@bp.get("/img/display/<int:photo_id>")
def display(photo_id):
    return send_file(Photo.get_or_404(photo_id).display_path)


@bp.get("/img/original/<int:photo_id>")
def original(photo_id):
    photo = Photo.get_or_404(photo_id)
    return send_file(photo.original_path, as_attachment=True, download_name=photo.original_filename)


@bp.get("/avatar/<int:user_id>")
def avatar(user_id):
    return send_file(Storage.avatar(user_id))
