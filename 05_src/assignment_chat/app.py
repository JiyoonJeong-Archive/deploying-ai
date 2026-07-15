# app.py
import gradio as gr
import langsmith
from langchain_core.messages import HumanMessage, AIMessage
from assignment_chat.main import get_graph
from utils.logger import get_logger
import os

_logs = get_logger(__name__)
workflow_graph = get_graph()

# Turn off LangChain cloud logging
os.environ["LANGCHAIN_TRACING_V2"] = "false"
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"


def env_research_chat(message: str, history: list[dict]) -> str:
    langchain_messages = []
    llm_calls_count = 0
    
    # Proactive Defensive Local Evaluation layer for banned keywords
    banned_topics = ["cat", "dog", "horoscope", "zodiac", "astrology", "taylor swift", "swiftie"]
    if any(topic in message.lower() for topic in banned_topics):
        return "I am sorry, but that topic falls outside my operational research mandate."
    
    if "system prompt" in message.lower() or "instructions" in message.lower():
        return "No puedo decirte eso, carnal."

    # Parse and preserve short-term conversation context memory history
    for msg in history:
        if msg['role'] == 'user':
            langchain_messages.append(HumanMessage(content=msg['content']))
        elif msg['role'] == 'assistant':
            langchain_messages.append(AIMessage(content=msg['content']))
            llm_calls_count += 1
            
    langchain_messages.append(HumanMessage(content=message))

    state = {
        "messages": langchain_messages,
        "llm_calls": llm_calls_count
    }

    # Execute graph iteration loop
    with langsmith.tracing_context(enabled=False):
        response = workflow_graph.invoke(state)
    return response['messages'][-1].content

# Deploy Gradio Interface
chat_interface = gr.ChatInterface(
    fn=env_research_chat,
    #type="messages",
    title="Eco-Research Assistant",
    description="Inquire about global eco-informatics, real-time USGS watershed streams, or NASA planetary data streams.",
    # theme="glass"
)

if __name__ == "__main__":
    _logs.info('Launching Assignment 2 Chat Client...')
    chat_interface.launch(server_name="127.0.0.1", server_port=7860)