from dataclasses import dataclass

from routes.services.geo_utils import haversine_distance


@dataclass
class FuelStation:
    name: str
    latitude: float
    longitude: float
    price_per_gallon: float


class FuelOptimizer:
    MAX_RANGE_MILES = 500.0
    MPG = 10.0

    def __init__(self, fuel_stations: list[FuelStation]) -> None:
        self.fuel_stations = fuel_stations

    def optimize(
        self,
        distance_miles: float,
        route_coordinates: list[list[float]],
    ) -> dict:
        if distance_miles <= 0:
            return {"fuel_stops": [], "total_fuel_cost": 0.0}
        breakpoints = self.find_range_breakpoints(
            coordinates=route_coordinates,
            max_range=self.MAX_RANGE_MILES,
        )
        fuel_stops: list[dict] = []
        total_cost = 0.0
        # Initial fuel from origin (if trip <= range, this is the only purchase).
        initial_leg_miles = min(distance_miles, self.MAX_RANGE_MILES)
        total_cost += self._miles_to_gallons(initial_leg_miles) * self._average_price()
        remaining_after_initial = max(0.0, distance_miles - self.MAX_RANGE_MILES)
        for lat, lon in breakpoints:
            station = self.find_cheapest_station_near(lat=lat, lon=lon)
            if station is None:
                station = self._cheapest_overall_station()
                if station is None:
                    continue
            leg_miles = min(remaining_after_initial, self.MAX_RANGE_MILES)
            if leg_miles <= 0:
                break
            gallons = self._miles_to_gallons(leg_miles)
            cost = gallons * station.price_per_gallon
            total_cost += cost
            remaining_after_initial -= leg_miles
            fuel_stops.append(
                {
                    "station_name": station.name,
                    "latitude": station.latitude,
                    "longitude": station.longitude,
                    "price_per_gallon": station.price_per_gallon,
                    "gallons": round(gallons, 3),
                    "fuel_cost": round(cost, 2),
                },
            )
        return {
            "fuel_stops": fuel_stops,
            "total_fuel_cost": round(total_cost, 2),
        }

    def find_range_breakpoints(
        self,
        coordinates: list[list[float]],
        max_range: float = MAX_RANGE_MILES,
    ) -> list[tuple[float, float]]:
        """
        Return (lat, lon) points where the tank would reach max range.
        Uses linear interpolation inside each route segment for better precision.
        """
        if len(coordinates) < 2:
            return []
        breakpoints: list[tuple[float, float]] = []
        miles_since_refuel = 0.0
        for i in range(1, len(coordinates)):
            start_lon, start_lat = coordinates[i - 1]
            end_lon, end_lat = coordinates[i]
            current_start_lat = start_lat
            current_start_lon = start_lon
            segment_miles = haversine_distance(
                current_start_lat,
                current_start_lon,
                end_lat,
                end_lon,
            )
            while segment_miles > 0 and miles_since_refuel + segment_miles >= max_range:
                miles_to_break = max_range - miles_since_refuel
                ratio = miles_to_break / segment_miles
                break_lat = current_start_lat + (end_lat - current_start_lat) * ratio
                break_lon = current_start_lon + (end_lon - current_start_lon) * ratio
                breakpoints.append((break_lat, break_lon))
                current_start_lat = break_lat
                current_start_lon = break_lon
                miles_since_refuel = 0.0
                segment_miles = haversine_distance(
                    current_start_lat,
                    current_start_lon,
                    end_lat,
                    end_lon,
                )
            miles_since_refuel += segment_miles
        return breakpoints

    def find_cheapest_station_near(
        self,
        lat: float,
        lon: float,
        radius_miles: float = 50,
    ) -> FuelStation | None:
        cheapest: FuelStation | None = None
        cheapest_price = float("inf")
        for station in self.fuel_stations:
            distance = haversine_distance(
                lat,
                lon,
                station.latitude,
                station.longitude,
            )
            if distance <= radius_miles and station.price_per_gallon < cheapest_price:
                cheapest = station
                cheapest_price = station.price_per_gallon
        return cheapest

    def _average_price(self) -> float:
        if not self.fuel_stations:
            return 0.0
        prices = [station.price_per_gallon for station in self.fuel_stations]
        return sum(prices) / len(prices)

    def _cheapest_overall_station(self) -> FuelStation | None:
        if not self.fuel_stations:
            return None
        return min(self.fuel_stations, key=lambda station: station.price_per_gallon)

    def _miles_to_gallons(self, miles: float) -> float:
        return miles / self.MPG
