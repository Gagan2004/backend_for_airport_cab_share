from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)

class Cab(Base):
    __tablename__ = "cabs"

    id = Column(Integer, primary_key=True, index=True)
    driver_name = Column(String)
    capacity = Column(Integer, default=4)
    luggage_capacity = Column(Integer, default=2) # Num of large bags
    status = Column(String, default="AVAILABLE") # AVAILABLE, BUSY
    current_x = Column(Float, default=0.0)
    current_y = Column(Float, default=0.0)

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    luggage_count = Column(Integer, default=0)
    source_x = Column(Float)
    source_y = Column(Float)
    dest_x = Column(Float)
    dest_y = Column(Float)
    status = Column(String, default="PENDING") # PENDING, ASSIGNED, COMPLETED, CANCELLED
    created_at = Column(DateTime, default=datetime.utcnow)
    cab_id = Column(Integer, ForeignKey("cabs.id"), nullable=True)
    price = Column(Float, nullable=True)

    user = relationship("User")
    cab = relationship("Cab")
