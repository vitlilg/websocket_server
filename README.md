# FastAPI WebSocket Server with Graceful Shutdown (Poetry + Docker)

This project provides a WebSocket server built with **FastAPI**, featuring:

- Real-time messaging  
- Connection tracking  
- Broadcasting  
- Graceful shutdown logic  
- Compatibility with multiple Uvicorn workers  
- Docker support with Nginx reverse proxy  
- Poetry dependency management  

---

# 📦 Project Structure

- main.py
- src/
  - websocket_manager.py
  - websocket_manager.py
  - websocket_endpoint.py
  - tasks.py
- tests/
  - test_ws.http
  - ws_test.html
- Dockerfile
- docker-compose.yml
- nginx.conf
- README.md
- .env
- pyproject.toml

---

# 🚀 Running the Project

You can run the server **either locally** or **inside Docker**.

## 🐳 Running with Docker

### 1. Build and start

```bash
docker compose up --build
```
Or in detached mode:

```bash
docker compose up -d --build
```
### 2. Service availability
#### Through Nginx (recommended):
HTTP:
```
http://localhost/
```

WebSocket:
```
ws://localhost/ws
```

#### Direct backend access (bypassing Nginx):
HTTP:
```
http://localhost:8000/
```
WebSocket:
```
ws://localhost:8000/ws
```

## 💻 Running Locally (Without Docker)
1. Install dependencies using Poetry
```
poetry install
```
2. Start the server
```
poetry run uvicorn main:app --host 127.0.0.1 --port 8000
```
3. Running with multiple workers
```
poetry run uvicorn main:app --host 127.0.0.1 --port 8000 --workers 4
```
Each worker will handle its own WebSocket connections and shutdown logic.

# 🧪 How to Test WebSocket Endpoint
You can test WebSocket connections using several methods.
0. Run the WebSocket server via Docker or command line.


1. Postman Client
Write in the URL line:
```
1. ws://127.0.0.1:8000/ws
```
 and press Connect

2. HTML Test Client

Run a local web server:
```
python3 -m http.server 8001
```
Open:
```
http://localhost:8001/tests/ws_test.html
```
3. Use nginx in Docker container:
Just open:
```
http://localhost/tests/ws_test.html
```

# 🔧 Graceful Shutdown Logic Explained
The server implements a robust graceful shutdown supervisor that ensures safe termination of active WebSocket connections.

### 🔄 Shutdown Workflow
1. Shutdown signal received
- Operating system sends SIGINT or SIGTERM
- Server enters shutdown mode
2. Background tasks stop
- Periodic broadcast or maintenance tasks are cancelled
3. Supervisor begins monitoring
- Checks number of active WebSocket connections every second
- Logs progress:
```
Active connections: 1, time left: 1730s
```
4. Two stopping conditions:
- (A) All active WS clients disconnect → immediate shutdown
- (B) 30-minute timeout expires → server force-closes all WebSocket connections

Example log:
```
All WS clients disconnected → safe to shutdown
Forced close after timeout → closing remaining connections
```
5. Worker process exits
- Shutdown is completed only after connections are fully closed

# 🧩 How Multi-Worker Mode Works
When running:
```
uvicorn main:app --workers 4
```
Uvicorn starts 4 separate processes.

Each worker:
- Has its own ConnectionManager
- Tracks its own WebSocket clients
- Runs its own graceful shutdown supervisor
- Waits for its own clients to disconnect
- Observes the same 30-minute timeout rule
