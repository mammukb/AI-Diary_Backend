from app.ai.embedding_model import add_entry
from app.ai.retriever import retrieve_similar
from fastapi import FastAPI
from app.routes.chat_routes import router as chat_router
from app.routes.auth_routes import router as auth_router
from app.routes.journal_routes import router as journal_router
from app.routes.report_routes import router as report_router
from app.routes.suggestion_routes import router as suggestion_router
from app.routes.people_router import router as people_router
from app.routes.emotion_router import router as emotion_router
from app.routes.users_router import router as users_router
from app.models import entry_people  # noqa: F401 — registers entry_people table with Base
from app.database import Base, engine
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

Base.metadata.create_all(bind=engine)

os.makedirs("uploads", exist_ok=True)
os.makedirs("static/people_photos", exist_ok=True)
os.makedirs("static/audio", exist_ok=True)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(journal_router)
app.include_router(report_router)
app.include_router(suggestion_router)
app.include_router(people_router)
app.include_router(emotion_router)
app.include_router(users_router)