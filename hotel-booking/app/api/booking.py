from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.booking import Booking
from app.models.room import Room
from datetime import date
from app.utils.redis_client import r
from app.utils.auth import get_current_user
from sqlalchemy import select
import redis
import json 


router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# @router.post("/book")
@router.post("/book")
def book_room(
    room_id: int,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user),
):
    lock_key = f"lock:room:{room_id}"

    # 🔒 STEP 1: Redis Lock (fast rejection)
    lock = r.set(lock_key, "1", nx=True, ex=5)

    if not lock:
        raise HTTPException(429, "Room is being booked, try again")

    try:
        # 🔒 STEP 2: DB Row Lock
        room = db.execute(
            select(Room)
            .where(Room.id == room_id)
            .with_for_update()
        ).scalar_one_or_none()

        if not room:
            raise HTTPException(404, "Room not found")

        # 🔍 STEP 3: Check overlap
        existing = db.query(Booking).filter(
            Booking.room_id == room_id,
            Booking.start_date < end_date,
            Booking.end_date > start_date
        ).first()

        if existing:
            raise HTTPException(400, "Room already booked")

        # ✍️ STEP 4: Create booking
        booking = Booking(
            room_id=room_id,
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )

        db.add(booking)
        db.commit()
        db.refresh(booking)

        # 🧹 STEP 5: Invalidate cache
        keys = r.keys(f"rooms:{room.hotel_id}:*")
        for key in keys:
            r.delete(key)

        return booking

    except Exception as e:
        db.rollback()
        raise e

    finally:
        # 🔓 STEP 6: Always release Redis lock
        r.delete(lock_key)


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
