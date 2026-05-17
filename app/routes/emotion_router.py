from fastapi import APIRouter
from app.database import session
from app.models.journal_entry import JournalEntry
from app.ai.emotion_classifier import analyze_multi_emotion, extract_emotion
from datetime import datetime, date, timedelta
import urllib.request
import json

router = APIRouter()


def _human_date(d: date) -> str:
    """Return date in the format the write page stores: 'Wednesday, March 25'.
    This avoids platform-dependent %-d vs %#d issues."""
    return f"{d.strftime('%A')}, {d.strftime('%B')} {d.day}"


def call_ollama(prompt: str, default: str = "") -> str:
    """Call local Ollama API and return the response text."""
    try:
        payload = json.dumps({
            "model": "llama3.2",
            "prompt": prompt,
            "stream": False
        }).encode("utf-8")
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
            return data.get("response", default).strip()
    except Exception:
        return default


EMOTION_EMOJIS = {
    "joy": "😊",
    "sadness": "😢",
    "anger": "😠",
    "fear": "😨",
    "surprise": "😲",
}


@router.get("/emotions/today/{user_id}")
def get_today_emotions(user_id: int):
    db = session()
    today = date.today()
    today_iso = today.isoformat()       # e.g. "2026-03-25"
    today_human = _human_date(today)    # e.g. "Wednesday, March 25"

    # The write page stores entry_date in human format; support both
    entries = db.query(JournalEntry).filter(
        JournalEntry.user_id == user_id,
    ).filter(
        (JournalEntry.entry_date == today_iso) |
        (JournalEntry.entry_date == today_human)
    ).all()


    if not entries:
        return {
            "has_entries": False,
            "message": "No entries today yet"
        }

    combined_text = " ".join(e.content for e in entries if e.content)

    # Multi-emotion breakdown (percentages)
    emotions = analyze_multi_emotion(combined_text)

    # Dominant emotion
    dominant_emotion = max(emotions, key=lambda e: emotions[e])

    # Generate mood description via Ollama
    ollama_prompt = (
        f"In exactly 2 sentences, describe how someone feeling {dominant_emotion} today "
        f"might be experiencing their day. Be warm, empathetic and simple."
    )
    default_desc = f"You seem to be feeling {dominant_emotion} today. Take it one moment at a time."
    mood_description = call_ollama(ollama_prompt, default=default_desc)

    return {
        "has_entries": True,
        "dominant_emotion": dominant_emotion,
        "mood_description": mood_description,
        "emotions": emotions,
        "total_entries_today": len(entries),
        "analyzed_at": datetime.now().isoformat()
    }


def _get_day_emotion(user_id: int, day: date, db):
    """Fetch entries for a specific day and return dominant emotion data."""
    day_iso = day.isoformat()        # "2026-03-25"
    day_human = _human_date(day)     # "Wednesday, March 25"
    entries = db.query(JournalEntry).filter(
        JournalEntry.user_id == user_id,
    ).filter(
        (JournalEntry.entry_date == day_iso) |
        (JournalEntry.entry_date == day_human)
    ).all()

    if not entries:
        return {
            "date": day_iso,
            "day": day.strftime("%A"),
            "dominant_emotion": None,
            "score": None,
            "has_data": False
        }

    combined = " ".join(e.content for e in entries if e.content)
    emotion_data = extract_emotion(combined)

    return {
        "date": day_iso,
        "day": day.strftime("%A"),
        "dominant_emotion": emotion_data["emotion"],
        "score": emotion_data["score"],
        "has_data": True
    }


@router.get("/emotions/weekly/{user_id}")
def get_weekly_emotions(user_id: int):
    db = session()
    today = date.today()
    # Start from Monday of this week
    week_start = today - timedelta(days=today.weekday())  # Monday
    week_end = week_start + timedelta(days=6)  # Sunday

    daily_moods = []
    for i in range(7):
        day = week_start + timedelta(days=i)
        if day > today:
            # Future days — no data
            daily_moods.append({
                "date": day.isoformat(),
                "day": day.strftime("%A"),
                "dominant_emotion": None,
                "score": None,
                "has_data": False
            })
        else:
            daily_moods.append(_get_day_emotion(user_id, day, db))

    # Weekly summary calculations
    days_with_data = [d for d in daily_moods if d["has_data"]]
    days_with_entries = len(days_with_data)

    if days_with_data:
        # Most frequent emotion
        emotion_counts: dict = {}
        for d in days_with_data:
            em = d["dominant_emotion"]
            if em:
                emotion_counts[em] = emotion_counts.get(em, 0) + 1
        dominant_emotion_week = max(emotion_counts, key=lambda e: emotion_counts[e])

        # Mood pattern: compare first half vs second half scores
        first_half = [d["score"] for d in days_with_data if d["score"] is not None][:3]
        second_half = [d["score"] for d in days_with_data if d["score"] is not None][3:]
        avg_first = sum(first_half) / len(first_half) if first_half else 0
        avg_second = sum(second_half) / len(second_half) if second_half else 0

        if not second_half:
            mood_pattern = "stable"
        elif avg_second > avg_first + 0.05:
            mood_pattern = "improving"
        elif avg_first > avg_second + 0.05:
            mood_pattern = "declining"
        else:
            # Check for alternating pattern
            emotions_list = [d["dominant_emotion"] for d in days_with_data]
            unique_last = len(set(emotions_list[-3:]))
            mood_pattern = "mixed" if unique_last > 2 else "stable"

        # Build mood list for Ollama
        mood_list_str = ", ".join(
            f"{d['day']}: {d['dominant_emotion']}"
            for d in days_with_data
        )
        ollama_prompt = (
            f"Write a 3 sentence gentle weekly mood summary for someone whose emotions "
            f"this week were: {mood_list_str}. Be warm, supportive and encouraging. "
            f"Point out any positive patterns. Use simple language."
        )
        default_summary = (
            f"This week you logged emotions on {days_with_entries} days. "
            f"Your overall mood has been {dominant_emotion_week}. "
            f"Keep writing — every entry helps you understand yourself better."
        )
        summary_text = call_ollama(ollama_prompt, default=default_summary)
    else:
        dominant_emotion_week = None
        mood_pattern = "stable"
        summary_text = "Start writing entries this week to get your mood summary."

    return {
        "week_start": week_start.isoformat(),
        "week_end": week_end.isoformat(),
        "daily_moods": daily_moods,
        "weekly_summary": {
            "dominant_emotion_week": dominant_emotion_week,
            "days_with_entries": days_with_entries,
            "total_days": 7,
            "summary_text": summary_text,
            "mood_pattern": mood_pattern
        }
    }
