import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Initialize Chroma client (persistent storage)
client = chromadb.PersistentClient(
    path="chroma_db"
)


# Create or get collection
collection = client.get_or_create_collection(
    name="journal_entries"
)


def add_entry(entry_id, text, metadata):
    """
    Adds a journal entry to Chroma DB
    """

    embedding = model.encode(text).tolist()

    collection.add(
        documents=[text],
        embeddings=[embedding],
        metadatas=[metadata],
        ids=[entry_id]
    )

    print(f"Entry {entry_id} added to Chroma DB")


def delete_entry(entry_id):
    """
    Deletes entry from Chroma DB
    """
    collection.delete(ids=[entry_id])
    print(f"Entry {entry_id} deleted from Chroma DB")
