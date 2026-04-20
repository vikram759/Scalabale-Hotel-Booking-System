from pydantic import BaseModel
from datetime import date

class BookingCreate(BaseModel):
    room_id: int
    user_id: int
    start_date: date
    end_date: date