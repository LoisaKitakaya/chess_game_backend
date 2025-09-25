import os
import jwt
import logging
from flask import request
from dotenv import load_dotenv
from app.extensions import socketio
from app.extensions import redis_client
from app.tasks import get_users_active_games, forfeit_game
from app.security import store_user_session, delete_user_session

load_dotenv()


@socketio.on("connect")
def handle_connect(data):
    print(f"Connected with sid {request.sid}")


@socketio.on("disconnect")
def handle_disconnect():
    print(f"sid {request.sid}) disconnected")


# @socketio.on("connect")
# def handle_connect(auth):
#     if not auth or "token" not in auth:
#         return False
#     try:
#         payload = jwt.decode(
#             auth["token"],
#             os.getenv("ARIADNE_SECRET_KEY"),
#             algorithms=["HS256"],
#         )

#         user_id = payload["user_id"]

#         store_user_session(user_id, request.sid)

#         redis_client.set(f"sid:{request.sid}", user_id, ex=3600)

#         print(f"User {user_id} connected with sid {request.sid}")

#     except jwt.InvalidTokenError:
#         return False


# @socketio.on("disconnect")
# def handle_disconnect():
#     user_id = (
#         redis_client.get(f"sid:{request.sid}").decode("utf-8")
#         if redis_client.get(f"sid:{request.sid}")
#         else None
#     )

#     if user_id:
#         games = get_users_active_games(user_id)

#         for game in games:
#             socketio.emit(
#                 "player_disconnected", {"user_id": user_id}, room=f"game:{game.id}"
#             )

#             forfeit_game.delay(game.id, user_id)

#         delete_user_session(user_id)

#         redis_client.delete(f"sid:{request.sid}")

#         print(f"User {user_id} (sid {request.sid}) disconnected")
#     else:
#         print(f"Client {request.sid} disconnected (no user_id)")


@socketio.on("ping")
def handle_ping(data):
    print(data["id"])
    socketio.emit("pong", {"id": data["id"]})
