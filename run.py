import os
from app import create_app
from dotenv import load_dotenv
from app.extensions import socketio

load_dotenv()

if __name__ == "__main__":
    app = create_app()

    socketio.run(
        app,
        debug=bool(os.getenv("DEBUG", default=0)),
        port=8000,
    )
