from sqlalchemy import Column, Integer, String, Float, ForeignKey
from app.database import Base
from datetime import datetime

class Emotion(Base):
    __tablename__ = 'emotions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    journal_entry_id = Column(Integer, ForeignKey('journal_entries.id'))
    emotion = Column(String)
    score = Column(Float)
    created_at = Column(String, default=lambda: datetime.now().isoformat())
