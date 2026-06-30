"""WebSocket router for real-time updates."""

import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from loguru import logger

from app.cache.redis_client import redis_client

router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections and Redis pub/sub subscriptions."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)


manager = ConnectionManager()


@router.websocket("/{crawl_id}")
async def websocket_endpoint(websocket: WebSocket, crawl_id: str):
    """WebSocket endpoint to stream live crawl progress updates."""
    await manager.connect(websocket)
    logger.info(f"WebSocket client connected for crawl {crawl_id}")

    # Start Redis connection
    await redis_client.connect()
    pubsub = redis_client.client.pubsub()
    channel_name = f"webvault:ws:channel:{crawl_id}"
    await pubsub.subscribe(channel_name)

    async def redis_listener():
        try:
            while True:
                message = await pubsub.get_message(ignore_parse_data=True, timeout=1.0)
                if (
                    message
                    and isinstance(message, dict)
                    and message.get("type") == "message"
                ):
                    data = message.get("data")
                    if data:
                        await websocket.send_text(data)
                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in Redis listener: {e}")

    listener_task = asyncio.create_task(redis_listener())

    try:
        # Keep connection open and check for client disconnects
        while True:
            _ = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info(f"WebSocket client disconnected for crawl {crawl_id}")
    finally:
        listener_task.cancel()
        await pubsub.unsubscribe(channel_name)
        await pubsub.close()
