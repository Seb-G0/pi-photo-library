from flask import Blueprint, request
from flask_login import current_user

from models.upload import Upload
from utils.access import allowed

bp = Blueprint("uploads", __name__)


@bp.post("/upload/start")
def start():
    upload = Upload.start(current_user.id, request.json["filename"], int(request.json["size"]))
    return {"id": upload.id}


@bp.post("/upload/<upload_id>/chunk")
def chunk(upload_id):
    upload = allowed(Upload, upload_id, Upload.owned_by)
    upload.append(int(request.args["offset"]), request.stream)
    return {}


@bp.post("/upload/<upload_id>/finish")
def finish(upload_id):
    allowed(Upload, upload_id, Upload.owned_by).finish()
    return {}
