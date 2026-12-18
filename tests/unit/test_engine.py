import pytest
from app.engine import process_station_data

def _rows(times_utc, temp):
    return [{"nombre": "T", "fhora": t, "temp": temp, "pres": 1.0, "vel": 1.0}
            for t in times_utc]

def _labels(out):
    return [r["datetime"] for r in out]

def test_hourly_dst_fall_back_oct_2026():
    # one reading per local hour across the 03:00->02:00 fall-back
    rows = _rows([
        "2026-10-24T23:00:00Z",  # 01:00 CEST
        "2026-10-25T00:00:00Z",  # 02:00 CEST
        "2026-10-25T01:00:00Z",  # 02:00 CET  (second 02:00)
        "2026-10-25T02:00:00Z",  # 03:00 CET
    ], 1.0)
    assert _labels(process_station_data(rows, "hourly")) == [
        "2026-10-25T01:00:00+02:00",
        "2026-10-25T02:00:00+02:00",
        "2026-10-25T02:00:00+01:00",
        "2026-10-25T03:00:00+01:00",
    ]

def test_hourly_dst_spring_forward_mar_2026():
    rows = _rows(["2026-03-29T00:00:00Z", "2026-03-29T01:00:00Z"], 1.0)
    out = _labels(process_station_data(rows, "hourly"))
    assert "2026-03-29T01:00:00+01:00" in out
    assert "2026-03-29T03:00:00+02:00" in out
    assert not any("T02:00:00" in s for s in out)   # 02:00 bucket must NOT exist

def test_daily_oct_2026_is_one_25h_row():
    # Data strictly within the local day (02:00 CEST to 22:00 CET)
    # Avoids the 23:00Z boundary which spills into the next day
    rows = _rows([f"2026-10-25T{h:02d}:00:00Z" for h in range(0, 22)], 1.0)
    out = _labels(process_station_data(rows, "daily"))
    assert out == ["2026-10-25T00:00:00+02:00"]

def test_daily_mar_2026_is_one_23h_row():
    # Data strictly within the local day (02:00 CET to 23:00 CEST)
    # Avoids the 22:00Z boundary which spills into the next day
    rows = _rows([f"2026-03-29T{h:02d}:00:00Z" for h in range(1, 22)], 1.0)
    out = _labels(process_station_data(rows, "daily"))
    assert out == ["2026-03-29T00:00:00+01:00"]