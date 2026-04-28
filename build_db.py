import os
import chromadb
from sentence_transformers import SentenceTransformer

embed_model = SentenceTransformer('all-MiniLM-L6-v2')
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="horses")

DATA_DIR = "data"

def chunk_text(text, max_words=150, overlap=30):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += max_words - overlap
    return chunks

def build_database():
    try:
        existing = collection.get()
        if existing['ids']:
            collection.delete(ids=existing['ids'])
    except Exception:
        pass

    doc_id = 0
    for filename in os.listdir(DATA_DIR):
        if filename.endswith(".txt") or filename.endswith(".md"):
            with open(os.path.join(DATA_DIR, filename), "r", encoding="utf-8") as f:
                text = f.read()
            chunks = chunk_text(text)
            for chunk in chunks:
                embedding = embed_model.encode([chunk]).tolist()
                collection.add(
                    embeddings=embedding,
                    documents=[chunk],
                    ids=[f"doc_{doc_id}"]
                )
                doc_id += 1
    print(f"База знань оновлена. Додано {doc_id} чанків.")

if __name__ == "__main__":
    build_database()