# Database Schema & Indexing Strategy

## Schema Diagram (ERD)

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
        int luggage_count
        float price
        string status
        datetime created_at
    }
```

## Indexing Strategy
### Current Indexes
-   **Primary Keys**: Automatically indexed (`id` on all tables).
-   **Foreign Keys**: `user_id` and `cab_id` in the `bookings` table should be indexed to speed up joins and lookups.
-   **Operational Columns**: `users.email` is indexed for fast lookups during login/registration.

### Production Optimization
-   **Geospatial Indexing**: In a production PostgreSQL environment with PostGIS, a **GiST (Generalized Search Tree)** index would be created on the logical Point `(current_x, current_y)` of the `cabs` table.
    -   *Query*: `ST_DWithin(cab_location, user_location, radius)`
    -   *Benefit*: Reduces spatial search complexity from `O(N)` to logarithmic time `O(log N)`.
