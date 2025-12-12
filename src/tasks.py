import asyncio

from src.websocket_manager import ConnectionManager


async def send_test_broadcast_messages():
    """Sends broadcast message every 10 seconds."""
    connection_manager = ConnectionManager()
    while True:
        await asyncio.sleep(10)
        await connection_manager.broadcast("Ping message")
