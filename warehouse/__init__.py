from flask import Flask, jsonify, request

from .config import Config
from .extensions import db, migrate


def create_app(config_class=Config, *, database_uri=None):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.config.from_prefixed_env()
    if database_uri is not None:
        app.config["SQLALCHEMY_DATABASE_URI"] = database_uri

    app.json.ensure_ascii = False
    db.init_app(app)
    migrate.init_app(app, db)

    from . import models
    from .views import bp

    app.register_blueprint(bp)

    @app.errorhandler(404)
    def handle_not_found(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Товар не знайдено"}), 404
        return "Сторінку не знайдено", 404

    return app
