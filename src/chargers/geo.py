"""Distances, charging hubs and a check of the coordinates."""

import numpy as np
from sklearn.cluster import DBSCAN

EARTH_KM = 6371.0


def distance_km(lat1, lon1, lat2, lon2):
    """Straight-line distance on the globe (haversine formula)."""
    lat1, lon1, lat2, lon2 = (np.radians(value) for value in (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_KM * np.arcsin(np.sqrt(a))


def to_km(table):
    """Put the stations on a flat map in km (good enough for Germany)."""
    return np.c_[table["lon"] * 111.2 * np.cos(np.radians(51)), table["lat"] * 111.2]


def find_hubs(table, radius_m=150, min_stations=5):
    """Group stations that are close together with DBSCAN. -1 means: not in a hub."""
    model = DBSCAN(
        eps=radius_m / 1000 / EARTH_KM, min_samples=min_stations, metric="haversine", algorithm="ball_tree"
    )
    return model.fit_predict(np.radians(table[["lat", "lon"]].to_numpy()))


def postcode_distance_km(table):
    """Distance of each station to the middle of its postcode region (first two digits).

    We use the median because a few wrong coordinates cannot move it.
    """
    region = table["postcode"].str[:2]
    middle = table.groupby(region)[["lat", "lon"]].transform("median")
    return distance_km(table["lat"], table["lon"], middle["lat"], middle["lon"])
