import sys
import os

# Add parent directory to sys.path so we can import 'app'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app import models
import random

def seed_data():
    db = SessionLocal()
    
    # 1. Clear existing data
    print("Clearing existing data...")
    db.query(models.Booking).delete()
    db.query(models.Cab).delete()
    db.query(models.User).delete()
    db.commit()

    # 2. Create Users
    print("Creating users...")
    users = []
    for i in range(1, 11):
        user = models.User(
            name=f"User {i}",
            email=f"user{i}@example.com"
        )
        users.append(user)
    db.add_all(users)
    db.commit()

    # 3. Create Cabs
    print("Creating cabs...")
    cabs = []
    # Create some cabs at random locations
    for i in range(1, 6):
        cab = models.Cab(
            driver_name=f"Driver {i}",
            capacity=4,
            luggage_capacity=2,
            status="AVAILABLE",
            current_x=random.uniform(0, 10),
            current_y=random.uniform(0, 10)
        )
        cabs.append(cab)
    
    # Create a busy cab
    busy_cab = models.Cab(
        driver_name="Busy Driver",
        capacity=4,
        luggage_capacity=2,
        status="BUSY",
        current_x=5.0,
        current_y=5.0
    )
    cabs.append(busy_cab)

    db.add_all(cabs)
    db.commit()
    
    print("Database seeded successfully!")
    print(f"Created {len(users)} users and {len(cabs)} cabs.")
    db.close()

if __name__ == "__main__":
    # Ensure tables exist
    models.Base.metadata.create_all(bind=engine)
    seed_data()
