# agent_local.py
import os

from langchain.tools import tool
import datetime
from langchain.agents import create_agent
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama
from rag_local import load_documents, split_documents, get_embedding_function, index_documents, CHROMA_PATH, create_rag_chain

@tool
def get_current_datetime(format: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Returns the current date and time.
    Use this tool whenever the user asks for the current date or time.
    """
    return datetime.datetime.now().strftime(format)

_rag_chain = None

def get_rag_chain():
    """Build the RAG chain once per process; reuse it on every tool call."""
    global _rag_chain
    if _rag_chain is None:
        docs = load_documents()
        chunks = split_documents(docs)
        ef = get_embedding_function()
        # Only index if not already done; otherwise load
        if not os.path.exists(CHROMA_PATH):
            vs = index_documents(chunks, ef)
        else:
            vs = Chroma(persist_directory=CHROMA_PATH, embedding_function=ef)
        _rag_chain = create_rag_chain(vs)
    return _rag_chain

@tool
def search_my_documents(query: str) -> str:
    """
    Answers a question using the Llama 2 research paper stored in the data/ folder.
    Use this tool whenever the user asks about the paper's contents, methods,
    training details, or results. Pass the user's question through as-is.
    """
    return get_rag_chain().invoke(query)

tools = [get_current_datetime, search_my_documents]

llm = ChatOllama(model="qwen3:8b", temperature=0, num_ctx=8192)
# create_agent is thecurrent v1.x API for building agents
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt = "You are a helpful assistant. Use tools when needed.",
)

# Run the agent
user_input = "What does the Llama 2 paper say about today's date relative to its publication?"
# user_input = "What is the current date?"
# user_input = "Tell me a joke?"
# user_input = "What's a good restaurant in Bangalore?"
result = agent.invoke({"messages": [{"role": "user", "content": user_input}]})

# Inspect output
for msg in result["messages"]:
    preview = msg.content or f"[calls: {[tc['name'] for tc in msg.tool_calls]}]"
    print(f"{msg.type:>10}: {preview}")