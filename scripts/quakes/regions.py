"""Regions tracked on /quakes/. Each is a 100 km circle around a city centre.

min_mag is the smallest magnitude kept in our copy of the catalog and the
smallest used in any count: the level above which the regional network has
recorded essentially every earthquake since `complete_from` (the first year
used for rates, noise bands and trends).  moderate_mag is the size the region
reaches a few times a decade to a few times a year; it gets its own count.
"""

RADIUS_KM = 100
START = "1976-01-01"  # fifty years of catalog

REGIONS = [
    {"id": "sf", "name": "San Francisco Bay Area", "centre": "Redwood City",
     "lat": 37.4852, "lon": -122.2364, "min_mag": 2.0, "complete_from": 1985, "moderate_mag": 4.0},
    {"id": "la", "name": "Los Angeles", "centre": "downtown Los Angeles",
     "lat": 34.05, "lon": -118.25, "min_mag": 2.0, "complete_from": 1985, "moderate_mag": 4.0},
    {"id": "seattle", "name": "Seattle", "centre": "downtown Seattle",
     "lat": 47.6062, "lon": -122.3321, "min_mag": 2.0, "complete_from": 1985, "moderate_mag": 3.5},
    {"id": "nyc", "name": "New York City", "centre": "lower Manhattan",
     "lat": 40.7128, "lon": -74.0060, "min_mag": 2.0, "complete_from": 2001, "moderate_mag": 2.5},
]
