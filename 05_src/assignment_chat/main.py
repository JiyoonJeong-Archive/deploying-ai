# main.py
import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, MessagesState, START
from langchain.chat_models import init_chat_model
from langgraph.prebuilt.tool_node import ToolNode, tools_condition
from langchain_core.messages import SystemMessage
import langsmith

from assignment_chat.prompts import return_instructions
from assignment_chat.tools_nasa import get_nasa_space_data
from assignment_chat.tools_semantic import search_environmental_knowledge_base
from assignment_chat.tools_water import get_usgs_water_streamflow

load_dotenv()
load_dotenv(".secrets")

# Initialize Chat Model with proxy route credentials
chat_agent = init_chat_model(
    "openai:gpt-4o-mini",
    temperature=0.7,
    base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1', 
    api_key='any value',
    default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')}
)

# Turn off LangChain cloud logging
os.environ["LANGCHAIN_TRACING_V2"] = "false"
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"

# Aggregate our 3 distinct mandatory services
tools = [get_nasa_space_data, search_environmental_knowledge_base, get_usgs_water_streamflow]
instructions = return_instructions()

def call_model(state: MessagesState):
    """LLM determines whether to leverage tools or respond directly."""
    messages_payload = [SystemMessage(content=instructions)] + state["messages"]
    with langsmith.tracing_context(enabled=False):
        response = chat_agent.bind_tools(tools).invoke(messages_payload)
    return {"messages": [response]}

def get_graph():
    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("tools", ToolNode(tools))
    
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges("call_model", tools_condition)
    builder.add_edge("tools", "call_model")
    
    return builder.compile()