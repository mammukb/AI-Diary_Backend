import os
import json
import urllib.request
import random
from fastapi import APIRouter
from app.database import session
from app.models.emotion_analysis import Emotion
from datetime import datetime

router = APIRouter()

# Static Mapping since there are no free online APIs for specific Workouts/Movies per emotion natively.
SUGGESTIONS_DB_FALLBACK = {
    "Happy": {
        "movie": ["La La Land", "The Secret Life of Walter Mitty", "Paddington 2"],
        "workout": ["High-Intensity Interval Training (HIIT)", "Dance workout", "Outdoor running"]
    },
    "Sad": {
        "movie": ["Inside Out", "Spirited Away", "Good Will Hunting"],
        "workout": ["Gentle Yoga", "Mindful stretching", "Slow nature walk"]
    },
    "Neutral": {
        "movie": ["Inception", "The Grand Budapest Hotel", "Arrival"],
        "workout": ["Moderate jogging", "Cycling", "Core strength training"]
    }
}

def get_online_suggestions(emotion: str):
    """
    Fetches suggestions using free public REST online APIs without needing API Keys.
    """
    # 1. Fetch random Thought using Free Online Quote API
    thought = ""
    try:
        req = urllib.request.Request("https://dummyjson.com/quotes/random", headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode())
            author = data.get("author", "Unknown")
            quote = data.get("quote", "Balance is key to life.")
            thought = f'"{quote}" - {author}'
    except Exception:
        thought = "Take a moment to breathe and reflect."

    # 2. Fetch random Activity using Free Online Bored API mirror
    activity = ""
    try:
        req = urllib.request.Request("https://bored-api.appbrewery.com/random", headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode())
            activity = data.get("activity", "Go for a walk outside.")
    except Exception:
        activity = "Listen to an inspiring podcast or read a book."
            
    # 3. Movies / Workouts (Randomized by Emotion from local dictionary)
    mapped_emotion = emotion if emotion in SUGGESTIONS_DB_FALLBACK else "Neutral"
    movie = random.choice(SUGGESTIONS_DB_FALLBACK[mapped_emotion]["movie"])
    workout = random.choice(SUGGESTIONS_DB_FALLBACK[mapped_emotion]["workout"])
    
    return {
        "movie": movie,
        "activity": activity,
        "thought": thought,
        "workout": workout
    }

@router.get("/suggestions/{user_id}")
def get_daily_suggestions(user_id: int):
    db = session()
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    
    latest_emotion = db.query(Emotion).filter(
        Emotion.user_id == user_id,
        Emotion.created_at >= today_start
    ).order_by(Emotion.created_at.desc()).first()
    
    emotion_key = latest_emotion.emotion if latest_emotion else "Neutral"
    
    # Generate suggestions via online external public APIs
    suggestions = get_online_suggestions(emotion_key)
        
    return {
        "emotion": emotion_key,
        "suggestions": suggestions
    }
