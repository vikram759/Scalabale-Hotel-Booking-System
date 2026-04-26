from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from datetime import date
from app.models.room import Room
from app.models.booking import Booking
from app.models.hotel import Hotel
from fastapi import HTTPException
import redis
import json

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

@router.get("/hotels")
def get_hotels(db: Session = Depends(get_db)):
    cached = r.get("hotels")

    if cached:
        print("FROM CACHE ⚡")
        return json.loads(cached)

    hotels = db.query(Hotel).all()

    result = []
    for h in hotels:
        result.append({
            "id": h.id,
            "name": h.name,
            "location": h.location
        })

    r.setex("hotels", 300, json.dumps(result))  # 5 min cache

    print("FROM DB 🐢")
    return result
@router.get("/hotels/{hotel_id}")
def get_hotel(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()
    if not hotel:
        raise HTTPException(404, "Hotel not found")
    return hotel



