from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.booking import Booking
from app.models.room import Room
from datetime import date
from app.utils.auth import get_current_user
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

# @router.post("/book")
@router.post("/book")
def book_room(
    room_id: int,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user),
):
    print("Incoming:", user_id)

    # 🔥 get room
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    # 🔥 check overlap
    existing = db.query(Booking).filter(
        Booking.room_id == room_id,
        Booking.start_date < end_date,
        Booking.end_date > start_date
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Room already booked")

    # 🔥 create booking
    booking = Booking(
        room_id=room_id,
        user_id=user_id,
        start_date=start_date,
        end_date=end_date
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    # 🔥 invalidate cache
    cache_key = f"rooms:{room.hotel_id}:{start_date}:{end_date}"
    r.delete(cache_key)

    return booking
@router.get("/my-bookings")


@router.get("/my-bookings")
def get_my_bookings(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user),
):
    today = date.today()

    # 👇 Query BOTH Booking and Room
    rows = (
        db.query(Booking, Room)
        .join(Room, Room.id == Booking.room_id)
        .filter(
            Booking.user_id == user_id,
            Booking.end_date >= today   # 🔥 hide past bookings
        )
        .all()
    )

    result = []

    # 👇 unpack tuple (Booking, Room)
    for booking, room in rows:
        nights = (booking.end_date - booking.start_date).days

        result.append({
            "id": booking.id,
            "roomName": f"{room.room_type} Room",
            "checkIn": str(booking.start_date),
            "checkOut": str(booking.end_date),
            "status": "confirmed",
            "guestName": "You",
            "totalPrice": room.price * nights,
        })

    return result
