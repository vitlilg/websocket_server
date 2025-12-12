from fastapi import WebSocket, WebSocketDisconnect, APIRouter
from src.websocket_manager import ConnectionManager

websocket_router = APIRouter()

@websocket_router.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    connection_manager = ConnectionManager()
    await connection_manager.connect(ws)

    try:
        while True:
            msg = await ws.receive_text()
            await connection_manager.send_personal(ws, msg)

    except WebSocketDisconnect:
        await connection_manager.disconnect(ws)
