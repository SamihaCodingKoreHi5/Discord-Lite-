from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
from datetime import datetime

from .manager import manager
from .database import (
    init_db,
    save_message,
    get_chat_history,
    add_user,
    set_online,
    set_offline,
)
from .ai import ask_kareem

app = FastAPI(title="WebSocket Chat System V3 - Discord Clone")

# -----------------------------
# CORS Middleware
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Startup Event
# -----------------------------
@app.on_event("startup")
def startup():
    init_db()


# -----------------------------
# Health Check Endpoint
# -----------------------------
@app.get("/")
def home():
    return {
        "status": "running",
        "project": "WebSocket Chat System V3 (Discord Clone)"
    }


# -----------------------------
# WebSocket Endpoint
# -----------------------------
@app.websocket("/ws/{username}")
async def websocket_endpoint(websocket: WebSocket, username: str):
    # Duplicate username check
    if manager.username_exists(username):
        await websocket.accept()
        await websocket.send_text(json.dumps({
            "type": "error",
            "message": f"Username '{username}' is already in use. Please choose another."
        }))
        await websocket.close()
        return

    # Accept connection
    await manager.connect(username, websocket)

    add_user(username)
    set_online(username)

    # Send general channel chat history on load
    history = get_chat_history("general")
    await manager.send_personal(
        username,
        {
            "type": "history",
            "channel": "general",
            "messages": history
        }
    )

    # Notify all clients that user joined
    await manager.user_joined(username)

    try:
        while True:
            raw_data = await websocket.receive_text()
            data = json.loads(raw_data)
            message_type = data.get("type")
            channel = data.get("channel", "general")

            # -------------------------
            # Chat Message Event
            # -------------------------
            if message_type == "message":
                message = data.get("message", "").strip()
                if message == "":
                    continue

                # Save and broadcast user message
                save_message(username, message, channel=channel)
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                await manager.broadcast({
                    "type": "message",
                    "channel": channel,
                    "username": username,
                    "message": message,
                    "timestamp": timestamp
                })

                # Check if Kareem AI is queried
                if message.lower().startswith("@kareem"):
                    question = message[len("@kareem"):].strip()
                    reply = await ask_kareem(question)

                    # Save and broadcast AI response
                    save_message("🤖 Kareem", reply, channel=channel)
                    ai_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    await manager.broadcast({
                        "type": "message",
                        "channel": channel,
                        "username": "🤖 Kareem",
                        "message": reply,
                        "timestamp": ai_timestamp
                    })

            # -------------------------
            # Channel History Switch Event
            # -------------------------
            elif message_type == "request_history":
                channel_history = get_chat_history(channel)
                await websocket.send_text(json.dumps({
                    "type": "history",
                    "channel": channel,
                    "messages": channel_history
                }))

            # -------------------------
            # Typing Indicators
            # -------------------------
            elif message_type == "typing":
                await manager.typing(username, channel)

            elif message_type == "stop_typing":
                await manager.stop_typing(username)

    except WebSocketDisconnect:
        manager.disconnect(username)
        set_offline(username)
        await manager.user_left(username)
