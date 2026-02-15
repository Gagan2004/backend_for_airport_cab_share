# Smart Airport Ride Pooling Backend

## Overview
This is a backend system designed to optimize airport ride-pooling. It groups passengers into shared cabs based on their destination and capacity constraints, implementing dynamic pricing and detour limits.

## Tech Stack
-   **Language**: Python 3.10+
-   **Framework**: FastAPI
-   **Database**: SQLite (Dev) / PostgreSQL (Prod)
-   **ORM**: SQLAlchemy
-   **Migrations**: Alembic
-   **Testing**: Pytest
-   **Server**: Uvicorn

## Key Features
-   **Ride Matching**: Greedy algorithm associates passengers with the optimal cab.
-   **Luggage Constraints**: Enforces capacity limits to ensure trunk space.
-   **Detour Tolerance**: Strictly limits trip deviation to 1.5x of the direct route.
-   **Dynamic Pricing**: Calculates fare based on distance and base costs.
-   **Concurrency**: Built with FastAPI and `asyncio` for high performance.
-   **Database Migrations**: Managed via Alembic for schema evolution.

## Setup & Running

### 1. Prerequisites
-   Python 3.10+
-   `virtualenv` (optional but recommended)

### 2. Installation
1.  **Create Virtual Environment**:
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run Migrations**:
    Apply database schema changes.
    ```bash
    alembic upgrade head
    ```

4.  **Seed Database (Optional)**:
    Populate the database with dummy users and cabs for testing.
    ```bash
    python scripts/seed_db.py
    ```

5.  **Run Server**:
    Start the FastAPI application.
    ```bash
    uvicorn app.main:app --reload
    ```

## Usage
-   **API Documentation**: Visit `http://127.0.0.1:8000/docs` for the interactive Swagger UI.
-   **Main Endpoints**:
    -   `POST /users/`: Create a user.
    -   `POST /cabs/`: Register a cab.
    -   `POST /bookings/`: Request a ride.
    -   `POST /bookings/{id}/cancel`: Cancel a ride.

## Project Deliverables
All analytical and design documents are located in the `deliverables/` directory:
-   [DSA Approach](deliverables/1_dsa_analysis.md)
-   [Low Level Design](deliverables/2_low_level_design.md)
-   [High Level Architecture](deliverables/3_high_level_architecture.md)
-   [Concurrency Strategy](deliverables/4_concurrency_strategy.md)
-   [Database Schema](deliverables/5_database_schema.md)
-   [Pricing Formula](deliverables/6_pricing_formula.md)
