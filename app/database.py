from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base


db_url = "postgresql://postgres:password@localhost:5432/mindmirror"
engine = create_engine(db_url)

session = sessionmaker(autoflush=False,bind=engine)

Base = declarative_base()
