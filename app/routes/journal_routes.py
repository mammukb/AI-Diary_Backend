from fastapi import APIRouter, File, UploadFile
from app.models.journal_entry import JournalEntry
from app.models.entry_people import EntryPerson
from app.models.person import Person
from app.database import session
from app.schemas.journal_schema import JournalRequest
from app.ai.embedding_model import add_entry
from app.models.emotion_analysis import Emotion
from app.ai.emotion_classifier import extract_emotion
import os
import shutil
import uuid
import re

router = APIRouter()

@router.post("/upload")
def upload_media(file: UploadFile = File(...)):
    try:
        ext = file.filename.split(".")[-1] if "." in file.filename else ""
        filename = f"{uuid.uuid4()}.{ext}" if ext else str(uuid.uuid4())
        file_path = os.path.join("uploads", filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        return {"url": f"/uploads/{filename}", "success": True}
    except Exception as e:
        return {"success": False, "message": str(e)}

@router.post("/journal")
def create_journal(request: JournalRequest):
    db = session()
    journal = JournalEntry(
        content=request.content,
        user_id=request.user_id,
        entry_date=request.entry_date,
        entry_time = request.entry_time,
        photo_url=request.photo_url,
        video_url=request.video_url
    )
    db.add(journal)
    db.commit()
    db.refresh(journal)
    entryid = journal.id

    emotion_data = extract_emotion(request.content)
    new_emotion = Emotion(
        user_id=request.user_id,
        journal_entry_id=entryid,
        emotion=emotion_data["emotion"],
        score=emotion_data["score"]
    )
    db.add(new_emotion)
    db.commit()

   # add_entry(str(entryid),request.content,{"user_id":request.user_id,"entry_date":request.entry_date})
    add_entry(str(entryid), request.content, {"user_id": str(request.user_id), "entry_date": str(request.entry_date)})
    # Extract @mentions and link to people
    mentions = re.findall(r'@(\w+)', request.content)
    for mention in mentions:
        person = db.query(Person).filter(
            Person.user_id == request.user_id,
            Person.name.ilike(mention)
        ).first()
        if person:
            link = EntryPerson(entry_id=entryid, person_id=person.person_id)
            db.add(link)
    db.commit()

    return {"message": "Journal created successfully",
    "success": True

    }


@router.get("/journal/{user_id}")
def get_user_entries(user_id: int):
    db = session()
    entries = db.query(JournalEntry).filter(JournalEntry.user_id == user_id).all()
    return {"entries": entries}


@router.get("/journal/{user_id}/{entry_date}")
def get_entries_by_date(user_id: int, entry_date: str):
    db = session()
    entries = db.query(JournalEntry).filter(
        JournalEntry.user_id == user_id,
        JournalEntry.entry_date == entry_date
    ).all()
    return {"entries": entries, "date": entry_date}