# Concurrency Handling Strategy

## 1. Threaded & Async I/O (Application Layer)
-   **FastAPI & IO-Bound Concurrency**: The application uses FastAPI, which runs on an ASGI server (Uvicorn). Standard path operation functions (`def`) are run in a threadpool, while `async def` functions run on the main event loop. This allows the server to handle thousands of waiting connections (e.g., waiting for DB queries) simultaneously without blocking.
-   **Load Testing**: Concurrency was verified using a load test script (`tests/load_test.py`) that simulated 100 concurrent requests, demonstrating that the system processes requests in parallel.

## 2. Database Transactional Integrity
-   **Atomic Transactions**: All booking operations are wrapped in atomic database transactions. Changes are only committed (`db.commit()`) if all steps (creating booking, updating cab status) succeed.
-   **Race Condition Handling**:
    -   *Current Environment (SQLite)*: Relies on the database's serializable isolation (file locking).
    -   *Production Strategy (PostgreSQL)*: To prevents race conditions (e.g., double-booking the last seat), the system is designed to use **Row-Level Locking**.
    -   **Implementation**: `SELECT * FROM cabs WHERE id = :id FOR UPDATE` would be used during the matching phase to lock the specific cab row, ensuring no other transaction can modify it until the current one completes.

## 3. Scaling Strategy
-   **Horizontal Scaling**: The stateless nature of the API allows running multiple worker processes (e.g., `uvicorn main:app --workers 4`) or multiple containers behind a load balancer to increase throughput.
