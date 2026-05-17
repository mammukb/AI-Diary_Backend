from sqlalchemy import Column, Integer, ForeignKey
from app.database import Base


class EntryPerson(Base):
    __tablename__ = "entry_people"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("journal_entries.id"), nullable=False)
    person_id = Column(Integer, ForeignKey("people.person_id"), nullable=False)
