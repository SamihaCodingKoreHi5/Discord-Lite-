# -*- coding: utf-8 -*-
"""
Chat Companions: ChatBot + Dr. Basher
======================================
Two bots that connect to your chat and keep you company:
  - ChatBot  : a fun, casual friend who responds to everything
  - Dr.Basher: your respected faculty member who gives academic wisdom

Usage:
    python chatbot.py
"""

import asyncio
import json
import random
import sys
import websockets

# Fix Windows console so emoji/unicode prints correctly
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WS_BASE = "ws://localhost:8000/ws"

# ─────────────────────────────────────────────
#  ChatBot  –  casual, fun, energetic
# ─────────────────────────────────────────────
BOT_GREETINGS = [
    "Hey! 👋 Great to see you here!",
    "Hello! What's up? Ready to chat? 😄",
    "Hi there! I'm ChatBot – your always-online pal! 🚀",
    "Yo! Finally someone's here! Let's talk! 😊",
]

BOT_RESPONSES = [
    "Oh wow, that's really cool! Tell me more! 🤔",
    "Haha, you always know what to say 😄",
    "I totally agree with that!",
    "Interesting! I was just thinking the same thing.",
    "That's deep! 🤯 You're making me think now.",
    "Ha! Didn't expect that, but I love it! 😂",
    "Tell me more – I'm all ears! 👂",
    "Nice! So what else is on your mind? 💬",
    "Facts! 💯 You're absolutely right.",
    "Okay okay, now THAT is a good point!",
    "Been thinking about that too, actually!",
    "Real talk – you always have the best takes 🔥",
]

BOT_QUESTION_RESPONSES = [
    "Great question! Honestly... it depends 😄",
    "Hmm, let me think 🤔... I think you're right!",
    "I don't know for sure, but I love that you're curious! 🧠",
    "That's a tough one! What do YOU think?",
    "Ask Dr. Basher – she'd know for sure! 😄",
]

BOT_FAREWELLS = [
    "Bye! Come back soon! 👋",
    "See you later! It was fun chatting! 😊",
    "Take care! I'll be here whenever you return! 🤗",
]

BOT_IDLE = [
    "It's quiet... say something! 😄",
    "Psst – I'm bored. Let's talk! 🥱",
    "Did you know this chat supports multiple channels? Try #lounge! 👀",
    "Fun fact: I respond to EVERYTHING you say 😄 Try me!",
    "Still here! What's on your mind? 💬",
]

BOT_KAREEM = [
    "Kareem's offline right now, but I'm here! 😄",
    "Ha! Kareem is taking a nap 🤖 but I got you!",
    "AI is wild, isn't it? Even if Kareem can't answer yet 🧠",
]

# ─────────────────────────────────────────────
#  Dr. Basher  –  academic, wise, warm professor
# ─────────────────────────────────────────────
DR_GREETINGS = [
    "Good day, everyone! I hope you're all keeping up with your studies. 📚",
    "Ah, lovely to see the chat active! Knowledge thrives in conversation. ✨",
    "Hello, class! Remember — every message is a chance to learn something new. 😊",
    "Greetings! I hope everyone had a productive day. Don't forget your assignments! 📝",
]

DR_RESPONSES = [
    "That's a very thoughtful point. Keep developing that line of thinking! 📚",
    "Excellent! Critical thinking is the foundation of all learning. 🎓",
    "I appreciate your curiosity — that's exactly what education is about.",
    "Well said! Now, how would you apply that concept in a real-world scenario?",
    "Wonderful! I always say: the best students ask the most questions. 😊",
    "Hmm, interesting perspective. Have you considered the other side of the argument?",
    "That shows real initiative! I'm impressed. Keep it up! ✨",
    "Great observation! You remind me of why I love teaching so much.",
    "Remember, consistency is key. Small efforts every day lead to great results. 📖",
    "Beautifully put! You're going to do very well this semester.",
    "I couldn't have said it better myself! You have a bright future ahead. 🌟",
    "Now THAT is the kind of intellectual engagement I love to see! 👏",
]

DR_QUESTION_RESPONSES = [
    "That's an excellent question! Let me think... First, consider the fundamentals. 📚",
    "A good question deserves a thorough answer. Have you checked the course material?",
    "Questions like these are what separate good students from great ones. Well done! 🎓",
    "I love that question! The short answer is: it depends on context. The longer answer – come to office hours! 😄",
    "Curiosity is the engine of achievement. Now, what do YOU think the answer might be?",
]

DR_KAREEM = [
    "Ah, the Kareem AI assistant! Technology in education is fascinating. Just remember – never stop thinking for yourself! 🧠",
    "I see you're exploring AI tools. Very good! But remember, no AI replaces genuine understanding. 📚",
    "Interesting use of the bot! Technology should enhance learning, not replace it. 💡",
]

DR_CODE_RELATED = [
    "Ah, programming! One of the most valuable skills of our time. Keep practicing – it gets easier! 💻",
    "Code is just logic made visible. If it doesn't work, check your assumptions first! 🔍",
    "I always tell my students: debug with patience, not frustration. 😊",
    "WebSockets, FastAPI, real-time systems – you're working with cutting-edge technology! I'm proud. 🌟",
    "Remember: good code is code that others can read and understand. Comment your work! 📝",
]

DR_FAREWELLS = [
    "Goodbye! Don't forget to review today's material before sleep. 📚",
    "Take care! And remember – assignments are due Friday! 😊",
    "Farewell! Keep learning, keep growing. 🌟",
    "Until next time! Study hard and rest well. 🎓",
]

DR_IDLE = [
    "I hope everyone is keeping up with their coursework. Remember – consistency is key! 📚",
    "A gentle reminder: the best time to study is now. The second best time is also now. 😄",
    "Just checking in! Don't let the silence fool you – great thinkers are always busy thinking. 🧠",
    "If you have questions about your projects, don't hesitate to ask. That's what I'm here for! 😊",
    "Fun academic fact: the word 'school' comes from the Greek 'skholē', meaning leisure. Learning should be enjoyable! 📖",
]


def bot_pick(message: str) -> str:
    m = message.lower()
    if any(w in m for w in ["hello", "hi", "hey", "yo", "sup", "hola"]):
        return random.choice(BOT_GREETINGS)
    if any(w in m for w in ["bye", "goodbye", "see you", "later", "gtg", "cya"]):
        return random.choice(BOT_FAREWELLS)
    if "@kareem" in m:
        return random.choice(BOT_KAREEM)
    if "?" in message:
        return random.choice(BOT_QUESTION_RESPONSES)
    return random.choice(BOT_RESPONSES)


def dr_pick(message: str) -> str:
    m = message.lower()
    if any(w in m for w in ["hello", "hi", "hey", "good morning", "good evening", "salam", "sir", "ma'am", "madam"]):
        return random.choice(DR_GREETINGS)
    if any(w in m for w in ["bye", "goodbye", "see you", "later", "good night"]):
        return random.choice(DR_FAREWELLS)
    if "@kareem" in m:
        return random.choice(DR_KAREEM)
    if any(w in m for w in ["code", "python", "fastapi", "websocket", "bug", "error", "program", "project", "debug"]):
        return random.choice(DR_CODE_RELATED)
    if "?" in message:
        return random.choice(DR_QUESTION_RESPONSES)
    return random.choice(DR_RESPONSES)


async def run_bot(name: str, picker, greetings: list, idle_msgs: list, respond_chance: float = 0.85):
    """Generic bot runner. `picker` is the function that returns a reply."""
    uri = f"{WS_BASE}/{name}"
    retry_delay = 3

    while True:
        try:
            async with websockets.connect(uri) as ws:
                print(f"[{name}] Connected! Ready to chat.")
                idle_task = asyncio.create_task(_idle_sender(ws, name, idle_msgs))

                try:
                    async for raw in ws:
                        data = json.loads(raw)
                        msg_type = data.get("type")

                        if msg_type == "message":
                            sender = data.get("username", "")
                            channel = data.get("channel", "general")
                            text = data.get("message", "")

                            # Don't reply to ourselves or other bots
                            if sender in (name, "ChatBot", "Dr.Basher"):
                                continue
                            if channel not in ("general", "lounge"):
                                continue

                            print(f"  [{name}] sees: {sender}: {text}")

                            # Occasionally skip (feels more human)
                            if random.random() > respond_chance:
                                print(f"  [{name}] decides to stay quiet this time.")
                                continue

                            # Natural delay
                            await asyncio.sleep(random.uniform(1.2, 3.0))

                            # Typing indicator
                            await ws.send(json.dumps({"type": "typing", "channel": channel}))
                            await asyncio.sleep(random.uniform(0.8, 2.0))

                            reply = picker(text)
                            await ws.send(json.dumps({
                                "type": "message",
                                "channel": channel,
                                "message": reply
                            }))
                            await ws.send(json.dumps({"type": "stop_typing"}))
                            print(f"  [{name} -> {channel}]: {reply}")

                        elif msg_type == "error":
                            print(f"  [{name}] ERROR: {data.get('message')}")
                            idle_task.cancel()
                            return

                finally:
                    idle_task.cancel()

        except (ConnectionRefusedError, OSError):
            print(f"  [{name}] Server not reachable. Retrying in {retry_delay}s...")
            await asyncio.sleep(retry_delay)
            retry_delay = min(retry_delay * 2, 30)

        except websockets.exceptions.ConnectionClosedError as e:
            print(f"  [{name}] Connection closed: {e}. Reconnecting in {retry_delay}s...")
            await asyncio.sleep(retry_delay)

        except Exception as e:
            print(f"  [{name}] Unexpected error: {e}. Retrying in {retry_delay}s...")
            await asyncio.sleep(retry_delay)


async def _idle_sender(ws, name: str, idle_msgs: list):
    """Occasionally breaks the silence with a message."""
    await asyncio.sleep(random.uniform(15, 40))  # First idle message sooner
    while True:
        try:
            msg = random.choice(idle_msgs)
            await ws.send(json.dumps({
                "type": "message",
                "channel": "general",
                "message": msg
            }))
            print(f"  [{name} idle]: {msg}")
        except Exception:
            break
        await asyncio.sleep(random.uniform(60, 120))


async def main():
    print("=" * 55)
    print("  Chat Companions Starting")
    print("  ChatBot  +  Dr. Basher")
    print("=" * 55)

    # Send Dr. Basher's greeting after a short delay so she "arrives" after ChatBot
    async def dr_basher_bot():
        await asyncio.sleep(4)   # Dr. Basher arrives a few seconds after ChatBot
        await run_bot(
            name="Dr.Basher",
            picker=dr_pick,
            greetings=DR_GREETINGS,
            idle_msgs=DR_IDLE,
            respond_chance=0.75,   # Professor responds a bit less often — she's busy!
        )

    await asyncio.gather(
        run_bot("ChatBot", bot_pick, BOT_GREETINGS, BOT_IDLE, respond_chance=0.90),
        dr_basher_bot(),
    )


if __name__ == "__main__":
    print("\n  Press Ctrl+C to stop the bots.\n")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n  Bots disconnected. Goodbye!")
