from sqlalchemy.orm import Session
from app.models.booking import Booking

def create_booking(db: Session, data):
    # Step 1: Check overlapping bookings
    existing = db.query(Booking).filter(
        Booking.room_id == data.room_id,
        ~(Booking.end_date <= data.start_date) &
        ~(Booking.start_date >= data.end_date)
    ).first()

    if existing:
        return None  # room already booked

    # Step 2: Create booking
    booking = Booking(
        room_id=data.room_id,
        user_id=data.user_id,
        start_date=data.start_date,
        end_date=data.end_date
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    return booking