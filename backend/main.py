from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware


DATABASE_URL = "sqlite:///./mobility.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Entry(Base):
    __tablename__ = "entries"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(String)
    mobility_minutes = Column(Integer)
    pain_score = Column(Integer)
    note = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
#    [
    #     "http://localhost:3000",
    #     "http://localhost:3001",
    #     "http://127.0.0.1:3000",
    #     "http://127.0.0.1:3001",
    # ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EntryCreate(BaseModel):
    date: str
    mobility_minutes: int
    pain_score: int
    note: str = ""

class EntryUpdate(BaseModel):
    mobility_minutes: int
    pain_score: int
    note: str = ""

@app.put("/entries/{entry_id}")
def update_entry(entry_id: int, update: EntryUpdate):
    db = SessionLocal()
    entry = db.query(Entry).filter(Entry.id == entry_id).first()
    if not entry:
        db.close()
        return {"error": "not found"}

    entry.mobility_minutes = update.mobility_minutes
    entry.pain_score = update.pain_score
    entry.note = update.note
    db.commit()
    db.refresh(entry)
    db.close()
    return entry

@app.post("/entries")
def create_entry(entry: EntryCreate):
    if entry.pain_score < 0 or entry.pain_score > 10:
        return {"error": "pain_score must be 0-10"}
    db = SessionLocal()
    db_entry = Entry(**entry.dict())
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    db.close()
    return db_entry

@app.get("/entries")
def list_entries():
    db = SessionLocal()
    entries = db.query(Entry).order_by(Entry.created_at.desc()).all()
    db.close()
    return entries

@app.delete("/entries/{entry_id}")
def delete_entry(entry_id: int):
    db = SessionLocal()
    entry = db.query(Entry).filter(Entry.id == entry_id).first()
    if entry:
        db.delete(entry)
        db.commit()
    db.close()
    return {"status": "deleted"}
