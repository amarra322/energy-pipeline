import pandas as pd
import pandera.errors
import pytest

from energy_pipeline import validate


def test_validate_hourly_accepts_valid_data():
    valid_df = pd.DataFrame(
        {
            "timestamp": pd.date_range("2025-01-01", periods=3, freq="h", tz="UTC"),
            "consumption_mw": [1000.0, 1100.0, 1200.0],
            "solar_mw": [50.0, 60.0, 70.0],
            "wind_mw": [20.0, 25.0, 30.0],
            "thermal_mw": [200.0, 210.0, 220.0],
            "hydro_mw": [150.0, 150.0, 150.0],
            "temperature_c": [15.0, 16.0, 17.0],
            "wind_kmh": [10.0, 12.0, 11.0],
            "humidity_pct": [50.0, 55.0, 60.0],
        }
    )
    result = validate.validate_hourly(valid_df)
    assert len(result) == 3


def test_validate_hourly_rejects_invalid_consumption():
    invalid_df = pd.DataFrame(
        {
            "timestamp": pd.date_range("2025-01-01", periods=3, freq="h", tz="UTC"),
            "consumption_mw": [1000.0, -50.0, 1200.0],  # Valeur négative interdite
            "solar_mw": [50.0, 60.0, 70.0],
            "wind_mw": [20.0, 25.0, 30.0],
            "thermal_mw": [200.0, 210.0, 220.0],
            "hydro_mw": [150.0, 150.0, 150.0],
            "temperature_c": [15.0, 16.0, 17.0],
            "wind_kmh": [10.0, 12.0, 11.0],
            "humidity_pct": [50.0, 55.0, 60.0],
        }
    )
    with pytest.raises(pandera.errors.SchemaErrors):
        validate.validate_hourly(invalid_df)
