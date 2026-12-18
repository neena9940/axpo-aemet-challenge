import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from unittest.mock import patch

# Synthetic data to feed the engine
MOCK_RAW_DATA = [
    {"nombre": "TEST STATION", "fhora": "2023-12-01T00:00:00Z", "temp": 1.0, "pres": 100.0, "vel": 5.0},
    {"nombre": "TEST STATION", "fhora": "2023-12-01T00:10:00Z", "temp": 2.0, "pres": 101.0, "vel": 6.0},
]


@pytest.mark.asyncio
async def test_weather_endpoint_hourly():
    # Mock the AemetClient so we don't hit the real API
    with patch("app.service.aemet_client.get_antarctica_data", return_value=MOCK_RAW_DATA):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            response = await ac.get(
                "/weather",
                params={
                    "start": "2023-12-01T00:00:00",
                    "end": "2023-12-01T01:00:00",
                    "station": ["89064"],
                    "aggregation": "hourly"
                }
            )

            assert response.status_code == 200
            data = response.json()

            assert data["aggregation"] == "hourly"
            assert len(data["results"]) == 1
            assert data["results"][0]["station"] == "TEST STATION"
            # Check that we got one hourly bucket
            assert len(data["results"][0]["data"]) == 1
            assert data["results"][0]["data"][0]["temperature"] == 1.5  # Mean of 1.0 and 2.0


@pytest.mark.asyncio
async def test_weather_endpoint_with_fields_filter():
    with patch("app.service.aemet_client.get_antarctica_data", return_value=MOCK_RAW_DATA):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            response = await ac.get(
                "/weather",
                params={
                    "start": "2023-12-01T00:00:00",
                    "end": "2023-12-01T01:00:00",
                    "station": ["89064"],
                    "aggregation": "none",
                    "fields": ["temperature"]  # Only ask for temp
                }
            )

            assert response.status_code == 200
            data = response.json()

            point = data["results"][0]["data"][0]

            # The requested field must be present and correct
            assert "temperature" in point
            assert point["temperature"] == 1.0

            # Unrequested fields are present in the schema but set to None (Pydantic default)
            # This ensures a consistent JSON structure for the client.
            assert point.get("pressure") is None
            assert point.get("wind_speed") is None