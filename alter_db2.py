from app.database import Base, engine
from app.models.emotion_analysis import Emotion
from app.models.journal_entry import JournalEntry
# Assume user model is already imported if journal_entry imports it, or we import explicit
import app.models.user

Base.metadata.create_all(bind=engine)
print("done")
