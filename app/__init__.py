from flask import Flask

from config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Flask extensions here

    @app.route("/test/")
    def test_page():
        return "<h1>Testing for backend_game</h1>"

    return app
