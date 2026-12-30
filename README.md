# Build Your Own Local AI

Ollama + Qwen 3 — RAG and AI Agents on Your Mac.

A learning lab that runs a complete local AI stack on Apple Silicon: private
document question-answering (RAG) and tool-calling agents, with zero API keys,
zero billing, and everything on-device.

Based on the [freeCodeCamp tutorial](https://www.freecodecamp.org/news/build-a-local-ai/)
by Chaitanya Rahalkar, refreshed for December 2026 (LangChain 1.x, uv, MLX,
M4 Pro). Full source material: `local-ai-textbook.pdf`; personal roadmap:
`local-ai-learning-plan.md`.

## What's built here

| File | What it does |
|---|---|
| `rag_local.py` | RAG pipeline: load PDF → split chunks → embed via Ollama → store in ChromaDB → LCEL chain answers from context only |
| `explore_retrieval.py` | Raw retrieval inspector — see the exact chunks a query returns before any LLM touches them |
| `agent_local.py` | LangGraph agent (`create_agent`) with two tools: `get_current_datetime` and `search_my_documents` (wraps the RAG chain) |
| `decisions/log.md` | Architecture decision log (via the `/decide` skill) |

The capstone merges both halves: the agent decides *when* to search the
document and *when* to check the date, then composes one answer.

## Stack

- **Python 3.12** via `uv` — no venv, no pip, no requirements.txt
- **Ollama 0.40.x** — local model server on `localhost:11434`
- **Models:** `qwen3:8b` (reasoning), `nomic-embed-text` (embeddings)
- **LangChain 1.7.x** — `langchain-ollama`, `langchain-chroma`, `langchain-text-splitters`
- **ChromaDB** — persistent local vector store (`chroma_db/`, git-ignored)

## Setup

```bash
# 1. Ollama: install the Mac app from ollama.com/download, then:
ollama pull qwen3:8b
ollama pull nomic-embed-text

# 2. Python dependencies (from this directory):
uv sync

# 3. Test PDF (git-ignored; re-download anytime):
mkdir -p data
curl -L -o data/llama2.pdf "https://arxiv.org/pdf/2307.09288.pdf"

# 4. Verify:
uv run python -c "import langchain_ollama, langchain_chroma; print('Environment verified!')"
```

## Run

```bash
uv run rag_local.py            # full RAG pipeline + one question
uv run explore_retrieval.py    # inspect raw retrieval results
uv run agent_local.py          # agent with date + document tools
```

First run indexes 343 chunks (~1–2 min). Later runs reuse `chroma_db/`.

## Lessons learned (the hard parts)

1. **Retrieval caps answer quality.** The LLM only ever sees the chunks it is
   given — a wrong answer is usually a wrong retrieval, not a wrong model.
2. **Global questions defeat vector search.** "What is the main topic?" matches
   local meaning, so it retrieves whatever *mentions* documents/datasets.
3. **Batch your embeddings.** One 343-chunk request kills the Ollama server;
   `batch_size=32` in `Chroma.from_documents` fixes it.
4. **Stale indexes lie.** Change `chunk_size` and delete `chroma_db/`, or you
   silently query old vectors.
5. **`num_ctx` truncation eats instructions.** Overflow cuts the *start* of the
   prompt — the "answer ONLY from context" header — and Qwen 3 thinking tokens
   count against the window.
6. **Tool docstrings are API contracts.** The model picks tools from the name
   and prose alone; `format: str` on a search tool invites wrong arguments.
7. **LangChain 1.x moved.** `AgentExecutor`/`create_tool_calling_agent` →
   `create_agent` (LangGraph); `tool` lives in `langchain.tools`, not
   `langchain.agents`; LangChain Hub prompts → inline `ChatPromptTemplate`.

## Next steps

### 1. Fix the publication-date retrieval gap
The agent answered "publication date not in context" — retrieval missed it.
- Run `explore_retrieval.py` with query `"When was Llama 2 released?"` and read
  the top-3 chunks. Check whether the arXiv date survives `pypdf` extraction at
  all (open the chunk containing page 1's header).
- If the date is in a chunk but not retrieved: tune `k` (3 → 5) in
  `create_rag_chain`, or try `search_type="mmr"` (maximal marginal relevance —
  diversifies results instead of returning 3 near-duplicates).
- If the date never made it into any chunk: the PDF header was dropped in
  extraction — add it as document metadata at load time in `load_documents()`.

### 2. Model comparison: qwen3:8b vs 14b
- `ollama pull qwen3:14b`, then change the model in `agent_local.py` (and in
  `create_rag_chain`'s default).
- Run the same 4 test inputs (date, joke, restaurant, capstone question).
- Score: did it call *both* tools for the combined question? Correct arguments?
  Fewer empty/looping calls? Log the verdict with `/decide`.

### 3. QE eval harness (LLM-as-judge)
Turn the RAG system into a measured system — the rarest local-AI skill.
- `eval/questions.yaml` (or .json): 15–20 pairs of
  `{question, expected_answer_points}` drawn from the paper.
- `eval/run_eval.py`: for each question, call `rag_chain.invoke()`, store the
  answer.
- Judge step: a second prompt to `qwen3:8b` scores each pair 0–2:
  "Given the question and expected points, does the answer agree? 0=wrong,
  1=partial, 2=correct. Reply with just the number." (Judge model must differ
  from generation settings — keep temperature 0.)
- Report: mean score per run. Re-run after every change (chunk size, k, model)
  — now tuning is evidence, not vibes.
- Stretch: track retrieval quality separately — does the expected page appear
  in top-3? (You have page metadata for exactly this.)

### 4. Multi-document RAG
- Drop more PDFs into `data/`, load them all in `load_documents()`.
- Filter retrieval per document via metadata (`source`) — Chroma supports
  `similarity_search(..., filter={"source": ...})`.
- New question type: "compare X and Y across these papers".

### 5. Streaming + chat loop
- Wrap the chain in a terminal `while True` input loop (you built this in the
  previous project).
- `rag_chain.stream(question)` prints tokens as generated — local models feel
  dramatically faster token-by-token.
- Add conversation history to the prompt template so follow-ups work.

## Project rules

This repo follows Teacher-Mode: see `CLAUDE.md`. Code is hand-typed from the
textbook; Claude explains, reviews, and debugs — never writes tutorial code.
