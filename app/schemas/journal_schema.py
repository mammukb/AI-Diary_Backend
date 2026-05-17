from pydantic import BaseModel

class JournalRequest(BaseModel):
    content: str
    user_id: int
    entry_date: str
    entry_time:str
    photo_url: str | None = None
    video_url: str | None = None