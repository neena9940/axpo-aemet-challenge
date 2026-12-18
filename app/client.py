import httpx
import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from app.config import settings
from app.logger import logger

CACHE_DIR = Path(".aemet_cache")
CACHE_DIR.mkdir(exist_ok=True)
CACHE_TTL_HOURS = 1


def _get_cache_key(station: str, start: datetime, end: datetime) -> str:
    start_str = start.strftime("%Y-%m-%dT%H:%M:%S")
    end_str = end.strftime("%Y-%m-%dT%H:%M:%S")
    raw_key = f"{station}_{start_str}_{end_str}"
    return hashlib.md5(raw_key.encode()).hexdigest()


def get_cached_data(station: str, start: datetime, end: datetime) -> list | None:
    cache_key = _get_cache_key(station, start, end)
    cache_file = CACHE_DIR / f"{cache_key}.json"

    if not cache_file.exists():
        return None

    file_age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
    if file_age > timedelta(hours=CACHE_TTL_HOURS):
        return None

    logger.info(f"Cache HIT for {station}")
    with open(cache_file, "r") as f:
        return json.load(f)


def save_to_cache(station: str, start: datetime, end: datetime, data: list):
    cache_key = _get_cache_key(station, start, end)
    cache_file = CACHE_DIR / f"{cache_key}.json"
    with open(cache_file, "w") as f:
        json.dump(data, f)
    logger.info(f"Cache MISS - Saved new data for {station}")


class AemetClient:
    def __init__(self):
        self.api_key = settings.AEMET_API_KEY
        self.base_url = settings.AEMET_BASE_URL

    async def get_antarctica_data(self, station_id: str, start: datetime, end: datetime) -> list:
        # 1. Check Cache
        cached = get_cached_data(station_id, start, end)
        if cached is not None:
            return cached

        # 2. Fetch from API
        # Note: AEMET requires the "UTC" suffix literally in the string
        fecha_ini = start.strftime("%Y-%m-%dT%H:%M:%SUTC")
        fecha_fin = end.strftime("%Y-%m-%dT%H:%M:%SUTC")
        endpoint = f"/antartida/datos/fechaini/{fecha_ini}/fechafin/{fecha_fin}/estacion/{station_id}"
        url = f"{self.base_url}{endpoint}"

        logger.info(f"Requesting data for station {station_id} from {fecha_ini} to {fecha_fin}")

        async with httpx.AsyncClient() as client:
            # Step 1: Get Metadata
            try:
                response = await client.get(url, headers={"api_key": self.api_key})
                response.raise_for_status()  # Crash if 404/500
                metadata = response.json()
            except Exception as e:
                logger.error(f"Failed to fetch metadata: {e}")
                raise

            # CRITICAL FIX: AEMET returns "200" (string) or 200 (int). Handle both.
            if str(metadata.get("estado")) != "200":
                error_msg = metadata.get("descripcion", "Unknown error")
                logger.error(f"AEMET API Error: {error_msg}")
                raise Exception(f"AEMET Error: {error_msg}")

            data_url = metadata.get("datos")
            if not data_url:
                raise Exception("No data URL returned from AEMET")

            # Step 2: Get Actual Data
            try:
                # The data URL is a direct link to the JSON file, no API key needed usually
                data_response = await client.get(data_url)
                data_response.raise_for_status()
                fresh_data = data_response.json()
            except Exception as e:
                logger.error(f"Failed to fetch data from S3 URL: {e}")
                raise

            # 3. Save to Cache
            save_to_cache(station_id, start, end, fresh_data)
            return fresh_data


aemet_client = AemetClient()