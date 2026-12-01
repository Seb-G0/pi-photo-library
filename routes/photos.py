from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import current_user

from models.photo import Photo
from models.tag import Tag
from models.user import User
from utils.access import allowed

bp = Blueprint("photos", __name__)


def photo_page(template, filters, **context):
    page = request.args.get("page", 1, type=int)
    photos, has_next = Photo.page(page=page, **filters)
    return render_template(template, photos=photos, page=page, has_next=has_next, tags=Tag.with_counts(), **context)


@bp.get("/")
def stream():
    filters = {"tag": request.args.get("tag"), "username": request.args.get("user"), "sort": request.args.get("sort")}
    return photo_page("stream.html", filters, users=User.everyone())


@bp.get("/mine")
def mine():
    return photo_page("mine.html", {"username": current_user.username})


@bp.post("/mine")
def add_to_album():
    names = Tag.parse(request.form["album"])
    Tag.add(Photo.ids_owned_by(current_user, request.form.getlist("photo_ids", type=int)), names)
    return redirect(url_for("photos.stream", tag=names[0] if names else None))


@bp.get("/photo/<int:photo_id>")
def photo(photo_id):
    return render_template("photo.html", photo=Photo.get_or_404(photo_id))


@bp.post("/photo/<int:photo_id>/edit")
def edit(photo_id):
    photo = allowed(Photo, photo_id, Photo.editable_by)
    photo.edit(request.form["description"], request.form["tags"])
    return redirect(url_for("photos.photo", photo_id=photo_id))


@bp.post("/photo/<int:photo_id>/delete")
def delete(photo_id):
    allowed(Photo, photo_id, Photo.deletable_by).delete()
    return redirect(url_for("photos.stream"))
