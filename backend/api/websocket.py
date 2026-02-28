from collections import defaultdict
from fastapi import WebSocket, WebSocketDisconnect

# In-memory connection manager: project_id -> list of connected WebSockets
connections: dict[str, list[WebSocket]] = defaultdict(list)


async def websocket_endpoint(websocket: WebSocket, project_id: str):
    """Handle WebSocket connections for real-time pipeline progress."""
    await websocket.accept()
    connections[project_id].append(websocket)
    try:
        while True:
            # Keep connection alive; ignore incoming messages
            await websocket.receive_text()
    except WebSocketDisconnect:
        connections[project_id].remove(websocket)
        if not connections[project_id]:
            del connections[project_id]


async def broadcast_progress(
    project_id: str, status: str, progress: int, message: str = ""
):
    """Broadcast a progress update to all connected clients for a project."""
    payload = {"status": status, "progress": progress, "message": message}
    dead = []
    for ws in connections.get(project_id, []):
        try:
            await ws.send_json(payload)
        except Exception:
            dead.append(ws)
    for ws in dead:
        connections[project_id].remove(ws)
