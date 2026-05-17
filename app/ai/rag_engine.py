# import ollama
# from app.ai.retriever import retrieve_similar


# def build_prompt(context_entries, user_query):

#     if context_entries:
#         context_text = "\n".join(
#             f"{i+1}. {entry}" for i, entry in enumerate(context_entries)
#         )
#     else:
#         context_text = "No relevant past entries found."

#     prompt = f"""
# You are a supportive AI personal reflection companion.

# If the past entries are clearly relevant to the user's question, use them.
# If they are unrelated, ignore them completely.

# User's Past Entries:
# {context_text}

# User Question:
# {user_query}

# Respond empathetically and concisely.
# Do not provide medical diagnosis.
# """

#     return prompt





# def generate_response(user_query, userid):

#     retrieved = retrieve_similar(user_query, top_k=3, userid=userid)

#     documents = retrieved.get("documents", [])
#     distances = retrieved.get("distances", [])

#     print("Retrieved documents:", documents)
#     print("Retrieved distances:", distances)

#     valid_documents = []
#     if documents and distances:
#         for doc, dist in zip(documents, distances):
#             if dist <= 1.2:  # Similarity threshold (L2 distance)
#                 valid_documents.append(doc)
#     else:
#         valid_documents = documents

#     prompt = build_prompt(valid_documents, user_query)
#     print("Generated prompt:\n", prompt)

#     response = ollama.chat(
#     model="phi",
#     messages=[

#         {
#             "role": "user",
#             "content": prompt
#         }
#     ]
# )

#     return response["message"]["content"]



#cluade code 

import ollama
from app.ai.retriever import retrieve_similar
from datetime import date

SMALLTALK = {
    "hi", "hello", "hey", "hlo", "hii", "sup", "yo",
    "good morning", "good night", "good evening", "bye", "goodbye", "thanks", "thank you"
}

def is_smalltalk(query: str) -> bool:
    return query.strip().lower() in SMALLTALK


def smalltalk_response(query: str) -> str:
    q = query.strip().lower()
    if q in {"hi", "hello", "hey", "hlo", "hii", "hiya"}:
        return "Hey! How are you feeling today? 😊"
    if q in {"good morning"}:
        return "Good morning! Hope you're starting the day well 🌅"
    if q in {"good night"}:
        return "Good night! Rest well 🌙"
    if q in {"bye", "goodbye"}:
        return "Take care! I'm here whenever you need to talk 💙"
    if q in {"thanks", "thank you"}:
        return "Anytime! Always here for you 😊"
    return "Hey there! What's on your mind?"


def build_prompt(entries_with_meta, user_query, today: str):
    if entries_with_meta:
        context_lines = [
            f"{i+1}. [{meta.get('entry_date', 'unknown')}] {doc}"
            for i, (doc, meta) in enumerate(entries_with_meta)
        ]
        context_text = "\n".join(context_lines)
    else:
        context_text = "No relevant past entries found."

    return f"""
You are a warm, empathetic personal diary companion who knows this person deeply.

Today's date is {today}.

Relevant journal entries:
{context_text}

User's message:
{user_query}

Guidelines:
- Use the entry dates to reason about when things happened relative to today.
- Speak like a close friend who has read their diary — personal and warm, not clinical.
- If no relevant entries exist, respond supportively based on the question alone.
- Keep response under 5 sentences. No bullet points. No medical advice.
"""


def generate_response(user_query, userid):
    # Short-circuit for small talk — no RAG, no Ollama
    if is_smalltalk(user_query):
        return smalltalk_response(user_query)

    today = date.today().isoformat()

    retrieved = retrieve_similar(user_query, top_k=3, userid=userid)

    documents = retrieved.get("documents", [])
    metadatas = retrieved.get("metadatas", [])
    distances = retrieved.get("distances", [])

    for doc, dist in zip(documents, distances):
        print(f"DEBUG: Distance for '{doc[:30]}...' is {dist}")

    valid_entries = [
        (doc, meta)
        for doc, meta, dist in zip(documents, metadatas, distances)
        if dist <= 1.6
    ]

    prompt = build_prompt(valid_entries, user_query, today=today)
    print(prompt)

    response = ollama.chat(
        model="phi",
        messages=[{"role": "user", "content": prompt}]
    )

    return response["message"]["content"]