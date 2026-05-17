from fastapi import APIRouter
from pydantic import BaseModel
from app.ai.rag_engine import generate_response

router = APIRouter()

class ChatRequest(BaseModel):
    question: str
    userid: int


@router.post("/chat")
def chat_with_ai(request: ChatRequest):

    answer = generate_response(request.question, request.userid)

    return {
        "question": request.question,
        "answer": answer
    }
