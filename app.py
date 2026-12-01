from flask import Flask
from flask_wtf import CSRFProtect

from config import Config
from models.database import Database
from models.upload import Upload
from routes import auth, media, photos, uploads
from utils.access import limiter, login_manager, require_login
from utils.storage import Storage
from utils.urls import url_with


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    Storage.prepare()
    CSRFProtect(app)
    limiter.init_app(app)
    login_manager.init_app(app)
    app.before_request(require_login)
    app.teardown_appcontext(Database.close)
    app.register_error_handler(ValueError, lambda error: (str(error), 400))
    app.add_template_global(url_with)
    app.context_processor(lambda: {"ui": app.jinja_env.get_template("components.html").module})
    for blueprint in (auth, media, photos, uploads):
        app.register_blueprint(blueprint.bp)
    with app.app_context():
        Database.init()
        Upload.remove_stale()
    return app


app = create_app()
