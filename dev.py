"""Development entrypoint."""

import asyncio
import logging
import sys

from rich.logging import RichHandler

from src.bot import main


def configure_logging():
    """Configures logging for development: Rich console + File."""
    # Create a custom logger configuration
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[
            # Rich Handler for beautiful console output
            RichHandler(rich_tracebacks=True),
            # File Handler for persistent logs
            logging.FileHandler("bot.log", mode="a", encoding="utf-8"),
        ],
    )

    # Adjust specific loggers if needed
    # logging.getLogger("aiogram").setLevel(logging.INFO)


import phoenix as px

if __name__ == "__main__":
    configure_logging()

    # Launch Arize Phoenix UI
    session = px.launch_app()
    print(f"Phoenix UI launched at {session.url}")

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
