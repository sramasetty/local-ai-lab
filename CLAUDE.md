# Local AI Lab

## What this project is

A structured learning lab for building local RAG (Retrieval-Augmented Generation) and AI Agents using Ollama, Qwen 3, and LangChain 1.x on Apple Silicon.

## Stack

- **Runtime:** Python 3.12 (via `uv`)
- **Orchestration:** LangChain 1.x, LangGraph
- **Models:** Qwen 3 (8b, 14b), nomic-embed-text (via Ollama)
- **Engine:** MLX (optimized for M4 Pro GPU)
- **Vector DB:** ChromaDB (via `langchain-chroma`)

## Commands

- **Environment:** `uv run python script.py`, `uv add <pkg>`
- **Ollama:** `ollama run qwen3:8b`, `ollama pull nomic-embed-text`
- **Verification:** `uv run python -c "import langchain_ollama, langchain_chroma; print('Environment verified!')"`

## Architecture

- **RAG:** Load (PyPDF) -> Split -> Embed (Nomic) -> Store (Chroma) -> Retrieve -> Generate (Qwen 3).
- **Agents:** Built using LangGraph `create_agent` pattern (LangChain 1.0+).

## Conventions

- **Prompts:** Define inline using `ChatPromptTemplate`; avoid deprecated LangChain Hub.
- **Persistence:** `langchain-chroma` handles vector store persistence automatically.
- **Context:** Set `num_ctx=8192` explicitly in Python scripts for predictable RAG performance.

## Things Claude must NOT do

- Never write tutorial code for Shashi (Teacher Mode).
- Do not use deprecated `AgentExecutor` or `create_tool_calling_agent`; use LangGraph.

## Gotchas

- **Memory:** 24GB Unified Memory allows 32k context, but 8k is recommended for speed.
- **Models:** Qwen 3:8b is the workhorse; Qwen 3:14b for complex agentic logic.
- **Imports:** Use `langchain_chroma` and `langchain_ollama` packages, not community legacy paths.
- **Embedding batches:** `Chroma.from_documents` needs `batch_size=32`; one 343-chunk batch kills the Ollama server.
- **Stale index:** delete `chroma_db/` after changing `chunk_size` — the load-or-index guard silently reuses old vectors.
- **num_ctx truncation:** Ollama cuts the prompt start when context overflows, destroying the instruction header. Qwen 3 thinking tokens count against the window.
- **`tool` import:** in langchain 1.7.1 it's `langchain.tools`, not `langchain.agents` as the textbook shows.
- **Agent tool calls:** the tool-call `ai` message has empty `content`; the call lives in `msg.tool_calls`.

## Applied Learning

<!-- Self-evolving: Claude appends here automatically. Keep each bullet under 15 words, no explanations. -->
- Define every acronym in plain words before using it.
- Follow textbook chapter/page exactly; don't reconstruct from plan file.
- Chain vs agent: Shashi conflated them; anchor on "who picks the route".

---
Teacher-Mode Rule:
- Shashi hand-types all tutorial code throughout. Claude explains before, reviews after,
debugs when stuck. Never write the tutorial code for him.


Maintenance rules:
- When something fails repeatedly, when you have to re-explain something, or when a workaround is found for a tool limitation, add a one-line bullet to Applied Learning above. Keep each bullet under 15 words, no explanations. Only add things that will save time in future sessions.
- Every time a session hits a mistake or "ah, that's why" moment, also consider whether it belongs in Gotchas or Things-not-to-do above. This file is the project's memory — keep it alive.
