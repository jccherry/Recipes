from flask import Flask
from flask_cors import CORS
from .config import Config
from .database import init_app as init_db
from .routes import recipes, categories, search, pdf


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)

    CORS(app, origins=app.config["CORS_ORIGINS"].split(","))

    init_db(app)

    app.register_blueprint(recipes.bp)
    app.register_blueprint(categories.bp)
    app.register_blueprint(search.bp)
    app.register_blueprint(pdf.bp)

    return app
