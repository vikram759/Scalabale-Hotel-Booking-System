from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from datetime import date
from app.models.room import Room
from app.models.booking import Booking

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.room import Room
from app.models.booking import Booking
from datetime import date

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/rooms")
def get_available_rooms(
    checkIn: date = Query(...),
    checkOut: date = Query(...),
    db: Session = Depends(get_db)
):
    rooms = db.query(Room).all()

    available_rooms = []  # ✅ ALWAYS initialized

    for room in rooms:
        overlapping = db.query(Booking).filter(
            Booking.room_id == room.id,
            Booking.start_date < checkOut,
            Booking.end_date > checkIn
        ).first()

        if not overlapping:
            available_rooms.append(room)

    return available_rooms  # ✅ ALWAYS returns list

# #     return available_rooms
# @router.get("/rooms")
# def get_rooms(db: Session = Depends(get_db)):
#     return db.query(Room).all()