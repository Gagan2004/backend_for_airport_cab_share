# High Level Architecture

The system follows a **Modular Monolith** architecture, designed for scalability and maintainability, with clear separation between the API, Service, and Data layers.

## Architecture Diagram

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

## Component Description
-   **Client**: Mobile app or frontend interface that initiates booking requests.
-   **Load Balancer**: Distributes incoming traffic across multiple API server instances (e.g., Nginx, AWS ALB).
-   **FastAPI Server**: High-performance, asynchronous Python web server handling business logic and API routing.
-   **Database**: Persistent storage implementation (SQLite for dev, PostgreSQL for prod) storing Users, Cabs, and Bookings.
