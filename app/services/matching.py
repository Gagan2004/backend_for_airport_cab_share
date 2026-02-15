from sqlalchemy.orm import Session
from app.models import Cab, Booking
from app.services.pricing import calculate_distance

MAX_DETOUR_TOLERANCE = 1.5 # Maximum allowed deviation factor
CAB_CAPACITY = 4

def find_best_cab(db: Session, source_x: float, source_y: float, dest_x: float, dest_y: float, luggage_count: int = 0) -> Cab | None:
    # 1. Get all available cabs or cabs with space
    # Simple strategy: look for cabs with status 'AVAILABLE' or 'BUSY' but < capacity
    # For this assignment, let's assume 'AVAILABLE' means empty, 'BUSY' means has passengers but might have space.
    
    # We need to fetch cabs and their active bookings to check real-time capacity and location.
    # This is a simplified greedy approach.
    
    cabs = db.query(Cab).filter(Cab.status.in_(["AVAILABLE", "BUSY"])).all()
    
    best_cab = None
    min_deviation = float('inf')
    
    direct_trip_distance = calculate_distance(source_x, source_y, dest_x, dest_y)

    for cab in cabs:
        # Check current capacity
        active_bookings = db.query(Booking).filter(Booking.cab_id == cab.id, Booking.status == "ASSIGNED").all()
        current_passengers = sum(1 for b in active_bookings)
        current_luggage = sum(b.luggage_count for b in active_bookings)
        
        if current_passengers >= cab.capacity:
            continue
            
        if (current_luggage + luggage_count) > cab.luggage_capacity:
            continue

        # Calculate deviation
        # 1. Distance for the cab to reach the new user
        distance_to_pickup = calculate_distance(cab.current_x, cab.current_y, source_x, source_y)
        
        # 2. Total trip distance for the new user (Pickup -> Dest)
        # Note: This assumes the cab goes directly to dest after pickup, which is best case.
        # Use direct_trip_distance calculated earlier.
        
        # 3. Check Metric: Total distance traveled by user vs Direct distance
        # User travels: (Wait time equivalent distance?) + (Source -> Dest)
        # The deviation constraint usually applies to the *travel* time/distance.
        # If the cab is far, that's "wait time".
        
        # Let's interpret "Travel Deviation" as: (Distance actually traveled) / (Direct Distance)
        # For a shared ride, this includes detours for other passengers. 
        # Since we don't have a full route optimizer here, we'll use a heuristic.
        # Heuristic: If distance_to_pickup is large, it's inefficient.
        
        # Let's enforce: (Distance to Pickup + Direct Trip) <= MAX_DETOUR_TOLERANCE * Direct Trip
        # This is strictly ensuring the user doesn't suffer from the cab's current location detour.
        
        projected_total_distance = distance_to_pickup + direct_trip_distance
        max_allowed_distance = direct_trip_distance * MAX_DETOUR_TOLERANCE
        
        if projected_total_distance > max_allowed_distance:
             continue

        # If conditions met, we want to minimize the pickup distance (Wait time)
        if distance_to_pickup < min_deviation:
             min_deviation = distance_to_pickup
             best_cab = cab

    return best_cab

def assign_cab(db: Session, booking: Booking, cab: Cab):
    booking.cab_id = cab.id
    booking.status = "ASSIGNED"
    
    if cab.status == "AVAILABLE":
        cab.status = "BUSY"
    
    # In a real app, we updates cab's route/destinations here
    db.commit()
    db.refresh(booking)
    db.refresh(cab)
