# rag_local.py
import os
from dotenv import load_dotenv
from langchain_core.documents import Document
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# Load environment variables (useful later for API keys)
load_dotenv()
DATA_PATH = "data/"
PDF_FILENAME = "llama2.pdf"

def load_documents():
    pdf_path = os.path.join(DATA_PATH, PDF_FILENAME)
    reader = PdfReader(pdf_path)
    documents = [
        Document(
            page_content=page.extract_text() or "",
            metadata={"source": pdf_path, "page": idx}
        )
        for idx, page in enumerate(reader.pages)
    ]
    print(f"Loaded {len(documents)} page(s) from {pdf_path}")
    return documents

# from langchain_community.document_loaders import PyPDFLoader
# def load_documents_old():
#     """Loads PDF document pages from the specified file path."""
#     pdf_path = os.path.join(DATA_PATH, PDF_FILENAME)
#     # 1. Initializ the loader
#     loader = PyPDFLoader(pdf_path)
#     #2. Load the document content (returns a list of pages)
#     documents = loader.load()
#     print(f"Loaded {len(documents)} page(s) from {pdf_path}")
#     return documents

def split_documents(documents):
    """Splits documents into smaller overlapping chunks."""
    # Recursive splitter tries to split by paragraph -> sentence -> word -> character
    text_spiltter = RecursiveCharacterTextSplitter(
        chunk_size = 1000,      # Maximum 1000 characters per chunk
        chunk_overlap = 200,    # 200 character overlap preserves context at split points
        length_function = len,
    )
    all_spilts = text_spiltter.split_documents(documents)
    print(f"Split into {len(all_spilts)} chunks")
    return all_spilts


CHROMA_PATH = "chroma_db"
def get_embedding_function(model_name="nomic-embed-text"):
    """Inittializes the Ollama embedding function."""
    return OllamaEmbeddings(model=model_name)

def index_documents(chunks, embedding_function):
    """Indexes document chunks into ChromaDB."""
    print(f"Indexing {len(chunks)} chunks info {CHROMA_PATH}...")
    # Chroma.from_documents creates the index AND persists in
    # Create and persists the vector store
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_function,
        persist_directory=CHROMA_PATH,
        batch_size=32,  # shortcut: Ollama server dies on 343-chunk single batch; upgrade if API changes
    )
    print(F"Indexing complete")
    return vector_store


def create_rag_chain(vector_store, llm_model_name="qwen3:8b", context_window=8192):
    """Create the RAG chain using LangChain Expression Language(LCEL)."""
    # 1. Initialize the LLM
    llm = ChatOllama(
        model=llm_model_name,
        temperature=0,              # Factual answers require determinism
        num_ctx = context_window,   # Set explicitly for predicatble context
    )

    # 2. Define the retriever
    retriever = vector_store.as_retriever(
        search_type = "similarity",
        search_kwargs = {"k": 3},
    )

    # 3. Define the prompt
    template = """Answer the question based ONLY on the following context:
    {context}
    Question: {question}
    """
    prompt = ChatPromptTemplate.from_template(template)

    # 4. Assemble the LCEL chain
    # The pipe '|' operator composes the chain stages
    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return rag_chain

if __name__=="__main__":
    # --- Setup ---
    docs = load_documents()
    chunks = split_documents(docs)
    ef = get_embedding_function()

    # Only index if not already done; otherwise load
    if not os.path.exists(CHROMA_PATH):
        vs = index_documents(chunks, ef)
    else:
        vs = Chroma(persist_directory=CHROMA_PATH, embedding_function=ef)
    
    # --- Chain ---
    rag_chain = create_rag_chain(vs)
    
    # --- Query ---
    question = "What is the main topic of the document?"
    print(f"\nQuestion: {question}")
    
    response = rag_chain.invoke(question)
    print("\nResponse:", response)