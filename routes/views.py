from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from routes.models import FuelStation as FuelStationModel
from routes.services.fuel_optimizer import FuelOptimizer, FuelStation
from routes.services.routing_service import RoutingService


class RouteOptimizationView(APIView):
    """
    POST /api/route-plan/

    Body:
    {
        "start": "Miami, FL",
        "finish": "Orlando, FL"
    }
    """

    def post(self, request: Request) -> Response:
        start = request.data.get("start")
        finish = request.data.get("finish")
        if not start or not finish:
            return Response(
                {"error": "start and finish are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # Get route from OSRM
        route_data = RoutingService.get_route(start=start, finish=finish)
        distance_miles = route_data["distance_miles"]
        geometry = route_data["geometry"]["coordinates"]
        # Load stations and optimize fuel stops
        stations = [
            FuelStation(
                name=station.name,
                latitude=station.latitude,
                longitude=station.longitude,
                price_per_gallon=float(station.price_per_gallon),
            )
            for station in FuelStationModel.objects.exclude(
                latitude__isnull=True,
            ).exclude(
                longitude__isnull=True,
            )
        ]
        if not stations:
            return Response(
                {"error": "No geocoded fuel stations available"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        optimizer = FuelOptimizer(fuel_stations=stations)
        optimization_result = optimizer.optimize(
            distance_miles=distance_miles,
            route_coordinates=geometry,
        )
        return Response(
            {
                "route": {
                    "distance_miles": distance_miles,
                    "duration_minutes": route_data["duration_minutes"],
                    "geometry": route_data["geometry"],
                },
                "fuel_stops": optimization_result["fuel_stops"],
                "total_fuel_cost": optimization_result["total_fuel_cost"],
            },
            status=status.HTTP_200_OK,
        )
