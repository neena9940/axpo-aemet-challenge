from datetime import datetime
from typing import List, Dict, Any
from app.client import aemet_client
from app.engine import process_station_data
from app.logger import logger


async def get_weather_data(
        stations: List[str],
        start: datetime,
        end: datetime,
        aggregation: str,
        fields: List[str] | None = None  # <-- Add this
) -> Dict[str, Any]:
    results = []
    for station_id in stations:
        # Fetch raw data (uses cache automatically)
        raw_data = await aemet_client.get_antarctica_data(station_id, start, end)

        # Pass fields to the engine  # Transform data
        processed_data = process_station_data(raw_data, aggregation, fields)

        # Extract station name
        station_name = raw_data[0].get('nombre', station_id) if raw_data else station_id
        results.append({"station": station_name, "data": processed_data})

    return {"aggregation": aggregation, "results": results}

