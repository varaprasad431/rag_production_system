from prefect import flow, task
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
import chromadb
import requests

@task(name="load-documents", retries=2)
def load_documents(source_path: str):
    """Load PDFs or text files from a folder."""
    loader = DirectoryLoader(source_path, glob="**/*.pdf", 
                             loader_cls=PyPDFLoader)
    docs = loader.load()
    print(f"Loaded {len(docs)} documents")
    return docs

@task(name="chunk-documents")
def chunk_documents(docs, chunk_size: int = 500, overlap: int = 50):
    """Split documents into overlapping chunks.
    
    Why overlap? So that context at chunk boundaries isn't lost.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap
    )
    chunks = splitter.split_documents(docs)
    print(f"Created {len(chunks)} chunks")
    return chunks

@task(name="embed-and-store")
def embed_and_store(chunks, collection_name: str = "rag_docs"):
    """Generate embeddings using Ollama and store in ChromaDB."""
    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection(collection_name)
    
    for i, chunk in enumerate(chunks):
        # Get embedding from Ollama's nomic-embed-text model
        resp = requests.post(
            "http://localhost:11434/api/embeddings",
            json={"model": "nomic-embed-text", "prompt": chunk.page_content}
        )
        embedding = resp.json()["embedding"]
        
        collection.add(
            documents=[chunk.page_content],
            embeddings=[embedding],
            ids=[f"chunk_{i}"],
            metadatas=[{"source": chunk.metadata.get("source", "unknown")}]
        )
    
    print(f"Stored {len(chunks)} embeddings in ChromaDB")
    return len(chunks)

@flow(name="rag-ingestion-pipeline")
def ingest_pipeline(source_path: str = "./docs"):
    """Master flow: runs all tasks in order, tracks dependencies."""
    docs = load_documents(source_path)
    chunks = chunk_documents(docs)
    count = embed_and_store(chunks)
    return count

if __name__ == "__main__":
    ingest_pipeline(source_path="./my_documents")