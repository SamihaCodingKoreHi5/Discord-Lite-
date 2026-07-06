# Setup & Installation Guide

## Prerequisites

- Python 3.10 or higher
- A modern web browser
- VS Code or another code editor

## Quick Start

### 1. Install Dependencies

Open a terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

### 2. Start the Backend Server

In your terminal, run:

```bash
python startup.py
```

You should see:

```
🚀 WebSocket Chat System - Backend Server
📍 Server starting on: http://localhost:8000
```

### 3. Open the Frontend

- Navigate to the `frontend/` folder
- Right-click `index.html` → **Open with Live Server** (requires VS Code Live Server extension)
  - If you don't have Live Server: Install the extension from VS Code marketplace
  - Alternatively, open `index.html` directly in your browser (some features may be limited)

### 4. Join the Chat

- Enter a username in the login screen
- Click "Join Chat"
- You're now connected!

### 5. (Optional) Run Companion Bots

In a **new terminal**, run:

```bash
python chatbot.py
```

This starts two AI companions:

- **ChatBot**: Fun and energetic, responds to most messages
- **Dr. Basher**: Academic and wise, responds thoughtfully

---

## Project Structure

```
WebSocket-Chat-System/
├── backend/
│   ├── __init__.py       # Makes backend a Python package
│   ├── main.py           # FastAPI server & WebSocket handler
│   ├── manager.py        # Connection management
│   ├── database.py       # SQLite operations
│   ├── ai.py             # AI assistant placeholder
│   └── models.py         # Pydantic data models
├── frontend/
│   ├── index.html        # Chat UI
│   ├── app.js            # Client-side logic
│   └── style.css         # Styling
├── chatbot.py            # Companion bot runner
├── startup.py            # Server startup script (NEW)
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation
```

---

## Troubleshooting

### "Port 8000 is already in use"

- The server is already running on another process
- Kill it: `lsof -ti:8000 | xargs kill -9` (Mac/Linux) or close the terminal running it
- Or change the port in `startup.py`

### "Module not found" errors

- Make sure you ran `pip install -r requirements.txt`
- Check that you're running the command from the project root directory

### Frontend can't connect to WebSocket

- Verify the backend is running (you should see the green "Connected" badge)
- Check browser console (F12) for WebSocket errors
- Make sure the server is on `localhost:8000`

### Bot doesn't respond

- Make sure the backend is running first
- Then start `python chatbot.py`
- Bots only respond in #general and #lounge channels
- They occasionally stay quiet (feels more human!)

---

## Features to Explore

✨ **Try these while chatting:**

1. **Switch Channels**: Click #general, #lounge, or #kareem-bot
2. **Typing Indicators**: Type and watch others see "User is typing..."
3. **Member List**: See who's online and when they were last seen
4. **Unread Badges**: Message counts appear on inactive channels
5. **AI Helper**: Type `@Kareem hello` to query the assistant (currently disabled)
6. **Multiple Users**: Open another browser tab/window, join with a different username!
7. **Message History**: Chat history persists in `chat.db` even after restart

---

## For Educators

This project is designed to teach:

- **WebSockets** and real-time communication
- **FastAPI** server development
- **SQLite** database operations
- **Async/Await** patterns in Python
- **Event-driven JavaScript** client programming
- **REST API** concepts

All code includes comments and follows best practices!

---

## Common Customizations

### Change Server Port

Edit `startup.py`, line ~33:

```python
port=8000,  # Change this number
```

### Add New Channels

Edit `frontend/app.js`, line ~13:

```javascript
const channelDescriptions = {
  general: "...",
  lounge: "...",
  "new-channel": "Your description here", // ADD THIS
};
```

Then update line ~23 to include the new channel in unread counts.

### Customize Bot Responses

Edit `chatbot.py` and modify the response arrays like `BOT_RESPONSES`, `DR_RESPONSES`, etc.

---

## Need Help?

- Check the main [README.md](README.md)
- Review comments in the code
- Test the system in multiple browsers simultaneously
- Check browser console (F12) for JavaScript errors
- Check terminal for Python errors

Happy coding! 🎉
