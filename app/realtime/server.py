"""Socket.IO AsyncServer with JWT handshake auth and multi-tab safe Redis presence."""

import logging
from typing import Any

import jwt
import socketio

from app.core.config import get_settings
from app.core.security import decode_access_token
from app.redis.client import PresenceStore, get_redis

logger = logging.getLogger(__name__)


def create_socketio_server(*, use_redis_manager: bool = True) -> socketio.AsyncServer:
    """Create and configure the Socket.IO AsyncServer with event handlers attached."""
    settings = get_settings()
    client_manager = (
        socketio.AsyncRedisManager(settings.redis_url) if use_redis_manager else None
    )

    sio = socketio.AsyncServer(
        async_mode="asgi",
        cors_allowed_origins=settings.cors_origins,
        client_manager=client_manager,
        logger=settings.debug,
        engineio_logger=settings.debug,
    )

    def _presence() -> PresenceStore:
        return PresenceStore(get_redis(), ttl_seconds=settings.presence_ttl_seconds)

    async def handle_connect(
        sid: str,
        _environ: dict[str, Any],
        auth: dict[str, Any] | None,
    ) -> bool:
        """Authenticate WebSocket handshake via Bearer JWT in auth payload."""
        if not isinstance(auth, dict) or not isinstance(auth.get("token"), str):
            logger.warning("Rejected unauthenticated Socket.IO connect sid=%s", sid)
            return False

        try:
            payload = decode_access_token(auth["token"])
            user_id = str(payload["sub"])
            username = str(payload.get("username", ""))
        except (jwt.InvalidTokenError, KeyError, ValueError):
            logger.warning("Rejected invalid JWT on Socket.IO connect sid=%s", sid)
            return False

        await sio.save_session(sid, {"user_id": user_id, "username": username})
        await _presence().register_connection(user_id, sid)
        logger.info("Socket.IO connected sid=%s user_id=%s", sid, user_id)
        return True

    async def handle_disconnect(sid: str) -> None:
        """Unregister this specific SID without dropping other active tabs for the user."""
        user_id, remaining = await _presence().unregister_connection(sid)
        logger.info(
            "Socket.IO disconnected sid=%s user_id=%s remaining_sids=%d",
            sid,
            user_id,
            remaining,
        )

    async def handle_ping(sid: str, data: dict[str, Any] | None = None) -> None:
        """Heartbeat handler: refreshes presence TTL and replies only to sender."""
        session = await sio.get_session(sid)
        user_id = session.get("user_id") if isinstance(session, dict) else None
        if isinstance(user_id, str):
            await _presence().refresh_connection(user_id, sid)
        client_ts = data.get("ts") if isinstance(data, dict) else None
        await sio.emit("pong", {"sid": sid, "ts": client_ts}, to=sid)

    sio.on("connect", handle_connect)
    sio.on("disconnect", handle_disconnect)
    sio.on("ping", handle_ping)

    return sio
