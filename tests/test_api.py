from fastapi.testclient import TestClient
from app.main import app
from app import models, database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup test DB
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

models.Base.metadata.drop_all(bind=engine)
models.Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[database.get_db] = override_get_db

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Smart Airport Ride Pooling API"}

def test_create_user_and_cab():
    # Create User
    response = client.post("/users/", json={"name": "Test User", "email": "test@example.com"})
    assert response.status_code == 200
    user_id = response.json()["id"]

    # Create Cab
    response = client.post("/cabs/", json={"driver_name": "Driver 1", "capacity": 4, "current_x": 0.0, "current_y": 0.0})
    assert response.status_code == 200
    cab_id = response.json()["id"]

    # Create Booking
    response = client.post("/bookings/", json={
        "user_id": user_id,
        "source_x": 1.0,
        "source_y": 1.0,
        "dest_x": 5.0,
        "dest_y": 5.0
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ASSIGNED"
    assert data["cab_id"] == cab_id
    assert data["price"] > 50.0  # Base fare check

def test_surge_pricing():
    # 1. Clear Data (Optional if we want isolation, but here we can just create new entities)
    # Actually, let's just make sure we have high demand.
    
    # Create Cab
    client.post("/cabs/", json={"driver_name": "Surge Driver", "capacity": 4, "current_x": 0.0, "current_y": 0.0})
    
    # Create 3 Bookings
    # Booking 1
    client.post("/bookings/", json={"user_id": 1, "source_x": 0, "source_y": 0, "dest_x": 10, "dest_y": 10})
    # Booking 2
    client.post("/bookings/", json={"user_id": 1, "source_x": 0, "source_y": 0, "dest_x": 10, "dest_y": 10})
    
    # Booking 3 (Should have surge)
    response = client.post("/bookings/", json={"user_id": 1, "source_x": 0, "source_y": 0, "dest_x": 10, "dest_y": 10})
    data = response.json()
    
    # Distance = sqrt(200) = 14.14
    # Base = 50 + 141.4 = 191.4
    # Demand = 2 (previous bookings), Supply = 2 (Driver 1 + Surge Driver) -> Ratio 1.0.
    
    # Wait, we created "Driver 1" in previous test?
    # Yes, DB is not reset between tests in same file unless we do it in setup/teardown.
    # Current setup only resets at module start.
    
    # So we have Driver 1 (from previous test) and Surge Driver. Total Supply = 2.
    # We have Booking 1 (from previous test).
    # We add Booking 1, 2. Total Demand = 1 + 2 = 3.
    # We calc price for Booking 3.
    # Demand = 3. Supply = 2.
    # Ratio = 1.5.
    # Multiplier = 1.0 + (0.5)*0.5 = 1.25.
    
    # If running in isolation:
    # Supply = 1 (Surge Driver).
    # Demand = 2 (Booking 1, Booking 2).
    # Ratio = 2.0.
    # Multiplier = 1.0 + (1.0)*0.5 = 1.5.
    
    expected_base_price = 50.0 + (14.142 * 10.0) # approx 191.42
    expected_price_with_surge = expected_base_price * 1.5
    
    assert data["price"] > expected_base_price
    # Allow some float tolerance
    assert abs(data["price"] - expected_price_with_surge) < 5.0
