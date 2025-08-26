from flask import Flask
from config import Config
from app.extensions import socketio, redis_client


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    socketio.init_app(app)
    redis_client.init_app(app)

    @app.route("/test/")
    def test_page():
        return "<h1>Testing for backend_game</h1>"

    return app
