from fastapi import APIRouter
from app.database import session
from app.models.emotion_analysis import Emotion
from datetime import datetime, timedelta
from fastapi.responses import StreamingResponse
import io
import csv

router = APIRouter()

@router.get("/report/weekly-emotions/{user_id}")
def get_weekly_emotions(user_id: int):
    db = session()
    seven_days_ago = (datetime.now() - timedelta(days=7)).isoformat()
    emotions = db.query(Emotion).filter(
        Emotion.user_id == user_id,
        Emotion.created_at >= seven_days_ago
    ).order_by(Emotion.created_at).all()
    
    return {"emotions": [
        {"emotion": e.emotion, "score": e.score, "date": e.created_at} 
        for e in emotions
    ]}

@router.get("/report/download/{user_id}")
def download_weekly_report(user_id: int):
    db = session()
    seven_days_ago = (datetime.now() - timedelta(days=7)).isoformat()
    emotions = db.query(Emotion).filter(
        Emotion.user_id == user_id,
        Emotion.created_at >= seven_days_ago
    ).order_by(Emotion.created_at).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Emotion", "Sentiment Score"])
    
    for e in emotions:
        writer.writerow([e.created_at, e.emotion, e.score])
        
    output.seek(0)
    
    headers = {
        'Content-Disposition': f'attachment; filename="weekly_report_{user_id}.csv"'
    }
    
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers=headers)
