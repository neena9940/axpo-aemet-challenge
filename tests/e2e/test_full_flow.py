import pytest
import httpx
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch
from app.main import app

# 1. Fake raw data from AEMET (simulating what the S3 bucket returns)
MOCK_RAW_DATA = [
    {"nombre": "JCI Estacion meteorologica", "fhora": "2023-12-01T00:00:00Z", "temp": 1.0, "pres": 100.0, "vel": 5.0},
    {"nombre": "JCI Estacion meteorologica", "fhora": "2023-12-01T00:10:00Z", "temp": 3.0, "pres": 102.0, "vel": 7.0},
]

# Save the original get method so we can call it for non-AEMET URLs
original_get = httpx.AsyncClient.get


async def mock_http_get(self, url, **kwargs):
    # If it's the AEMET metadata endpoint
    if "/antartida/datos/" in url:
        class MockResponse:
            status_code = 200

            def raise_for_status(self): pass

            def json(self):
                return {"estado": 200, "datos": "http://fake-s3-bucket.com/data.json"}

        return MockResponse()

    # If it's the fake S3 bucket endpoint
    elif "fake-s3-bucket.com" in url:
        class MockResponse:
            status_code = 200

            def raise_for_status(self): pass

            def json(self):
                return MOCK_RAW_DATA

        return MockResponse()

    # Otherwise, let the real httpx handle it (this fixes the test client!)
    else:
        return await original_get(self, url, **kwargs)


@pytest.mark.asyncio
async def test_e2e_full_flow_with_cache():
    """
    Tests the entire pipeline: API -> Service -> Client (Two-step fetch) -> Cache -> Engine.
    """
    # Mock the actual HTTP network call
    with patch("httpx.AsyncClient.get", new=mock_http_get):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            # --- FIRST REQUEST (Cache MISS) ---
            response1 = await client.get(
                "/weather",
                params={
                    "start": "2023-12-01T00:00:00",
                    "end": "2023-12-01T01:00:00",
                    "station": ["89064"],
                    "aggregation": "hourly"
                }
            )

            assert response1.status_code == 200
            data1 = response1.json()

            # Verify the engine calculated the mean correctly (1.0 + 3.0) / 2 = 2.0
            assert data1["results"][0]["data"][0]["temperature"] == 2.0

            # --- SECOND REQUEST (Cache HIT) ---
            # We make the exact same request. The client should read from the disk cache
            # and NOT call the mocked network function again.
            response2 = await client.get(
                "/weather",
                params={
                    "start": "2023-12-01T00:00:00",
                    "end": "2023-12-01T01:00:00",
                    "station": ["89064"],
                    "aggregation": "hourly"
                }
            )

            assert response2.status_code == 200
            assert response2.json() == data1  # Exact same result