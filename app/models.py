from pydantic import BaseModel
from typing import Optional, List, Literal

# --- Type Aliases for Strict Validation ---
# This ensures the 'aggregation' parameter can ONLY be one of these four strings.(like: Enum)
AggregationType = Literal["none", "hourly", "daily", "monthly"]


# --- Response Models ---

class WeatherDataPoint(BaseModel):
    """A single weather measurement or an aggregated time bucket."""
    # ISO 8601 string with offset, e.g., "2026-10-25T02:00:00+02:00"
    datetime: str

    # Optional[float] = None ensures Requirement #7b: "a bucket with no values returns null for that field."
    temperature: Optional[float] = None
    pressure: Optional[float] = None
    wind_speed: Optional[float] = None


class StationResult(BaseModel):
    """The data payload for a single requested station."""
    station: str
    data: List[WeatherDataPoint]


class WeatherResponse(BaseModel):
    """The top-level structure of our API's JSON response."""
    aggregation: AggregationType
    results: List[StationResult]