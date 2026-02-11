## Assumptions

### Vehicle Assumptions

- The vehicle starts the trip with a full tank.
- Maximum driving range: 500 miles.
- Fuel efficiency: 10 miles per gallon (mpg).
- Maximum tank capacity: 50 gallons (500 / 10).

### Fuel Strategy Assumptions

- The vehicle only refuels when necessary.
- When refueling is required, the system selects the most cost-effective fuel station available within range.
- The vehicle never exceeds its maximum tank capacity.
- Fuel cost is calculated only for gallons actually purchased during the trip.

### Routing Assumptions

- Routing is performed using a free OSRM API.
- Only one routing API call is made per request.
- Geometry returned is simplified GeoJSON LineString.

### Data Assumptions

- Fuel prices are imported from the provided CSV file.
- Duplicate stations are consolidated by OPIS Truckstop ID.
- Geocoding is performed on demand, not during bulk import.

## Setup and Run with uv

### 1. Install dependencies

```bash
uv sync
```

### 2. Apply database migrations

```bash
uv run python manage.py migrate
```

### 3. Import fuel prices from CSV

```bash
uv run python manage.py import_fuel_prices
```

### 4. Start the API server

```bash
uv run python manage.py runserver
```

### 5. Test the endpoint

`POST /api/route-plan/`

Example body:

```json
{
  "start": "Miami, FL",
  "finish": "Orlando, FL"
}
```
