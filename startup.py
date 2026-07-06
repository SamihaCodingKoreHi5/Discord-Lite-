#!/usr/bin/env python
"""
startup.py - Start the WebSocket Chat System Server

This script starts the FastAPI server on localhost:8000
The frontend will be accessible at http://localhost:8000 (serve with Live Server)
"""

import uvicorn
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    print("=" * 60)
    print("  🚀 WebSocket Chat System - Backend Server")
    print("=" * 60)
    print()
    print("📍 Server starting on: http://localhost:8000")
    print("📍 WebSocket: ws://localhost:8000/ws/{username}")
    print()
    print("💡 Next Steps:")
    print("   1. Open frontend/index.html in your browser (use Live Server)")
    print("   2. Enter a username to join the chat")
    print("   3. (Optional) Run: python chatbot.py (in another terminal)")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    print()

    uvicorn.run(
        "backend.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
