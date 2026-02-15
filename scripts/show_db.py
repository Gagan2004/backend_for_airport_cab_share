from app.database import SessionLocal, engine
from app import models

# Ensure tables are created (just in case)
models.Base.metadata.create_all(bind=engine)

def show_data():
    db = SessionLocal()

    print("--- Users ---")
    users = db.query(models.User).all()
    if not users:
        print("No users found.")
    for u in users:
        print(f"ID: {u.id}, Name: {u.name}, Email: {u.email}")

    print("\n--- Cabs ---")
    cabs = db.query(models.Cab).all()
    if not cabs:
        print("No cabs found.")
    for c in cabs:
        print(f"ID: {c.id}, Driver: {c.driver_name}, Status: {c.status}, Capacity: {c.capacity}, Luggage Cap: {c.luggage_capacity}, Loc: ({c.current_x:.2f}, {c.current_y:.2f})")

    print("\n--- Bookings ---")
    bookings = db.query(models.Booking).all()
    if not bookings:
        print("No bookings found.")
    for b in bookings:
        print(f"ID: {b.id}, User ID: {b.user_id}, Cab ID: {b.cab_id}, Status: {b.status}, Luggage: {b.luggage_count}, Price: {b.price}, Source: ({b.source_x:.2f}, {b.source_y:.2f}), Dest: ({b.dest_x:.2f}, {b.dest_y:.2f})")

    db.close()

if __name__ == "__main__":
    show_data()
