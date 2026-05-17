# from .embedding_model import collection
# from sentence_transformers import SentenceTransformer

# model = SentenceTransformer("all-MiniLM-L6-v2")


# def retrieve_similar(query, top_k=3, userid=None):
#     """
#     Retrieves top_k similar journal entries
#     """

#     query_embedding = model.encode(query).tolist()
    
#     where_clause = {"user_id": userid} if userid is not None else None

#     results = collection.query(
#         query_embeddings=[query_embedding],
#         n_results=top_k,
#         where=where_clause
#     )

#     documents = results.get("documents", [[]])
#     metadatas = results.get("metadatas", [[]])
#     ids = results.get("ids", [[]])
#     distances = results.get("distances", [[]])

#     return {
#         "documents": documents[0] if documents else [],
#         "metadatas": metadatas[0] if metadatas else [],
#         "ids": ids[0] if ids else [],
#         "distances": distances[0] if distances else []
#     }



#claude code 
from .embedding_model import collection
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")


def retrieve_similar(query, top_k=3, userid=None):
    query_embedding = model.encode(query).tolist()

    where_clause = {"user_id": str(userid)} if userid is not None else None

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=where_clause,
        include=["documents", "metadatas", "distances"]
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    ids       = results.get("ids",       [[]])[0]
    distances = results.get("distances", [[]])[0]

    return {
        "documents": documents,
        "metadatas": metadatas,
        "ids":       ids,
        "distances": distances,
    }