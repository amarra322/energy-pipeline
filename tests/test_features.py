import pandas as pd
import pytest
from energy_pipeline import features


def _sample_daily(n_days: int = 30) -> pd.DataFrame:
    dates = pd.date_range("2025-01-01", periods=n_days, freq="D").date
    mean_mw = [3000.0 + 10.0 * i for i in range(n_days)]
    return pd.DataFrame(
        {
            "date": dates,
            "mean_temperature_c": [5.0] * n_days,
            "mean_mw": mean_mw,
        }
    )


def test_build_daily_features_lags_and_first_row():
    daily = _sample_daily(30)
    built = features.build_daily_features(daily)

    assert str(built.loc[0, "date"]) == "2025-01-08"
    assert built.loc[0, "mean_mw_lag1"] == pytest.approx(3060.0)
    assert built.loc[0, "mean_mw_lag7"] == pytest.approx(3000.0)


def test_time_split_order():
    daily = _sample_daily(30)
    built = features.build_daily_features(daily)
    train, test = features.time_split(built, test_days=5)

    assert train["date"].max() < test["date"].min()


def test_make_target_single_class_raises():
    train = pd.DataFrame({"mean_mw": [100.0, 110.0, 120.0, 130.0, 200.0]})
    test = pd.DataFrame({"mean_mw": [105.0, 115.0]})

    with pytest.raises(ValueError):
        features.make_target(train, test)