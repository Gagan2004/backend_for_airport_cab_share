import math

from sqlalchemy.orm import Session
from app import models

BASE_FARE = 50.0
COST_PER_UNIT_DISTANCE = 10.0

def calculate_distance(x1: float, y1: float, x2: float, y2: float) -> float:
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

def get_surge_multiplier(db: Session) -> float:
    # Active Demand: Users with PENDING or ASSIGNED bookings
    active_demand = db.query(models.Booking).filter(
        models.Booking.status.in_(["PENDING", "ASSIGNED"])
    ).count()
    
    # Active Supply: Cabs that are AVAILABLE or BUSY (on the road)
    active_supply = db.query(models.Cab).filter(
        models.Cab.status.in_(["AVAILABLE", "BUSY"])
    ).count()

    if active_supply == 0:
        return 2.0 if active_demand > 0 else 1.0
    
    if active_demand > active_supply:
        # Simple multiplier logic: 1.0 + (Excess Demand / Supply) * 0.1
        # Capped at 2.0x
        ratio = active_demand / active_supply
        multiplier = 1.0 + (ratio - 1.0) * 0.5
        return min(multiplier, 2.0)
    
    return 1.0

def calculate_price(db: Session, source_x: float, source_y: float, dest_x: float, dest_y: float) -> float:
    distance = calculate_distance(source_x, source_y, dest_x, dest_y)
    base_price = BASE_FARE + (distance * COST_PER_UNIT_DISTANCE)
    multiplier = get_surge_multiplier(db)
    return base_price * multiplier
