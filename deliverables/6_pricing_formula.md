# Dynamic Pricing Formula Design

The pricing model uses a distance-based formula with configurable parameters, designed to be easily extensible for demand-based factors (Surge Pricing).

## Core Formula

`Total Price = Base Fare + (Distance * Cost Per Unit)`

### Variables defined
-   **Base Fare**: A fixed staring cost for every ride (e.g., 50 units).
-   **Distance**: The calculated Euclidean distance between the booking source $(x_1, y_1)$ and destination $(x_2, y_2)$.
    -   $Distance = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$
-   **Cost Per Unit**: The variable rate charged per unit of distance (e.g., 10 units/km).

## Surge Pricing (Implemented)
To handle high demand periods, a multiplier is applied:

`Final Price = Total Price * Surge Multiplier`

Where `Surge Multiplier` is a function of `Active Demand / Supply`:
-   **Active Demand**: Number of PENDING or ASSIGNED bookings.
-   **Active Supply**: Number of AVAILABLE or BUSY cabs.
-   If `Active Users > Available Cabs`, `Multiplier > 1.0` (capped at 2.0x).
-   If `Active Users <= Available Cabs`, `Multiplier = 1.0`.
