import asyncio
import logging
import os
import signal
from contextlib import asynccontextmanager
from fastapi import FastAPI

from src.config import SHUTDOWN_TIMEOUT
from src.websocket_endpoint import websocket_router
from src.websocket_manager import ConnectionManager
from src.tasks import send_test_broadcast_messages

shutdown_event = asyncio.Event()


logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


async def graceful_shutdown_supervisor():
    await shutdown_event.wait()  # wait for a shutdown event signal
    logging.info("Graceful shutdown supervisor started")
    connection_manager = ConnectionManager()
    timeout = SHUTDOWN_TIMEOUT
    while timeout > 0:
        active = connection_manager.active_count
        logging.info(f"Active connections: {active}, time left: {timeout}s")

        if active == 0:
            logging.info("All WS clients disconnected → safe to shutdown")
            break

        await asyncio.sleep(1)
        timeout -= 1

    if connection_manager.active_count > 0:
        logging.info("Timeout reached → force closing clients")
        await connection_manager.force_close_all()

    logging.info("Exiting worker process")
    os._exit(0)


def handle_signal(*_):
    logging.info("SIGTERM/SIGINT received")
    shutdown_event.set()

# handle SIGTERM and SIGINT signals
signal.signal(signal.SIGTERM, handle_signal)
signal.signal(signal.SIGINT, handle_signal)


@asynccontextmanager
async def lifespan(_):
    # Background tasks
    broadcaster_task = asyncio.create_task(send_test_broadcast_messages())
    asyncio.create_task(graceful_shutdown_supervisor())

    logging.info("Server started.")

    # Run app until shutdown signal is received
    yield
    # Cancellation
    broadcaster_task.cancel()

    logging.info("Graceful shutdown finished.")


app = FastAPI(title="WebSocket Server", lifespan=lifespan)
app.include_router(websocket_router)
