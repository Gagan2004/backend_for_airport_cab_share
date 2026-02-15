# Low Level Design (LLD)

## Design Patterns Used
-   **Repository Pattern**: Abstracting database access via `database.py` and `db` session dependency, shielding the business logic from raw SQL.
-   **Service Layer Pattern**: Business logic (matching, pricing) is separated from API routes (`services/` vs `api.py`), ensuring Separation of Concerns (SoC).
-   **Dependency Injection**: utilized FastAPI's `Depends` for providing Database sessions and other dependencies to routes.

## Class Diagram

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
