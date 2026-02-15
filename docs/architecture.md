# Architecture & Design

## 1. High Level Architecture
The system follows a **Modular Monolith** architecture, designed for scalability and maintainability.

```mermaid
graph TD
    Client[Client App / Frontend] -->|HTTP/REST| LB[Load Balancer]
    LB -->|Requests| API[FastAPI Server]
    
    subgraph "Backend System"
        API -->|Validates| Schema[Pydantic Schemas]
        API -->|Calls| Service[Service Layer]
        
        subgraph "Service Layer"
            Service -->|Invokes| Matcher[Matching Service]
            Service -->|Invokes| Pricing[Pricing Service]
        end
        
        Service -->|Reads/Writes| ORM[SQLAlchemy ORM]
        ORM -->|SQL| DB[(Database: SQLite/PostgreSQL)]
    end
```

### Components
-   **Client**: Mobile app or frontend interface.
-   **Load Balancer**: Distributes traffic (Nginx/AWS ALB in production).
-   **FastAPI Server**: Async python web server handling business logic.
-   **Database**: Persistent storage for Users, Cabs, and Bookings.

---

## 2. Low Level Design (LLD)
### Patterns Used
-   **Repository Pattern**: Abstracting DB access via `database.py` and `db` session dependency.
-   **Service Layer Pattern**: Business logic (matching, pricing) separated from API routes.
-   **Dependency Injection**: FastAPI's `Depends` for providing DB sessions.

### Class Diagram
```mermaid
classDiagram
    class User {
        +int id
        +str name
        +str email
    }

    class Cab {
        +int id
        +str driver_name
        +int capacity
        +int luggage_capacity
        +str status
        +float current_x
        +float current_y
    }
    
    class Booking {
        +int id
        +int user_id
        +int cab_id
        +float source_x
        +float source_y
        +float dest_x
        +float dest_y
        +int luggage_count
        +float price
        +str status
        +datetime created_at
    }

    User "1" -- "0..*" Booking : makes
    Cab "1" -- "0..*" Booking : performs
```

---

## 3. DSA Approach & Complexity
### Matching Algorithm (Greedy with Constraints)
**Goal**: Assign a user to the closest available cab that satisfies constraints.

1.  **Filter**: Select cabs with `status` IN ('AVAILABLE', 'BUSY') AND `current_passengers < capacity`.
2.  **Constraint Check**:
    -   **Luggage**: `current_luggage + new_luggage <= cab.luggage_capacity`
    -   **Detour**: `(Distance to Pickup + Direct Trip) <= 1.5 * Direct Trip`
3.  **Optimization**: Minimize `distance(cab, user)`.

**Complexity Analysis**:
-   **Time**: `O(N)` where `N` is active cabs. 
    -   *Optimization*: Use **Spatial Indexing** (R-Tree / PostGIS `ST_DWithin`) to querying only nearby cabs, reducing to `O(log N)` or `O(K)` (where K is nearby cabs).
-   **Space**: `O(1)` (storing best candidate).

---

## 4. Concurrency Handling Strategy
-   **Async I/O**: FastAPI + `asyncio` allows the single-threaded Python process to handle thousands of concurrent waiting connections (Non-blocking I/O).
-   **Database Concurrency**:
    -   **Transactions**: All booking operations are wrapped in atomic transactions (`db.commit()`).
    -   **Race Conditions**: To prevent over-booking (two users grabbing the last seat):
        -   *Current (SQLite)*: Rely on serializable isolation/file lock (limited).
        -   *Production (PostgreSQL)*: Use **Row-Level Locking** (`SELECT ... FOR UPDATE SKIP LOCKED`) when fetching a cab to assign.
-   **Scaling**: Run multiple worker processes (e.g., `uvicorn main:app --workers 4`) behind a load balancer.

---

## 5. Database Schema
### Schema Diagram
```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : places
    CABS ||--o{ BOOKINGS : fulfills

    USERS {
        int id PK
        string name
        string email
    }

    CABS {
        int id PK
        string driver_name
        int capacity
        int luggage_capacity
        string status
        float current_x
        float current_y
    }

    BOOKINGS {
        int id PK
        int user_id FK
        int cab_id FK
        float source_x
        float source_y
        float dest_x
        float dest_y
        float price
        string status
        datetime created_at
    }
```
### Indexing Strategy
-   **Primary Keys**: `id` indexes on all tables.
-   **Foreign Keys**: `user_id`, `cab_id` in Bookings.
-   **Spatial Queries**: Index on `Booking.status`, `Cab.status`.
-   **Optimization**: In production, add **GiST Index** (PostGIS) on `(current_x, current_y)` for fast spatial lookups.

---

## 6. Dynamic Pricing Formula
Pricing strategy balances base costs with distance variables.

`Total Price = Base Fare + (Distance * Cost Per Unit)`

**Variables**:
-   `Base Fare`: Fixed cost (e.g., $50).
-   `Distance`: Euclidean distance between source and destination.
-   `Cost Per Unit`: Variable rate (e.g., $10/km).

**Future Enhancements**:
-   **Surge Pricing**: `Multiplier * (Active Users / Active Cabs)`.
-   **Time of Day**: Higher rates during peak hours.
