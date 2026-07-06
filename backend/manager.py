from fastapi import WebSocket
from typing import Dict
import json


class ConnectionManager:
    def __init__(self):
        # username -> websocket
        self.active_connections: Dict[str, WebSocket] = {}
        # username -> channel (tracks who is typing and where)
        self.typing_users: Dict[str, str] = {}

    async def connect(self, username: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[username] = websocket

    def disconnect(self, username: str):
        if username in self.active_connections:
            del self.active_connections[username]
        if username in self.typing_users:
            del self.typing_users[username]

    def username_exists(self, username: str):
        return username in self.active_connections

    async def send_personal(self, username: str, data: dict):
        websocket = self.active_connections.get(username)
        if websocket:
            await websocket.send_text(json.dumps(data))

    async def broadcast(self, data: dict):
        disconnected = []
        for username, websocket in self.active_connections.items():
            try:
                await websocket.send_text(json.dumps(data))
            except:
                disconnected.append(username)

        # Remove broken connections
        for username in disconnected:
            self.disconnect(username)
            # Update database if connection broke
            try:
                from .database import set_offline
                set_offline(username)
            except Exception as e:
                print(
                    f"Error set_offline for broken connection {username}: {e}")

        if disconnected:
            await self.update_online_users()

    async def update_online_users(self):
        # Import dynamically to avoid circular import issues
        from .database import get_all_users
        users = get_all_users()
        await self.broadcast({
            "type": "online_users",
            "users": users
        })

    async def user_joined(self, username: str):
        await self.broadcast({
            "type": "system",
            "channel": "general",
            "message": f"✨ {username} joined the chat."
        })
        await self.update_online_users()

    async def user_left(self, username: str):
        await self.broadcast({
            "type": "system",
            "channel": "general",
            "message": f"👋 {username} left the chat."
        })
        await self.update_online_users()

    async def typing(self, username: str, channel: str):
        self.typing_users[username] = channel
        await self.broadcast({
            "type": "typing",
            "username": username,
            "channel": channel
        })

    async def stop_typing(self, username: str):
        if username in self.typing_users:
            channel = self.typing_users.pop(username)
            await self.broadcast({
                "type": "stop_typing",
                "username": username,
                "channel": channel
            })


manager = ConnectionManager()
