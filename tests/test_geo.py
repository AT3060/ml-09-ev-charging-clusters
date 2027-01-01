import numpy as np
import pandas as pd
import pytest

from chargers.geo import distance_km, find_hubs, postcode_distance_km, to_km


def test_distance_osnabrueck_berlin():
    assert distance_km(52.2799, 8.0472, 52.5200, 13.4050) == pytest.approx(364, abs=3)


def test_flat_map_is_close_to_the_real_distance():
    table = pd.DataFrame({"lat": [52.28, 50.94], "lon": [8.05, 6.96]})
    flat = np.linalg.norm(np.diff(to_km(table), axis=0))
    assert flat == pytest.approx(distance_km(52.28, 8.05, 50.94, 6.96), rel=0.02)


def test_hub_needs_enough_close_stations():
    close = [(52.0 + i * 0.0003, 8.0) for i in range(5)]  # about 33 m between neighbours
    table = pd.DataFrame([*close, (52.1, 8.0)], columns=["lat", "lon"])
    assert find_hubs(table).tolist() == [0, 0, 0, 0, 0, -1]


def test_wrong_coordinates_are_far_from_their_postcode_region():
    table = pd.DataFrame(
        {
            "postcode": ["49074", "49076", "49080", "49082"],
            "lat": [52.28, 52.29, 52.26, 48.14],  # the last one is in Munich
            "lon": [8.05, 8.02, 8.04, 11.58],
        }
    )
    distance = postcode_distance_km(table)
    assert (distance > 100).tolist() == [False, False, False, True]
