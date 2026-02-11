import requests

from routes.services.geocoding_service import GeocodingService


class RoutingService:
    """
    Service responsible for calculating routes between two addresses.

    Flow:
    - geocodes origin and destination addresses via ``GeocodingService``;
    - calls the public OSRM API to get a route in ``driving`` mode;
    - returns distance (miles), duration (minutes), and GeoJSON geometry.
    """
    OSRM_BASE_URL = "http://router.project-osrm.org"

    @classmethod
    def get_route(cls, start: str, finish: str) -> dict:
        start_lat, start_lng = GeocodingService.geocode(start)
        finish_lat, finish_lng = GeocodingService.geocode(finish)
        coordinates = f"{start_lng},{start_lat};{finish_lng},{finish_lat}"
        url = (
            f"{cls.OSRM_BASE_URL}/route/v1/driving/"
            f"{coordinates}"
            "?overview=simplified"
            "&geometries=geojson"
        )
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        route = data["routes"][0]
        return {
            "distance_miles": route["distance"] / 1609.34,
            "duration_minutes": route["duration"] / 60,
            "geometry": route["geometry"],
        }
