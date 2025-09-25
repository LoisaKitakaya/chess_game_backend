import os
import jwt
import logging
import functools
from redis import RedisError
from dotenv import load_dotenv
from app.extensions import redis_client

load_dotenv()


def store_user_session(user_id, sid):
    try:
        redis_client.set(f"user:{user_id}:online", sid, ex=3600)

        return True

    except RedisError as e:
        logging.error(f"Failed to store session for user {user_id}: {e}")

        raise


def get_user_session(user_id):
    try:
        return redis_client.get(f"user:{user_id}:online")

    except RedisError as e:
        logging.error(f"Failed to check session for user {user_id}: {e}")

        return False


def delete_user_session(user_id):
    try:
        redis_client.delete(f"user:{user_id}:online")

        return True

    except RedisError as e:
        logging.error(f"Failed to delete session for user {user_id}: {e}")

        raise


def is_authenticated(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        data = args[0] if args else kwargs.get("data", {})

        token = data.get("token") if isinstance(data, dict) else None

        if not token:
            raise Exception("Access denied! No token provided!")

        try:
            payload = jwt.decode(
                token,
                os.getenv("ARIADNE_SECRET_KEY"),
                algorithms=["HS256"],
            )

            user_id = payload["user_id"]

            if not get_user_session(user_id):
                raise Exception("Access denied! User not online!")

            kwargs["user_id"] = user_id

            return func(*args, **kwargs)

        except jwt.InvalidTokenError:
            raise Exception("Access denied! Invalid token!")

    return wrapper
