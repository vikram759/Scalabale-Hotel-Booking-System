from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from datetime import date
from app.models.room import Room
from app.models.booking import Booking
import redis
import json

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()




# @router.get("/rooms")
# def get_available_rooms(
#     checkIn: date = Query(...),
#     checkOut: date = Query(...),
#     db: Session = Depends(get_db)
# ):
#     rooms = db.query(Room).all()

#     available_rooms = []  # ✅ ALWAYS initialized

#     for room in rooms:
#         overlapping = db.query(Booking).filter(
#             Booking.room_id == room.id,
#             Booking.start_date < checkOut,
#             Booking.end_date > checkIn
#         ).first()

#         if not overlapping:
#             available_rooms.append(room)

#     return available_rooms  # ✅ ALWAYS returns list
r = redis.Redis(host="localhost", port=6379, decode_responses=True)
@router.get("/rooms/hotel/{hotel_id}")
def get_rooms_by_hotel(
    hotel_id: int,
    checkIn: date,
    checkOut: date,
    db: Session = Depends(get_db)
):
    key = f"rooms:{hotel_id}:{checkIn}:{checkOut}"
    cached = r.get(key)
    if cached:
        print("ROOMS FROM CACHE ⚡")
        return json.loads(cached)

    rooms = db.query(Room).filter(Room.hotel_id == hotel_id).all()

    available_rooms = []

    for room in rooms:
        overlapping = db.query(Booking).filter(
            Booking.room_id == room.id,
            Booking.start_date < checkOut,
            Booking.end_date > checkIn
        ).first()

        if not overlapping:
            available_rooms.append({
            "id": room.id,
            "room_type": room.room_type,
            "price": room.price
        })
        r.setex(key, 60, json.dumps(available_rooms))  # 1 min cache

    return available_rooms