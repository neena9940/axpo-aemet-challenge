import pandas as pd
from zoneinfo import ZoneInfo
from typing import List, Dict, Any

MADRID_TZ = ZoneInfo("Europe/Madrid")

FIELD_MAP = {
    "temp": "temperature",
    "pres": "pressure",
    "vel": "wind_speed",
}
NUMERIC_FIELDS = ["temperature", "pressure", "wind_speed"]


def process_station_data(
        raw_data: List[Dict[str, Any]],
        aggregation: str,
        fields: List[str] | None = None
) -> List[Dict[str, Any]]:
    if not raw_data:
        return []

    df = pd.DataFrame(raw_data)
    # 1. fhora is UTC (trailing 'Z'); convert to Europe/Madrid (req. #6)
    df["datetime"] = pd.to_datetime(df["fhora"], utc=True).dt.tz_convert(MADRID_TZ)

    # 2. Rename source fields to the contract (req. #5)
    df = df.rename(columns=FIELD_MAP)

    # Filter columns based on requested fields (Req #4d)
    if fields:
        # Only keep datetime + requested fields
        cols_to_keep = ["datetime"] + [f for f in fields if f in NUMERIC_FIELDS]
    else:
        # Keep all numeric fields
        cols_to_keep = ["datetime"] + NUMERIC_FIELDS

    # 3. Keep ONLY datetime + the numeric fields
    df = df[[c for c in cols_to_keep if c in df.columns]]

    # 4. AEMET sends missing values as the STRING "NaN" -> normalize to real NaN
    df = df.replace("NaN", None)
    for col in NUMERIC_FIELDS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 5. Time index, sorted
    df = df.set_index("datetime").sort_index()

    # 6. Aggregate
    if aggregation == "hourly":
        # Hourly bins on local time — resample('h') is correct
        df = df.resample("h", label="left", closed="left").mean()
    elif aggregation in ("daily", "monthly"):
        # CRITICAL FIX: resample('D') bins on UTC midnight, not local midnight.
        # We must group by the LOCAL calendar day/month (req. #6b/#6d).
        # Convert to Madrid time, then group by local date or month.
        local_index = df.index.tz_convert(MADRID_TZ)

        if aggregation == "daily":
            # Group by local date (midnight in Madrid time)
            local_dates = local_index.normalize()  # Sets time to 00:00:00 in Madrid TZ
            df = df.groupby(local_dates)[NUMERIC_FIELDS].mean()
        else:  # monthly
            # Group by local calendar month
            local_months = local_index.to_period("M").to_timestamp("M").tz_localize(MADRID_TZ)
            df = df.groupby(local_months)[NUMERIC_FIELDS].mean()

    # 7. Emit ISO-8601 with offset; empty bucket -> null (req. #7b)
    results = []
    for idx, row in df.iterrows():
        dt_str = idx.strftime("%Y-%m-%dT%H:%M:%S%z")
        dt_str = dt_str[:-2] + ":" + dt_str[-2:]  # +0100 -> +01:00
        record = {"datetime": dt_str}
        for col in df.columns:
            val = row[col]
            record[col] = None if pd.isna(val) else round(float(val), 2)
        results.append(record)

    return results