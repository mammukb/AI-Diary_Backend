import os
import tempfile
import face_recognition
from PIL import Image

from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from fastapi.responses import JSONResponse

from app.database import session
from app.models.person import Person
from app.models.entry_people import EntryPerson
from app.ai.face_store import add_face, search_face, delete_face

router = APIRouter(prefix="/people", tags=["people"])

PHOTOS_BASE = "static/people_photos"
os.makedirs(PHOTOS_BASE, exist_ok=True)


# ─── Utils ─────────────────────────────────────────────────────────────────

def extract_embedding_from_file(file_path: str) -> list:
    """128-dim face embedding via face_recognition. Raises HTTPException if no face."""
    image = face_recognition.load_image_file(file_path)
    encodings = face_recognition.face_encodings(image)
    if not encodings:
        raise HTTPException(
            status_code=400,
            detail="No face found in photo. Please try again with a clearer photo."
        )
    return encodings[0].tolist()


def save_photo(upload: UploadFile, user_id: int, person_id: int) -> str:
    """Save uploaded photo to static/people_photos/{user_id}/{person_id}.jpg"""
    user_dir = os.path.join(PHOTOS_BASE, str(user_id))
    os.makedirs(user_dir, exist_ok=True)
    file_path = os.path.join(user_dir, f"{person_id}.jpg")
    image = Image.open(upload.file).convert("RGB")
    image.save(file_path, "JPEG")
    return f"/static/people_photos/{user_id}/{person_id}.jpg"


# ─── Endpoint 1: Register ──────────────────────────────────────────────────

@router.post("/register")
async def register_person(
    photo: UploadFile = File(...),
    name: str = Form(...),
    relationship: str = Form(...),
    user_id: int = Form(...),
    notes: str = Form(None),
):
    db = session()
    try:
        new_person = Person(
            user_id=user_id,
            name=name,
            relationship=relationship,
            notes=notes,
        )
        db.add(new_person)
        db.commit()
        db.refresh(new_person)
        person_id = new_person.person_id

        try:
            photo_url = save_photo(photo, user_id, person_id)
            photo_file_path = photo_url.lstrip("/").replace("/", os.sep)
            embedding = extract_embedding_from_file(photo_file_path)

            embedding_id = str(person_id)
            add_face(
                embedding_id=embedding_id,
                embedding=embedding,
                metadata={
                    "person_id": person_id,
                    "user_id": user_id,
                    "name": name,
                    "relationship": relationship,
                },
            )

            new_person.photo_url = photo_url
            new_person.face_embedding_id = embedding_id
            db.commit()

        except HTTPException:
            db.delete(new_person)
            db.commit()
            raise
        except Exception as e:
            db.delete(new_person)
            db.commit()
            raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

        return {
            "success": True,
            "person_id": person_id,
            "message": f"{name} has been registered successfully.",
        }
    finally:
        db.close()


# ─── Endpoint 2: Recognize ─────────────────────────────────────────────────

@router.post("/recognize")
async def recognize_person(
    photo: UploadFile = File(...),
    user_id: int = Form(...),
):
    # Save uploaded photo to a temp file
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        tmp_path = tmp.name
        image = Image.open(photo.file).convert("RGB")
        image.save(tmp_path, "JPEG")

    try:
        # Extract face embedding
        try:
            embedding = extract_embedding_from_file(tmp_path)
        except HTTPException:
            return JSONResponse({"recognized": False, "message": "No face detected. Please try again."})

        # Query ChromaDB
        results = search_face(embedding=embedding, user_id=user_id, n_results=1)

        ids = results.get("ids", [[]])[0]
        distances = results.get("distances", [[]])[0]

        if not ids or not distances:
            return JSONResponse({"recognized": False, "message": "This person is not registered yet."})

        distance = distances[0]

        if distance > 0.6:
            return JSONResponse({"recognized": False, "message": "This person is not registered yet."})

        matched_person_id = int(ids[0])

    finally:
        os.unlink(tmp_path)

    # DB query in its own try/finally so connection is always closed
    db = session()
    try:
        person = db.query(Person).filter(Person.person_id == matched_person_id).first()

        if not person:
            return JSONResponse({"recognized": False, "message": "This person is not registered yet."})

        return {
            "recognized": True,
            "person_id": person.person_id,
            "name": person.name,
            "relationship": person.relationship,
            "photo_url": person.photo_url,
            "notes": person.notes,
            "registered_since": person.created_at.strftime("%B %d, %Y") if person.created_at else None,
        }
    finally:
        db.close()


# ─── Endpoint 5: Search (for @ mention) ────────────────────────────────────

@router.get("/search/{user_id}")
def search_people(user_id: int, query: str = ""):
    """Search people by name for @ mention dropdown in diary entries."""
    db = session()
    try:
        q = db.query(Person).filter(Person.user_id == user_id)
        if query:
            q = q.filter(Person.name.ilike(f"%{query}%"))
        people = q.limit(5).all()
        return [
            {
                "person_id": p.person_id,
                "name": p.name,
                "relationship": p.relationship,
                "photo_url": p.photo_url,
            }
            for p in people
        ]
    finally:
        db.close()


# ─── Endpoint 3: List ──────────────────────────────────────────────────────

@router.get("/list/{user_id}")
def list_people(user_id: int):
    db = session()
    try:
        people = db.query(Person).filter(Person.user_id == user_id).all()
        return [
            {
                "person_id": p.person_id,
                "name": p.name,
                "relationship": p.relationship,
                "photo_url": p.photo_url,
                "notes": p.notes,
                "created_at": p.created_at.strftime("%Y-%m-%d") if p.created_at else None,
            }
            for p in people
        ]
    finally:
        db.close()


# ─── Endpoint 4: Delete ────────────────────────────────────────────────────

@router.delete("/{person_id}")
def delete_person(person_id: int):
    db = session()
    try:
        person = db.query(Person).filter(Person.person_id == person_id).first()

        if not person:
            raise HTTPException(status_code=404, detail="Person not found.")

        if person.face_embedding_id:
            delete_face(person.face_embedding_id)

        if person.photo_url:
            file_path = person.photo_url.lstrip("/").replace("/", os.sep)
            if os.path.exists(file_path):
                os.remove(file_path)

        # Delete from EntryPerson references
        db.query(EntryPerson).filter(EntryPerson.person_id == person_id).delete()

        db.delete(person)
        db.commit()
        return {"success": True, "message": f"{person.name} has been removed."}
    finally:
        db.close()
