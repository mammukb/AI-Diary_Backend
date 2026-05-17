"""
ChromaDB helper for face embeddings.
Uses the same PersistentClient as the journal embeddings (chroma_db/).
Collection: face_embeddings
Embedding dimensions: 128 (face_recognition / dlib)
"""
import chromadb

# Reuse the same persistent Chroma DB directory
client = chromadb.PersistentClient(path="chroma_db")

# Get or create the face embeddings collection
face_collection = client.get_or_create_collection(
    name="face_embeddings",
    metadata={"hnsw:space": "cosine"}
)


def add_face(embedding_id: str, embedding: list, metadata: dict):
    """Store a face embedding in ChromaDB."""
    face_collection.add(
        ids=[embedding_id],
        embeddings=[embedding],
        metadatas=[metadata]
    )


def search_face(embedding: list, user_id: int, n_results: int = 1):
    """
    Search for the nearest face embedding for a given user.
    Returns raw ChromaDB query result.
    """
    results = face_collection.query(
        query_embeddings=[embedding],
        n_results=n_results,
        where={"user_id": user_id}
    )
    return results


def delete_face(embedding_id: str):
    """Delete a face embedding from ChromaDB by its ID."""
    try:
        face_collection.delete(ids=[embedding_id])
    except Exception:
        pass  # Ignore if not found
