from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

EARTH_RADIUS_MILES = 3958.8


def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    lat1_rad, lon1_rad = math.radians(lat1), math.radians(lon1)
    lat2_rad, lon2_rad = math.radians(lat2), math.radians(lon2)
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(
        dlon / 2,
    ) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_MILES * c


def cumulative_distances_miles(coords: Iterable[tuple[float, float]]) -> list[float]:
    distances: list[float] = [0.0]
    coords_list = list(coords)
    for idx in range(1, len(coords_list)):
        lon1, lat1 = coords_list[idx - 1]
        lon2, lat2 = coords_list[idx]
        distances.append(
            distances[-1] + haversine_miles(lat1, lon1, lat2, lon2),
        )
    return distances


def nearest_route_distance_miles(
    coords: list[tuple[float, float]],
    cumulative: list[float],
    lat: float,
    lon: float,
) -> float:
    min_idx = 0
    min_dist = float("inf")
    for idx, (clon, clat) in enumerate(coords):
        dist = haversine_miles(lat, lon, clat, clon)
        if dist < min_dist:
            min_dist = dist
            min_idx = idx
    return cumulative[min_idx]
