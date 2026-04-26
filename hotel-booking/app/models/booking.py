from sqlalchemy import Column, Integer, Date
from app.db.database import Base
from sqlalchemy.orm import relationship
class Booking(Base):
    __tablename__ = "bookings"
    
       
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer)
    user_id = Column(Integer)
    start_date = Column(Date)
    end_date = Column(Date)