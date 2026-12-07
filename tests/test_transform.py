import pandas as pd

from energy_pipeline.transform import clean_weather
from energy_pipeline.transform import clean_consumption


def raw_consumption(rows):
    """rows: list of (date_heure, nature, consommation)."""
    df = pd.DataFrame(rows, columns=["date_heure", "nature", "consommation"])
    for column in ["thermique", "eolien", "solaire", "hydraulique"]:
        df[column] = 10
    return df


def test_clean_consumption_averages_within_the_hour():
    raw = raw_consumption(
        [
            ("2025-01-01T00:00:00+00:00", "Données définitives", 3000),
            ("2025-01-01T00:30:00+00:00", "Données définitives", 4000),
        ]
    )
    assert clean_consumption(raw).loc[0, "consumption_mw"] == 3500.0


def test_clean_consumption_prefers_consolidated():
    raw = raw_consumption(
        [
            ("2025-01-01T00:00:00+00:00", "Données temps réel", 9999),
            ("2025-01-01T00:00:00+00:00", "Données consolidées", 3000),
        ]
    )
    result = clean_consumption(raw)
    assert len(result) == 1
    assert result.loc[0, "consumption_mw"] == 3000.0


def test_clean_consumption_converts_text_numbers():
    raw = raw_consumption(
        [
            ("2025-01-01T00:00:00+00:00", "Données définitives", "3000"),
        ]
    )
    result = clean_consumption(raw)
    assert result.loc[0, "consumption_mw"] == 3000.0

def test_clean_weather_negative_wind():
    # Crée un faux DataFrame de test avec une valeur de vent négative (-5.0)
    raw_data = pd.DataFrame({
        "time": ["2023-01-01T00:00:00Z", "2023-01-01T01:00:00Z"],
        "temperature_2m": [10.0, 15.0],
        "wind_speed_10m": [-5.0, 10.0],  # Le premier est négatif
        "relative_humidity_2m": [80.0, 85.0]
    })
    
    cleaned = clean_weather(raw_data)
    
    # Le vent négatif doit avoir été supprimé, il ne doit rester qu'une seule ligne
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["wind_kmh"] == 10.0