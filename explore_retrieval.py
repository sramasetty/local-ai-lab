# explore_retrieval.py
from rag_local import get_embedding_function, load_documents, split_documents, index_documents
docs = load_documents()
chunks = split_documents(docs)
ef = get_embedding_function()
vs = index_documents(chunks, ef)

# Query the database
query = "What is reinforcement learning from human feedback?"
results = vs.similarity_search(query, k=3)
for i, doc in enumerate(results, 1):
    print(f"--- result {i} (page {doc.metadata.get('page')}) ---")
    print(doc.page_content[:300], "...\n")