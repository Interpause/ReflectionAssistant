import asyncio
import os

from pydantic_ai import Agent

from src.config import settings

# Set API Key
os.environ["GOOGLE_API_KEY"] = settings.google_api_key


async def main():
    agent = Agent("gemini-1.5-flash")
    print("Running agent...")
    try:
        result = await agent.run("Hello, how are you?")
        print("Result:", result.data)
    except Exception as e:
        print("Error:", e)
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
