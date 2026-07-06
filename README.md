# 💬 Discord Lite — Real-Time WebSocket Chat System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0+-009688.svg?style=flat&logo=FastAPI)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/SQLite-3.x-003B57.svg?style=flat&logo=SQLite)](https://sqlite.org/)
[![JavaScript](https://img.shields.io/badge/JavaScript-Vanilla%20ES6-F7DF1E.svg?style=flat&logo=JavaScript)](https://developer.mozilla.org/)

A production-quality, real-time messaging system built from scratch. It features a fully-functional, recruiter-level **Discord clone UI** complete with multiple channels, unread message notifications, member online/offline lists, user typing indicator loops, automatic WebSocket reconnection handling, database persistence, and a placeholder bot system prepared for easy LLM integrations.

---

## 🚀 Quick Start

### Installation & Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the backend server
python startup.py

# 3. Open frontend in browser
# Right-click frontend/index.html → "Open with Live Server"
# (or just open it directly in your browser)

# 4. [Optional] Run companion bots in another terminal
python chatbot.py
```

> **New to the project?** See [SETUP.md](SETUP.md) for detailed instructions and troubleshooting!

---

## 🎨 UI/UX Previews

> [!NOTE]
> _Insert visual showcases or screenshots of the Discord Lite interface here. Placeholders for high-fidelity views are listed below._

|                                                     Login Interface                                                     |                                                     Main Workspace                                                     |                                              Mobile Collapsed View                                              |
| :---------------------------------------------------------------------------------------------------------------------: | :--------------------------------------------------------------------------------------------------------------------: | :-------------------------------------------------------------------------------------------------------------: |
| ![Login Screenshot Placeholder](https://via.placeholder.com/600x400/2b2d31/ffffff?text=Discord+Lite+Glassmorphic+Login) | ![Workspace Screenshot Placeholder](https://via.placeholder.com/600x400/313338/ffffff?text=Discord+Lite+3-Column+Chat) | ![Mobile Screen Placeholder](https://via.placeholder.com/300x500/1e1f22/ffffff?text=Discord+Lite+Mobile+Layout) |

---

## ✨ Features

- **🛡️ Duplicate Username Protection**: Immediate WebSocket rejection and login error-shake animations when attempting to join with an active username.
- **💬 Real-Time Chat & Multi-Client Broadcasts**: Instant message relaying using python-based Starlette WebSockets.
- **📁 Multi-Channel Navigation**: Switch seamlessly between channels (`# general`, `# lounge`, `# kareem-bot`) with distinct scroll contexts.
- **🔴 Unread Message Badging**: Dynamic unread counters shown in the sidebar for messages arriving in inactive channels.
- **🗃️ Persistent Chat History**: Automatic loading of previous messages from SQLite databases scoped by channel on switch.
- **👥 Discord-style Member Sidebar**: Members grouped into **Online** and **Offline** panels. Offline members display a relative-time "last seen" timestamp (e.g., _5m ago_, _Yesterday_).
- **🎨 Hashed User Avatars**: Generates circular letter avatars using a stable color hash based on the username (ensures the same user always has the same avatar color).
- **✍️ Typing Status Loop**: Animated typing indicators ("_Username is typing..._") that show multiple concurrent typists.
- **⚡ Auto-Reconnection & Status Badges**: Automatic exponential-backoff socket reconnect loop displaying _Connected_, _Reconnecting..._, and _Disconnected_ statuses.
- **🤖 AI Helper (Kareem Bot)**: Integration structure for assistant bots. Triggers by mentioning `@Kareem <question>`.
- **💻 Responsive Design**: Dynamic glassmorphism panels, transitions, custom scrollbars, and fully collapsible sidebars for mobile devices.

---

## 🛠️ Tech Stack & Architecture

### Backend:

- **FastAPI**: Modern, high-performance web framework for APIs and WebSocket handlers.
- **Uvicorn**: Lightning-fast ASGI web server implementation.
- **SQLite**: Local relational database for lightweight, file-based chat history.
- **Pydantic**: Data validation and setting management.

### Frontend:

- **HTML5 & CSS3**: Custom grid/flex layouts, keyframe animations, and glassmorphic designs.
- **Vanilla ES6 JavaScript**: Event-driven client-side application logic (No heavy libraries or frameworks).

---

## 🗂️ Project Directory Structure

```text
WebSocket-Chat-System/
├── backend/
│   ├── main.py          # FastAPI application server & routing
│   ├── manager.py       # Connection and typing event manager
│   ├── database.py      # SQLite tables, queries, and column migrations
│   ├── models.py        # Pydantic schemas (messages, status, typing)
│   ├── ai.py            # Placeholder for Kareem AI assistant
│   └── chat.db          # SQLite Database (generated on startup; Git ignored)
│
├── frontend/
│   ├── index.html       # Discord layout markup and mobile overlays
│   ├── style.css        # Responsive stylesheets, variables, and keyframe definitions
│   └── app.js           # Client WS handling, relative times, and actions
│
├── requirements.txt     # Python backend dependencies
├── .gitignore           # File/folder exclusion configurations
├── LICENSE              # MIT License details
└── README.md            # High-fidelity developer documentation
```

---

## ⚙️ How WebSockets Work in This System

```mermaid
sequenceDiagram
    participant Client as Browser (app.js)
    participant Server as FastAPI (main.py)
    participant DB as Database (database.py)

    Client->>Server: HTTP GET /api (Handshake Request)
    Server-->>Client: WebSocket Upgrade Handshake (101 Switching Protocols)
    Note over Client,Server: WebSocket Connection Established

    Server->>DB: Fetch General History
    DB-->>Server: Message History List
    Server->>Client: Send JSON payload {type: "history", ...}
    Server->>Client: Broadcast System message {type: "system", message: "User joined"}
    Server->>DB: Mark user "Online"
    Server->>Client: Broadcast user list {type: "online_users", ...}

    Note over Client: User sends a message
    Client->>Server: Send JSON {type: "message", channel: "general", message: "Hello"}
    Server->>DB: Save message to SQLite
    Server->>Client: Broadcast message to ALL connected sockets
```

---

## 💾 Database Schema Design

The SQLite database (`chat.db`) contains two tables created automatically on startup:

### `messages`

Stores channel messages, timestamps, and usernames:

| Column      | Type    | Constraints                | Description                            |
| :---------- | :------ | :------------------------- | :------------------------------------- |
| `id`        | INTEGER | PRIMARY KEY AUTOINCREMENT  | Unique row identifier                  |
| `username`  | TEXT    | NOT NULL                   | User who sent the message              |
| `message`   | TEXT    | NOT NULL                   | Body of the message                    |
| `timestamp` | TEXT    | NOT NULL                   | Date-time string `YYYY-MM-DD HH:MM:SS` |
| `channel`   | TEXT    | NOT NULL DEFAULT 'general' | Target channel routing                 |

### `users`

Tracks the global directory of registered users and online statuses:

| Column      | Type    | Constraints | Description                               |
| :---------- | :------ | :---------- | :---------------------------------------- |
| `username`  | TEXT    | PRIMARY KEY | Unique user nickname                      |
| `online`    | INTEGER | DEFAULT 0   | Status flag (`1` = Online, `0` = Offline) |
| `last_seen` | TEXT    | NULL        | Timestamp of last disconnect              |

---

## 🚀 Setup & Installation

### Prerequisites

- Python 3.10 or higher installed.
- A modern web browser.

### 1. Configure the Backend

First, clone the repository and navigate to the project directory:

```bash
git clone https://github.com/SamihaCodingKoreHi5/WebSocket-Chat-System.git
cd WebSocket-Chat-System
```

Create a virtual environment (optional but recommended):

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Launch the FastAPI server using Uvicorn:

```bash
# Option A: Run from the root directory using --app-dir
python -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload

# Option B: Navigate to backend/ and run directly
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

> [!TIP]
> The server will start on `http://127.0.0.1:8000`. You can visit `http://127.0.0.1:8000/docs` to test endpoint layouts in Swagger UI.

### 2. Configure the Frontend

Since the frontend is built using standard Vanilla HTML, CSS, and ES6 JavaScript, **no bundlers or compilers are required**.

To open:

- Simply open the [index.html](file:///e:/TEACHING%20PYTHON%20JUNIOR's,%20STUDENT's/My%20Git%20HUB%20Project's%20for%20teaching%20Py/WebSocket-Chat-System/frontend/index.html) file directly in your browser.
- Alternatively, run a lightweight local HTTP server in the `frontend/` folder:

```bash
cd frontend
# Using Python's quick server
python -m http.server 3000
```

Open your browser and navigate to `http://localhost:3000`.

---

## 🤖 Kareem AI Assistant Interface

The chat contains a helper bot called **Kareem**.

- Mentions in chat starting with `@Kareem` (e.g., `@Kareem hello`) will trigger the placeholder agent.
- Kareem is currently disabled by default. It will reply: `"Kareem AI is currently disabled. Enable Gemini later."`.
- **Gemini Transition**: The architecture is set up in `backend/ai.py`. To plug in Google Gemini, you only need to modify `backend/ai.py` to call `google.generativeai` with a Gemini API key. No other files will need changes.

---

## 🔮 Future Improvements

1. **Gemini Live Integration**: Update `backend/ai.py` to instantiate `google-generativeai` models using secure environment variables.
2. **Channel Creation**: Add visual UI hooks to let users create and name custom chat channels on the fly.
3. **Direct Messages (DMs)**: Support individual messaging channels between users.
4. **Rich Media Messages**: Support sending images, markdown snippets, code-blocks, and files over WebSocket.

---

## 🤝 Contributing

Contributions are welcome! If you'd like to improve the codebase, feel free to fork the repository, make changes, and open a pull request.

1. Fork the Project.
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`).
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the Branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

---

## 📝 License

Distributed under the MIT License. See [LICENSE](file:///e:/TEACHING%20PYTHON%20JUNIOR's,%20STUDENT's/My%20Git%20HUB%20Project's%20for%20teaching%20Py/WebSocket-Chat-System/LICENSE) for more information.

---

## 🧑‍💻 Author Section

**Author**: Samiha Fatima  
**GitHub**: [SamihaCodingKoreHi5](https://github.com/SamihaCodingKoreHi5)

[![Samiha's GitHub Stats](https://img.shields.io/badge/GitHub-SamihaCodingKoreHi5-181717?style=flat&logo=github)](https://github.com/SamihaCodingKoreHi5)
