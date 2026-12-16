from datetime import UTC, datetime, timedelta

import pandas as pd

from energy_pipeline import monitoring
from energy_pipeline.monitoring import completeness, freshness


def hourly(start: str, hours: int) -> pd.DataFrame:
    return pd.DataFrame({"timestamp": pd.date_range(start, periods=hours, freq="1h", tz="UTC")})


def test_freshness_ok_when_recent():
    table = hourly("2026-01-01", 24)  # last row: 1 January, 23:00
    result = freshness(table, now=datetime(2026, 1, 2, 11, 0, tzinfo=UTC))
    assert result["age_hours"] == 12.0
    assert result["ok"]


def test_freshness_stale_when_nine_days_old():
    table = hourly("2026-01-01", 24)  # last row: 1 January, 23:00
    result = freshness(table, now=datetime(2026, 1, 10, 23, 0, tzinfo=UTC))
    assert result["age_hours"] > monitoring.MAX_AGE_HOURS
    assert not result["ok"]


def test_completeness_reports_48_missing_hours():
    table = hourly("2026-01-01", 40 * 24)
    gap_start = pd.Timestamp("2026-02-07 00:00:00", tz="UTC")
    gap_end = gap_start + timedelta(hours=48)
    trimmed = table[(table["timestamp"] < gap_start) | (table["timestamp"] >= gap_end)]
    result = completeness(trimmed, days=30)
    assert result["missing_hours"] == 48


def test_failed_checks_freshness_vs_drift_only():
    stale_summary = {
        "freshness": {"ok": False, "age_hours": 168.0},
        "completeness": {"ok": True, "missing_hours": 0},
        "drift": {"temperature_c": {"drifted": True}},
    }
    problems_stale = monitoring.failed_checks(stale_summary)
    assert len(problems_stale) == 1
    assert problems_stale[0].startswith("data is stale")

    drift_only_summary = {
        "freshness": {"ok": True, "age_hours": 6.0},
        "completeness": {"ok": True, "missing_hours": 0},
        "drift": {"temperature_c": {"drifted": True}},
    }
    assert monitoring.failed_checks(drift_only_summary) == []
