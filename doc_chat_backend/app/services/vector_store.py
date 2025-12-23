from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from app.core.config import settings
import os

# 1. Setup the Embedding Function (The Brain)
embedding_function = OllamaEmbeddings(
    model=settings.EMBEDDING_MODEL,
    base_url=settings.OLLAMA_BASE_URL
)
# 2. Setup the Vector Database (The Memory)
# We save it to a folder called "chroma_db" so it persists after restart
PERSIST_DIRECTORY = "./chroma_db"

def get_vector_store():
    """
    Returns the ChromaDB instance connected to our local storage.
    """
    vector_store = Chroma(
        collection_name="doc_chat_collection",
        embedding_function=embedding_function,
        persist_directory=PERSIST_DIRECTORY
    )
    return vector_store

async def add_chunks_to_vector_store(chunks: list[str], metadata: list[dict]):
    """
    Takes text chunks and saves them as vectors.
    """
    vector_store = get_vector_store()
    
    # Chroma handles the embedding logic automatically for us!
    vector_store.add_texts(texts=chunks, metadatas=metadata)
    
    return True


def query_vector_store(query_text: str, k: int = 5, filter_source: str = None):
    """
    Searches the vector DB. If filter_source is provided, it only looks 
    at chunks from that specific file.
    """
    vector_store = get_vector_store()
    
    # Prepare the filter dictionary for ChromaDB
    # "where" argument acts like a SQL WHERE clause
    search_kwargs = {"k": k}
    if filter_source:
        search_kwargs["filter"] = {"source": filter_source}
        
    results = vector_store.similarity_search(query_text, **search_kwargs)
    
    return results

def list_unique_files():
    """
    Scans the database to find all unique filenames uploaded.
    """
    vector_store = get_vector_store()
    
    # Get all metadata to find unique sources
    # Note: In a production DB (Postgres), we would just query a 'Files' table. 
    # Here, we scan the vector metadata.
    data = vector_store._collection.get(include=["metadatas"])
    
    # Extract unique filenames using a set
    unique_files = set()
    for meta in data["metadatas"]:
        if "source" in meta:
            unique_files.add(meta["source"])
            
    return list(unique_files)


def inspect_collection():
    """
    Returns the first 10 documents and metadata from the database
    so we can verify what is stored.
    """
    vector_store = get_vector_store()
    
    # We access the underlying collection object directly to "peek" inside
    # .get() returns a dictionary with ids, embeddings, metadatas, documents
    data = vector_store._collection.get(include=["documents", "metadatas"], limit=10)
    
    return {
        "total_documents": len(data["ids"]), # This only counts what we fetched (limit 10)
        "documents": [
            {
                "id": data["ids"][i],
                "source": data["metadatas"][i].get("source", "Unknown"),
                "content_preview": data["documents"][i][:100] + "..." # First 100 chars
            }
            for i in range(len(data["ids"]))
        ]
    }

def delete_from_vector_store(filename: str):
    """
    Deletes all vectors associated with a specific filename.
    """
    vector_store = get_vector_store()
    
    # We use the underlying collection's delete method with a 'where' filter
    try:
        vector_store._collection.delete(where={"source": filename})
        return True
    except Exception as e:
        print(f"Error deleting from vector store: {e}")
        return False