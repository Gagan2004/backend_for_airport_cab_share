from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app import models, schemas, database
from app.services import matching, pricing

router = APIRouter()

@router.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = models.User(name=user.name, email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/cabs/", response_model=schemas.Cab)
def create_cab(cab: schemas.CabCreate, db: Session = Depends(database.get_db)):
    db_cab = models.Cab(**cab.dict())
    db.add(db_cab)
    db.commit()
    db.refresh(db_cab)
    return db_cab

@router.post("/bookings/", response_model=schemas.Booking)
def create_booking(booking: schemas.BookingCreate, db: Session = Depends(database.get_db)):
    # 1. Calculate Price
    estimated_price = pricing.calculate_price(db, booking.source_x, booking.source_y, booking.dest_x, booking.dest_y)
    
    # 2. Create Booking Record
    db_booking = models.Booking(
        user_id=booking.user_id,
        source_x=booking.source_x,
        source_y=booking.source_y,
        dest_x=booking.dest_x,
        dest_y=booking.dest_y,
        luggage_count=booking.luggage_count,
        price=estimated_price,
        status="PENDING"
    )
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)

    # 3. Try to Match
    cab = matching.find_best_cab(db, booking.source_x, booking.source_y, booking.dest_x, booking.dest_y, booking.luggage_count)
    if cab:
        matching.assign_cab(db, db_booking, cab)
    
    return db_booking

@router.get("/bookings/{booking_id}", response_model=schemas.Booking)
def get_booking(booking_id: int, db: Session = Depends(database.get_db)):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking

@router.post("/bookings/{booking_id}/cancel", response_model=schemas.Booking)
def cancel_booking(booking_id: int, db: Session = Depends(database.get_db)):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if booking.status == "CANCELLED":
        return booking

    previous_status = booking.status
    booking.status = "CANCELLED"
    
    if previous_status == "ASSIGNED" and booking.cab_id:
        # Check if cab is now empty
        # Query all assigned bookings for this cab, look for ones that are NOT this booking id.
        active_bookings_count = db.query(models.Booking).filter(
            models.Booking.cab_id == booking.cab_id, 
            models.Booking.status == "ASSIGNED",
            models.Booking.id != booking_id
        ).count()
        
        if active_bookings_count == 0:
            cab = db.query(models.Cab).filter(models.Cab.id == booking.cab_id).first()
            if cab:
                cab.status = "AVAILABLE"
    
    db.commit()
    db.refresh(booking)
    return booking
