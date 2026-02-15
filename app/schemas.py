from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    name: str
    email: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    class Config:
        orm_mode = True

class BookingBase(BaseModel):
    user_id: int
    luggage_count: int = 0
    source_x: float
    source_y: float
    dest_x: float
    dest_y: float

class BookingCreate(BookingBase):
    pass

class Booking(BookingBase):
    id: int
    status: str
    cab_id: Optional[int] = None
    price: Optional[float] = None
    created_at: datetime

    class Config:
        orm_mode = True

class CabBase(BaseModel):
    driver_name: str
    capacity: int = 4
    luggage_capacity: int = 2
    current_x: float
    current_y: float

class CabCreate(CabBase):
    pass

class Cab(CabBase):
    id: int
    status: str

    class Config:
        orm_mode = True
