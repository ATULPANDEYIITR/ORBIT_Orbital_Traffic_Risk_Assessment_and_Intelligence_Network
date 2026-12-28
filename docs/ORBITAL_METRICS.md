# Derived Orbital Metrics

## Endpoint

`GET /api/v1/objects/{object_id}` returns the catalog object and derived metrics.

## Method

The implementation in `src/orbit/orbital.py` uses a circular, two-body approximation:

- Earth mean radius: 6,371.0088 km.
- Earth gravitational parameter: 398,600.4418 km³/s².
- Semi-major axis: (a = R_{Earth} + h).
- Period: (T = 2\pi\sqrt{a^3/\mu}).
- Circular speed: (v = \sqrt{\mu/a}).
- Mean motion: (n = 86,400/T), in revolutions per day when (T) is in seconds.

The API returns units in field names and labels the result `ESTIMATE_ONLY`.

## Assumptions and limitations

This is a pedagogical estimate from altitude alone. It represents Earth as a sphere with mean radius and uses a point-mass gravitational parameter. It assumes a circular orbit and ignores the object's eccentricity and inclination, Earth oblateness, third-body effects, atmospheric drag, maneuvering, orbit determination uncertainty, covariance, coordinate frames, time systems, and state propagation.

These values are not SGP4 output, an ephemeris, a conjunction probability, a screening result, or an avoidance recommendation. They must not be used for flight safety or operational decisions.
