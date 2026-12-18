from fastapi import FastAPI, Query
from datetime import datetime
from zoneinfo import ZoneInfo
from app.service import get_weather_data
from app.models import WeatherResponse, AggregationType
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware
import os
from app.config import settings

# Fail fast if the user forgot to set their API key
if not settings.AEMET_API_KEY or settings.AEMET_API_KEY == "your_personal_api_key_here":
    raise RuntimeError(
        "❌ Missing AEMET_API_KEY! Create a .env file with your real AEMET API key. "
        "See README → Backend Setup."
    )

app = FastAPI(title="Axpo AEMET Weather API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MADRID_TZ = ZoneInfo("Europe/Madrid")

@app.get("/weather", response_model=WeatherResponse)
async def get_weather(
    start: datetime,
    end: datetime,
    station: list[str] = Query(..., min_length=1),
    aggregation: AggregationType = "none",
    fields: Optional[list[str]] = Query(None)
):
    # Requirement #4a: If no offset, assume Europe/Madrid
    if start.tzinfo is None:
        start = start.replace(tzinfo=MADRID_TZ)
    if end.tzinfo is None:
        end = end.replace(tzinfo=MADRID_TZ)

    # Convert to UTC for the AEMET API (which expects UTC)
    start_utc = start.astimezone(ZoneInfo("UTC"))
    end_utc = end.astimezone(ZoneInfo("UTC"))

    return await get_weather_data(station, start_utc, end_utc, aggregation, fields)