import os
from sentence_transformers import SentenceTransformer
import chromadb

# Configure all RAG related variables
DATA_DIR   = os.path.join(os.path.dirname(__file__), "..", "data")
CHROMA_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")

# Load docs from data directory as chunks
def load_docs():
    chunks = []
    chunk_size = 500
    for filename in os.listdir(DATA_DIR): # Assume only txt files in data directory
        with open(os.path.join(DATA_DIR, filename), "r", encoding="utf-8") as f:
            text = f.read()
        for i in range(0, len(text), chunk_size - 100):
            chunk = text[i : i + chunk_size].strip()
            if chunk:
                chunks.append({"text": chunk, "source": filename, "id": f"{filename}_{i}"})
    print(f"Loaded {len(chunks)} chunks from {DATA_DIR}")
    return chunks

# Build DB and embed docs into it
def build():
    docs = load_docs()
    model = SentenceTransformer("all-MiniLM-L6-v2")
    texts = [d["text"] for d in docs]
    embeddings = model.encode(texts, show_progress_bar=True).tolist()

    client = chromadb.PersistentClient(path=CHROMA_DIR)

    # Clear out old embedded collection for testing
    try:
        client.delete_collection("dental_benchmarks")
    except Exception:
        pass

    collection = client.create_collection("dental_benchmarks")
    collection.add(
        ids=[d["id"] for d in docs],
        documents=texts,
        embeddings=embeddings,
        metadatas=[{"source": d["source"]} for d in docs],
    )
    print(f"Done building {len(docs)} chunks")

embedder = SentenceTransformer("all-MiniLM-L6-v2")

def rag(query, k=3): # K results for query
    embedding = embedder.encode(query).tolist()
    results = vector_store.query(
        query_embeddings=[embedding],
        n_results=k,
        include=["documents", "metadatas"],
    )

    chunks = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append(f"[{meta['source']}]\n{doc}")

    return "\n\n---\n\n".join(chunks)

# DOn't rebuild when file is imported
if __name__ == "__main__":
    build()
else:
    vector_store = chromadb.PersistentClient(path=CHROMA_DIR).get_collection("dental_benchmarks")

