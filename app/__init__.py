from flask import Flask
from dotenv import load_dotenv
import os

from app.database.connection import init_mysql
from app.database.init_db import init_database
from app.routes.health import health_bp
from app.routes.player import player_bp
from app.routes.abyss import abyss_bp


def create_app():
    load_dotenv()

    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    init_mysql(app)

    app.register_blueprint(health_bp)
    app.register_blueprint(player_bp)
    app.register_blueprint(abyss_bp)

    with app.app_context():
        init_database()

    return app 