"""Bot implementation."""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message
from openinference.instrumentation.pydantic_ai import OpenInferenceSpanProcessor
from openinference.instrumentation.pydantic_ai.utils import is_openinference_span
from phoenix.otel import register

from src.agent import chat_with_agent
from src.config import settings
from src.scheduler import scheduler_manager

# Initialize Bot
dp = Dispatcher()


@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    """This handler receives messages with `/start` command."""
    await message.answer(
        f"Hello, {html.bold(message.from_user.full_name)}! I am Bot, your reflection assistant."
    )


@dp.message()
async def echo_handler(message: Message) -> None:
    """Handler will forward receive a message back to the sender."""
    try:
        # Send typing action
        await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")

        # Get response from Agent
        response = await chat_with_agent(message.text)
        await message.answer(response)
    except Exception as e:
        logging.error(f"Error handling message: {e}")
        await message.answer("Sorry, I'm having a bit of a brain fart. Try again?")


async def send_daily_ping():
    """Send daily ping to user."""
    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    try:
        await bot.send_message(
            chat_id=settings.telegram_chat_id,
            text="Hey! It's time for your daily reflection. How was your day?",
        )
    finally:
        await bot.session.close()


async def send_weekly_ping():
    """Send weekly ping to user."""
    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    try:
        await bot.send_message(
            chat_id=settings.telegram_chat_id,
            text="Happy Sunday! Ready for your weekly review?",
        )
    finally:
        await bot.session.close()


async def main() -> None:
    """Main entrypoint."""
    # Initialize Tracing
    tracer_provider = register()
    tracer_provider.add_span_processor(
        OpenInferenceSpanProcessor(span_filter=is_openinference_span)
    )

    # Initialize Bot instance with default bot properties which will be passed to all API calls
    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    # Start Scheduler
    scheduler_manager.add_daily_job(send_daily_ping, hour=21, minute=0)
    scheduler_manager.add_weekly_job(
        send_weekly_ping, day_of_week="sun", hour=21, minute=0
    )
    scheduler_manager.start()

    # And the run events dispatching
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
