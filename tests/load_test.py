import asyncio
import httpx
import time
import random

BASE_URL = "http://127.0.0.1:8000"

async def create_user(client, i):
    response = await client.post(f"{BASE_URL}/users/", json={"name": f"User {i}", "email": f"user{i}@example.com"})
    return response.json()["id"]

async def book_ride(client, user_id):
    booking_data = {
        "user_id": user_id,
        "source_x": random.uniform(0, 10),
        "source_y": random.uniform(0, 10),
        "dest_x": random.uniform(0, 10),
        "dest_y": random.uniform(0, 10)
    }
    start = time.time()
    response = await client.post(f"{BASE_URL}/bookings/", json=booking_data)
    duration = time.time() - start
    return response.status_code, duration

async def main():
    # 1. Setup Cabs
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("Setting up cabs...")
        for i in range(10):
            await client.post(f"{BASE_URL}/cabs/", json={"driver_name": f"Driver {i}", "capacity": 4, "current_x": 5.0, "current_y": 5.0})

        print("Starting load test...")
        tasks = []
        start_time = time.time()
        
        # Simulate 100 concurrent requests
        for i in range(100):
            # Create user first (in a real scenario, users exist)
            user_id = await create_user(client, i)
            tasks.append(book_ride(client, user_id))
        
        results = await asyncio.gather(*tasks)
        end_time = time.time()
        
        total_time = end_time - start_time
        avg_latency = sum(r[1] for r in results) / len(results)
        success_count = sum(1 for r in results if r[0] == 200)

        print(f"Total Requests: {len(results)}")
        print(f"Success Count: {success_count}")
        print(f"Total Time: {total_time:.2f}s")
        print(f"Average Latency: {avg_latency:.4f}s")
        print(f"RPS: {len(results) / total_time:.2f}")

if __name__ == "__main__":
    asyncio.run(main())
