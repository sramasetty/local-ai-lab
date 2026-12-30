# Decision Log

## 2026-12-27 — Primary Local Model Selection (`qwen3:8b`)
- **Decision:** Use `qwen3:8b` as the primary workhorse model and `nomic-embed-text` for embeddings.
- **Reasoning:** 8B parameters with 4-bit quantization (~5.2 GB download) provide strong reasoning at fast generation speeds on the Apple M4 Pro (24 GB unified memory), leaving ample headroom for `num_ctx=8192` context windows and ChromaDB. `qwen3:4b` is too weak for reliable RAG, while `14b`/`30b` are reserved for later agent and capstone stages.
- **Context:** Stage 1 Checkpoint model selection for the local AI lab.
