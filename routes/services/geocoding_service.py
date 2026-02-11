import requests


class GeocodingService:
    BASE_URL = "https://nominatim.openstreetmap.org/search"

    @classmethod
    def geocode(cls, location: str) -> tuple[float, float]:
        params = {
            "q": location,
            "format": "json",
            "limit": 1,
            "countrycodes": "us",
        }
        response = requests.get(
            cls.BASE_URL,
            params=params,
            headers={"User-Agent": "fuel-route-api"},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        if not data:
            msg = f"Location not found: {location}"
            raise ValueError(msg)
        return float(data[0]["lat"]), float(data[0]["lon"])
