from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.booking import Booking
from datetime import date

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/book")
def book_room(room_id: int, user_id: int, start_date: date, end_date: date, db: Session = Depends(get_db)):
    # 🔍 DEBUG LOGS (ADD HERE)
    print("Incoming:", room_id, start_date, end_date)

    all_bookings = db.query(Booking).all()
    for b in all_bookings:
        print("Existing:", b.room_id, b.start_date, b.end_date)

    existing = db.query(Booking).filter(
    Booking.room_id == room_id,
    Booking.start_date < end_date,
    Booking.end_date > start_date
).first()

    if existing:
        raise HTTPException(status_code=400, detail="Room already booked")

    booking = Booking(
        room_id=room_id,
        user_id=user_id,
        start_date=start_date,
        end_date=end_date
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    return booking