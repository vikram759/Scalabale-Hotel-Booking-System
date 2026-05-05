from sqlalchemy import Column, Integer, Date, ForeignKey, Index
from app.db.database import Base
from sqlalchemy.orm import relationship
class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    user_id = Column(Integer)
    start_date = Column(Date)
    end_date = Column(Date)


# 🔥 ADD INDEX HERE
Index(
    "idx_room_dates",
    Booking.room_id,
    Booking.start_date,
    Booking.end_date
)