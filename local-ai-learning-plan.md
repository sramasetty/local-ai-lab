# Local AI Learning Journey — Ollama + Qwen 3 (RAG & Agents)

Structured from: [How to Build Your Own Local AI (freeCodeCamp, Chaitanya Rahalkar)](https://www.freecodecamp.org/news/build-a-local-ai/)
Adapted for: Shashi · macOS 27.0.1 · Apple M4 Pro · 24 GB unified memory · `uv` (no venv/pip) · Claude Code Setup

---

## Where you're starting from

You already finished the file-analysis agent tutorial (OpenAI → Gemini → FreeLLMAPI). You can already: call an LLM from Python, handle file input, build a terminal loop, write effective prompts, and switch providers. That tutorial ended by pointing at RAG — this one *is* the RAG-and-agents next rung, with the big advantage that everything runs locally and free.

**What's new for you in this tutorial:** Ollama, local model selection, embeddings, vector databases (ChromaDB), LangChain/LCEL chains, and tool-calling agents.

---

## Decision 1 — Models for your hardware (M4 Pro, 24 GB)

Apple Silicon shares one memory pool between CPU and GPU, so "24 GB" is effectively your VRAM. Ollama uses Metal GPU acceleration automatically on your Mac — no driver setup. Recommended install: the **Mac app from ollama.com/download** (the tutorial's `curl … install.sh` is aimed at Linux; the app is the standard macOS path).

| Model | Download size | Verdict on 24 GB M4 Pro |
|---|---|---|
| `qwen3:4b` | ~2.6 GB | Fallback — very fast, noticeably weaker reasoning |
| **`qwen3:8b`** | ~5.2 GB | **Main workhorse (tutorial's default). Fast on your machine, plenty of headroom for RAG context** |
| `qwen3:14b` | ~9.3 GB | Step-up — better reasoning and more reliable tool-calling. Fits easily |
| `qwen3:30b-a3b` (MoE) | ~18.6 GB | Capstone option — fits 24 GB, but close other heavy apps (IDE, browser tabs) first. MoE only activates ~3 B params per token, so speed stays good |
| `nomic-embed-text` | ~0.3 GB | Embedding model — required for the RAG stage |

Plan: do Stages 1–6 on `qwen3:8b`. Try `qwen3:14b` at the agent stage (tool-calling reliability improves with size). Pull `qwen3:30b-a3b` only for the capstone if you want the stretch.

---

## Decision 2 — uv instead of venv/pip (the mapping)

Translate every setup command in the tutorial like this:

| Tutorial says | You do | Why |
|---|---|---|
| `python -m venv venv` | `uv init local-ai-lab` (then `uv python pin 3.12`) | `pyproject.toml` replaces manual venv; `uv.lock` replaces `requirements.txt` |
| `source venv/bin/activate` | *(nothing — never activate)* | `uv run` uses the project env automatically |
| `pip install langchain …` | `uv add langchain langchain-community langchain-core langchain-ollama chromadb pypdf python-dotenv tiktoken` | Installs + records in pyproject + locks, atomically |
| `python rag_local.py` | `uv run rag_local.py` | Runs inside the project env without activation |
| `pip install sentence-transformers` | **Skip (initially)** | Pulls in all of PyTorch (~2 GB) for the Option B path we're not taking |
| `pip install "unstructured[pdf]"` | **Skip (initially)** | Heavy dependency chain; `pypdf` is enough for the tutorial's PDFs |

One uv-specific note: Ollama is *not* a Python package — it's a separate macOS app running a server on `localhost:11434`. `uv add` never touches it; the Python code just talks HTTP to it.

---

## Decision 3 — Does your Claude Code Setup make sense here? Yes — with two adjustments

This journey is ideal practice for the setup, because every stage is a real Python project in its own repo:

1. **Stage 0 seeds each project from your template** (`cp -r claude-code-setup/project-template/. local-ai-lab/`). The project `CLAUDE.md` then records exactly what the setup guide says matters: uv commands, model names, `num_ctx` values, gotchas. This is where mistakes become permanent rules instead of repeated pain.
2. **The `/decide` skill earns its keep.** Log each real decision — why 8b, why chunk_size 1000, why num_ctx 8192 — into `decisions/log.md`. At the end you have a written record of *why*, which is the part tutorials never teach.
3. **`/fix-bug` is made for local-LLM quirks.** Tool-calling with local models fails in interesting ways (hallucinated arguments, ignored tools); the reproduce → root-cause → fix loop is exactly right.
4. **Adjustment A:** install ruff so your format-on-edit hook works: `uv tool install ruff` (the hook calls `ruff` from PATH).
5. **Adjustment B — the learning guardrail:** *hand-type the tutorial code yourself throughout* — in every stage, no exceptions — and tell Claude Code (via CLAUDE.md) not to write it for you; its job is explanation, review, and debugging. Put this rule in the project CLAUDE.md so it survives `/clear`.
6. Your global 95%-confidence rule already matches how we work together — nothing to change there.

---

## The Journey

### Stage 0 — Lab setup (~1 session)
- Install Ollama (Mac app). Verify: `ollama --version`.
- `uv init local-ai-lab && cd local-ai-lab && uv python pin 3.12`.
- Seed the Claude Code project template; fill in project CLAUDE.md (stack = uv + Ollama + LangChain; rule: teacher mode, don't write tutorial code for me).
- `uv add langchain langchain-community langchain-core langchain-ollama chromadb pypdf python-dotenv tiktoken`.
- `ollama pull qwen3:8b` and `ollama pull nomic-embed-text`.
- **Checkpoint:** `ollama list` shows both models; `uv run python -c "import langchain_ollama"` succeeds.

### Stage 1 — Meet the model (no code yet) (~1 session)
- `ollama run qwen3:8b`: chat, `/bye`, `/set parameter num_ctx 8192`.
- Concepts: parameters vs weights, quantization (why :8b is ~5 GB not ~16 GB), context windows.
- Try the tutorial's `/think` and `/no_think` soft switches on a reasoning question and compare.
- **Checkpoint:** you can explain in your own words what `num_ctx`, quantization, and thinking mode do — and log the explanation via `/decide`.

### Stage 2 — RAG foundations: load & split (tutorial Steps 1–3) (~1 session)
- Get a PDF into `data/` (the Llama 2 paper via the tutorial's command, or any text-heavy report).
- Hand-type `load_documents()` and `split_documents()`; run them and inspect the chunks.
- Concepts to interrogate: why chunk at all, `chunk_size` vs `chunk_overlap`, what RecursiveCharacterTextSplitter actually splits on.
- Experiment: change chunk_size to 300 and 2000, print the chunks, see the difference.
- **Checkpoint:** you can print chunk 42 of your PDF and say why it starts/ends where it does.

### Stage 3 — Embeddings & the vector store (Steps 4–6) (~1 session)
- `OllamaEmbeddings` with `nomic-embed-text`; Chroma with `persist_directory`.
- Concepts: what an embedding *is* (vector geometry, similarity), why an index beats keyword search, why the embedding model must be identical at index time and query time.
- Experiment: query the raw vector store directly (`vector_store.similarity_search(...)`) and read the retrieved chunks *before* any LLM is involved. This de-mystifies RAG more than anything else in the tutorial.
- **Checkpoint:** given a question, you can predict roughly which chunks will be retrieved, then verify.

### Stage 4 — The RAG chain (Steps 7–8) (~1–2 sessions)
- Assemble the LCEL chain: retriever → prompt → `ChatOllama` → parser. Set `num_ctx=8192` and temperature 0.
- Concepts: LCEL pipe syntax, why num_ctx must fit prompt + retrieved context, why the tutorial's "answer ONLY from context" prompt fights hallucination.
- Experiments: ask a question the document can't answer and watch what happens; drop num_ctx to 2048 and watch it degrade.
- **Checkpoint:** working `rag_local.py`; you can draw the data flow from PDF → chunks → vectors → retrieval → prompt → answer from memory.

### Stage 5 — Agents with LangGraph (agent section, updated for v1.x) (~1–2 sessions)
- Define a `@tool`, use `ChatPromptTemplate` for the system prompt, and `create_agent` from the new LangGraph-based agentic patterns.
- Run on `qwen3:8b`; if tool-calling is flaky, switch to `qwen3:14b`.
- Concepts: Graphs vs. simple loops, why `AgentExecutor` was replaced by stateful nodes, why the docstring is the tool's API contract.
- **Checkpoint:** the agent calls `get_current_datetime` when asked the date and *doesn't* call it when asked for a joke. You can explain the node transition from `agent` to `tools`.

### Stage 6 — Advanced & troubleshooting (final tutorial section) (~1 session)
- `/think` vs `/no_think` via LangChain; num_ctx vs RAM consumption trade-off; what to do when the model doesn't fit.
- Write your hardware findings into project CLAUDE.md — this is exactly the "Applied Learning" habit from your setup guide.
- **Checkpoint:** a personal troubleshooting cheat-sheet in the repo.

### Stage 7 — Capstone (beyond the tutorial; pick one)
1. **Agent + RAG combined** — give the Stage 5 agent a second tool, `search_my_documents(question)`, that runs the Stage 4 retriever. The tutorial's two halves become one system, and it's the architecture real local-AI apps use.
2. **QE-flavored: an eval harness for the RAG system** — a test suite of question/expected-answer pairs with an LLM-as-judge scoring script. Plays directly to your 20 years of QE instincts and is a rare, hireable skill (most people never evaluate their RAG).
3. Both — 1 first, then 2.

---

## Session rhythm

Each stage = one 45–60 minute session with me, in teacher mode (full protocol in the `teacher-mode` skill): I explain the concept — with analogies — before the code, translate any pip/venv command to uv, and you hand-type and run everything yourself. No quizzing; bring doubts after you've performed the steps. Between sessions, the project repo + CLAUDE.md + decisions log carries the state, so we can `/clear` freely.
