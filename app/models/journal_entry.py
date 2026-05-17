from sqlalchemy import ForeignKey
from sqlalchemy  import Integer,String,Column
from app.database  import Base


class JournalEntry(Base):
    __tablename__ = 'journal_entries'

    id = Column(Integer, primary_key=True,autoincrement=True)
    content = Column(String)
    user_id = Column(Integer , ForeignKey('users.id'))
    entry_date = Column(String)
    entry_time = Column(String)
    photo_url = Column(String, nullable=True)
    video_url = Column(String, nullable=True)