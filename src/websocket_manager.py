import asyncio

from fastapi import WebSocket

import logging

logger = logging.getLogger(__name__)


class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            instance = super().__call__(*args, **kwargs)
            cls._instances[cls] = instance
        return cls._instances[cls]


class ConnectionManager(metaclass=SingletonMeta):
    def __init__(self):
        self.active_connections: list[WebSocket] = []
        self.lock = asyncio.Lock()

    @property
    def active_count(self):
        return len(self.active_connections)

    async def connect(self, ws: WebSocket):
        await ws.accept()
        async with self.lock:
            self.active_connections.append(ws)
        logger.info(f"Client connected: {ws.client.host}")

    async def disconnect(self, ws: WebSocket):
        async with self.lock:
            if ws in self.active_connections:
                self.active_connections.remove(ws)
        logger.info(f"Client disconnected: {ws.client.host}")

    async def force_close_all(self):
        count = self.active_count
        async with self.lock:
            for ws in self.active_connections:
                await ws.close()
            self.active_connections.clear()
            logger.info(f"Forced close of {count} WebSocket connections")

    async def send_personal(self, ws: WebSocket, message: str):
        await ws.send_text(f"Echo: {message}")

    async def broadcast(self, message: str):
        async with self.lock:
            for ws in self.active_connections:
                await ws.send_text(message)
