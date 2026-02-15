# DSA Approach & Complexity Analysis

## Matching Algorithm (Greedy with Constraints)
**Problem**: Assign a user to the closest available cab that satisfies constraints (Capacity, Luggage, Detour).

### Approach
1.  **Filter**: Select cabs with `status` IN ('AVAILABLE', 'BUSY') AND `current_passengers < capacity`.
2.  **Constraint Check**:
    -   **Luggage**: `current_luggage + new_luggage <= cab.luggage_capacity`
    -   **Detour**: `(Distance to Pickup + Direct Trip) <= 1.5 * Direct Trip`
3.  **Optimization**: Minimize `distance(cab, user)`.

### Complexity Analysis
-   **Time Complexity**: `O(N)` where `N` is the number of active cabs.
    -   *Optimization*: In a production environment with **Spatial Indexing** (e.g., R-Tree or PostGIS `ST_DWithin`), this can be reduced to `O(log N)` or `O(K)` (where K is the number of nearby cabs), as we only need to query cabs within a reasonable radius.
-   **Space Complexity**: `O(1)` auxiliary space (store only the best candidate found so far).
