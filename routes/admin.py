from django.contrib import admin

from routes.models import FuelStation


@admin.register(FuelStation)
class RoutesAdmin(admin.ModelAdmin):
    list_display = (
        "opis_id",
        "name",
        "address",
        "city",
        "state",
        "latitude",
        "longitude",
        "price_per_gallon",
    )
