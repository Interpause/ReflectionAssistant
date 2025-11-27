import asyncio

import gradio as gr
import phoenix as px
from openinference.instrumentation.pydantic_ai import OpenInferenceSpanProcessor
from openinference.instrumentation.pydantic_ai.utils import is_openinference_span
from phoenix.otel import register

from src.agent import chat_with_agent
from src.storage import storage

# Initialize Tracing
tracer_provider = register()
tracer_provider.add_span_processor(
    OpenInferenceSpanProcessor(span_filter=is_openinference_span)
)

session = px.launch_app()
print(f"Phoenix UI launched at {session.url}")


async def chat_wrapper(message, history):
    """Wrapper for the agent chat function."""
    response = await chat_with_agent(message)
    return response


async def trigger_daily_ping():
    """Simulates a daily ping by injecting the prompt."""
    prompt = "Hey! It's time for your daily reflection. How was your day?"
    # In a real scenario, the bot initiates. Here we just return the prompt to start the chat.
    return prompt


async def trigger_weekly_ping():
    """Simulates a weekly ping."""
    prompt = "Happy Sunday! Ready for your weekly review?"
    return prompt


with gr.Blocks(title="Reflection Bot Test Interface") as demo:
    gr.Markdown("# Reflection Bot Test Interface")
    gr.Markdown(f"**Tracing UI**: [Click here]({session.url}) to view traces.")

    with gr.Row():
        with gr.Column(scale=4):
            chatbot = gr.Chatbot()
            msg = gr.Textbox(placeholder="Type your message here...")
            clear = gr.ClearButton([msg, chatbot])

        with gr.Column(scale=1):
            gr.Markdown("### Debug Controls")
            daily_btn = gr.Button("Trigger Daily Ping")
            weekly_btn = gr.Button("Trigger Weekly Ping")

            gr.Markdown("### RAG Debug")
            rag_query = gr.Textbox(label="Test RAG Query")
            rag_btn = gr.Button("Search Knowledge")
            rag_output = gr.Textbox(label="Retrieved Context", lines=10)

    # Chat Interaction
    async def user_message(user_msg, history):
        return "", history + [{"role": "user", "content": user_msg}]

    async def bot_response(history):
        # history is a list of dicts: [{'role': 'user', 'content': '...'}, ...]
        # We need to find the last user message.
        # In this simple flow, it's the last item.
        user_msg = history[-1]["content"]
        print(f"DEBUG: user_msg type: {type(user_msg)}")
        print(f"DEBUG: user_msg content: {user_msg}")

        # Gradio 6.x Chatbot (messages format) might return content as a list of dicts for multimodal support
        if (
            isinstance(user_msg, list)
            and len(user_msg) > 0
            and isinstance(user_msg[0], dict)
            and "text" in user_msg[0]
        ):
            user_msg = user_msg[0]["text"]
        elif isinstance(user_msg, dict) and "text" in user_msg:
            user_msg = user_msg["text"]

        response = await chat_wrapper(user_msg, history)
        history.append({"role": "assistant", "content": response})
        return history

    msg.submit(user_message, [msg, chatbot], [msg, chatbot], queue=False).then(
        bot_response, [chatbot], [chatbot]
    )

    # Ping Buttons - They just inject a "bot" message to start the flow
    async def inject_ping(ping_text, history):
        history.append({"role": "assistant", "content": ping_text})
        return history

    daily_btn.click(
        inject_ping,
        inputs=[
            gr.State("Hey! It's time for your daily reflection. How was your day?"),
            chatbot,
        ],
        outputs=[chatbot],
    )
    weekly_btn.click(
        inject_ping,
        inputs=[gr.State("Happy Sunday! Ready for your weekly review?"), chatbot],
        outputs=[chatbot],
    )

    # RAG Debug
    async def debug_rag(query):
        results = storage.search(query)
        return "\n\n".join(results) if results else "No results found."

    rag_btn.click(debug_rag, inputs=[rag_query], outputs=[rag_output])

if __name__ == "__main__":
    demo.launch()
