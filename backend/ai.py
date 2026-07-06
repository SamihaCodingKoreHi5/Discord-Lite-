"""
ai.py

This module contains the AI assistant (Kareem).
Currently, Kareem is disabled. This functions as a placeholder.

Later, you can replace the implementation of ask_kareem()
without changing any other files.
"""


class KareemAI:
    def __init__(self):
        self.name = "Kareem"

    async def ask(self, prompt: str) -> str:
        return "Kareem AI is currently disabled. Enable Gemini later."


# Singleton instance
kareem = KareemAI()


async def ask_kareem(prompt: str) -> str:
    """
    Main function used by the server.

    Example:
        response = await ask_kareem("hello")
    """
    return await kareem.ask(prompt)
