# Bot - Your Personal Reflection Assistant

**Bot** is an AI-powered Telegram companion designed to help you maintain a consistent reflection practice. It proactively interviews you daily and weekly, transcribing your thoughts into structured Markdown, and helping you track long-term goals with contextual awareness.

## Features

- **Proactive Pings**: Bot messages you at a fixed time every day for a daily reflection and once a week for a weekly review. It follows up if you forget!
- **Contextual Awareness**: Uses RAG (Retrieval-Augmented Generation) to recall your previous reflections, making conversations feel continuous and human-like.
- **Template-Based Interviewing**: You provide the Markdown template; Bot asks the questions until it's filled.
- **Open-Ended Listening**: Beyond the template, Bot is always ready to listen and transcribe your unstructured thoughts.
- **Goal Tracking**: Helps you articulate and track long-term strategies and plans.
- **Knowledge Graph**: Automatically creates Wikilink-style `[[links]]` between your plans and reflections to build a connected knowledge base.

## Tech Stack

- **[Pydantic AI](https://github.com/pydantic/pydantic-ai)**: For robust, type-safe agentic logic.
- **[aiogram](https://github.com/aiogram/aiogram)**: For asynchronous Telegram bot interactions.
- **[pydantic-settings](https://github.com/pydantic/pydantic-settings)**: For configuration management.

## TODO

- [ ] **Core Logic**: Implement the main Telegram bot loop and scheduling system.
- [ ] **Agentic Brain**: Build the Pydantic AI agent with RAG capabilities.
- [ ] **Storage**: Implement the Markdown file storage and Wikilink generation.
- [ ] **Deployment**: Dockerize the application for easy hosting.
