# Risk Methodology: heuristic-v1

## Purpose

A deterministic UI comparison aid for synthetic scenarios. It is not a collision-probability estimator, validated risk model, screening service or maneuver recommendation.

## Input domain

- `probability_of_collision` (Pc): 0–1.
- `miss_distance_km`: 0–100,000.
- `relative_velocity_km_s`: 0–100.
- `time_to_tca_hours`: 0–8,760.

All numeric inputs are validated. Unknown fields are rejected.

## Score components

Let `clamp(x) = min(1, max(0, x))`.

- Probability: 0 when Pc is zero; otherwise `60 × clamp((log10(Pc) + 9) / 7)`.
- Geometry: `25 × (1 - clamp(miss_distance_km / 10))`.
- Urgency: `15 × (1 - clamp(time_to_tca_hours / 72))`.
- Final score: sum the three components, clamp to 0–100, round to one decimal place.

Relative velocity is included in the input and event views but is not weighted by this model version. Any calibration or velocity term requires a documented evidence base and domain review.

## Display bands

- LOW: score below 40.
- MODERATE: 40 to below 65.
- HIGH: 65 to below 85.
- CRITICAL: 85 or above.

These bands are local product conventions for demonstrating UI behavior, not operational thresholds.

## Limitations and safe interpretation

Inputs are not sourced from a real catalog and include no covariance or orbital state propagation. The score does not model uncertainty, coordinate frames, data age, encounter-plane geometry or screening thresholds. Never use it for flight safety, collision avoidance or operational decisions.
