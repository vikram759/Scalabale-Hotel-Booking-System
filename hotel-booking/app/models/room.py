from sqlalchemy import Column, ForeignKey, Integer, String
from app.db.database import Base

class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_type = Column(String)
    price = Column(Integer)
    hotel_id = Column(Integer, ForeignKey("hotels.id")) 
                     