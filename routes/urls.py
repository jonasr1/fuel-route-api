from django.urls import path

from routes.views import RouteOptimizationView

urlpatterns = [
    path("route-plan/", RouteOptimizationView.as_view(), name="route-plan"),
]
