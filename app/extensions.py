import os
from dotenv import load_dotenv
from flask_redis import FlaskRedis
from flask_socketio import SocketIO

load_dotenv()

socketio = SocketIO(
    logger=bool(os.getenv("DEBUG", default=0)),
    engineio_logger=bool(os.getenv("DEBUG", default=0)),
)
redis_client = FlaskRedis()
