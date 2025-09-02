import json
from typing import Dict, List

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.session_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        """Accept websocket connection and store it."""
        await
        websocket.accept()
        self.active_connections.append(websocket)
        self.session_connections[session_id] = websocket

    def disconnect(self, websocket: WebSocket, session_id: str):
        """Remove websocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if session_id in self.session_connections:
            del self.session_connections[session_id]

    async def send_personal_message(self, message: str, session_id: str):
        """Send message to specific session."""
        if session_id in self.session_connections:
            await
            self.session_connections[session_id].send_text(message)

    async def send_json_message(self, data: dict, session_id: str):
        """Send JSON message to specific session."""
        await
        self.send_personal_message(json.dumps(data), session_id)
