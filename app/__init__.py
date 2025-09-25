import os
from flask import Flask
from config import Config
from flask_cors import CORS
from dotenv import load_dotenv
from app.extensions import socketio, redis_client

load_dotenv()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(
        app,
        resources={
            r"/*": {
                "origins": os.getenv("FRONTEND_URL", default=["*"]).split(" "),  # type: ignore
            }
        },
    )

    socketio.init_app(
        app,
        cors_allowed_origins=os.getenv("FRONTEND_URL", default=["*"]).split(" "),
    )
    redis_client.init_app(app)

    @app.route("/test/")
    def test_page():
        return "<h1>Testing for backend_game</h1>"

    return app
