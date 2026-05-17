from app.database import engine
from sqlalchemy import text

with engine.begin() as con: # begin() automatically commits
    try:
        con.execute(text("ALTER TABLE journal_entries ADD COLUMN photo_url VARCHAR;"))
    except Exception as e:
        print("photo_url error:", e)
    
    try:
        con.execute(text("ALTER TABLE journal_entries ADD COLUMN video_url VARCHAR;"))
    except Exception as e:
        print("video_url error:", e)

print("done")
