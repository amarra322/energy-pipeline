# Energy Pipeline

Ce projet permet de nettoyer et de combiner les données de consommation électrique de la région PACA avec les données météo de Marseille pour analyser l'impact du climat sur l'énergie.

## Sources de données
- Consommation électrique : Open Data ODRÉ (éCO2mix régional, relevés toutes les 15/30 min).
- Météo : Open-Meteo (température, vent et humidité à Marseille).

Les fichiers bruts utilisés pour tester le projet sont déjà inclus dans le dossier `data/frozen/`.

## Installation

### Option 1 : Avec uv (recommandé)
```bash
git clone [https://github.com/amarra322/energy-pipeline.git](https://github.com/amarra322/energy-pipeline.git)
cd energy-pipeline
uv sync
```



## Tester le projet

1. Lancer les tests unitaires :
```bash
uv run pytest -v
```

2. Vérifier le style et le formatage du code :
```bash
uv run ruff check
```

3. Tester le pipeline sur les données réelles (aperçu du tableau final) :
```bash
uv run python -c "import pandas as pd; from energy_pipeline.config import load_config; from energy_pipeline.transform import clean_consumption, clean_weather, build_hourly_table; config = load_config(); cons = pd.read_csv(config.data_dir / 'frozen' / 'consumption_paca.csv', sep=';'); weather = pd.read_csv(config.data_dir / 'frozen' / 'weather_marseille.csv'); print(build_hourly_table(clean_consumption(cons), clean_weather(weather)).head(5))"
```


## Description des colonnes de sortie
- timestamp : Date et heure UTC de la mesure horaire
- consumption_mw : Consommation électrique moyenne en MW
- solar_mw : Production d'énergie solaire moyenne en MW
- wind_mw : Production d'énergie éolienne moyenne en MW
- hydro_mw : Production d'énergie hydraulique moyenne en MW
- thermal_mw : Production d'énergie thermique moyenne en MW
- temperature_c : Température extérieure en degrés Celsius
- wind_kmh : Vitesse du vent en km/h
- humidity_pct : Humidité relative en pourcentage
tp2

## Pipeline

```text
  ingest (frozen / API)
         │
         ▼
  validate_consumption
         │
         ▼
     transform
         │
         ▼
   merge_with_existing
         │
         ▼
   validate_hourly
         │
         ▼
  energy_hourly.parquet

uv run python -m energy_pipeline.pipeline --source frozen
uv run python -m energy_pipeline.pipeline --source api --days 10
The pipeline is idempotent and can be re-run safely any number of times.

tp3
![tests](https://github.com/amarra322/energy-pipeline/actions/workflows/tests.yml/badge.svg)

## Automation

- **On every push (and pull request):** The `tests` workflow (`.github/workflows/tests.yml`) runs automatically to set up `uv` and dependencies (`uv sync --locked`), check linting (`uv run ruff check`), check formatting (`uv run ruff format --check`), and run the test suite (`uv run pytest`).
- **Daily schedule:** The `refresh data` workflow (`.github/workflows/refresh.yml`) runs every day at **05:17 UTC** (`cron: "17 5 * * *"`)—and can also be triggered manually via `workflow_dispatch`—to refresh the last 10 days of data, validate it, and commit `data/processed/energy_hourly.parquet` if new data is available.
- **Where to see results:** Check the **Actions** tab on GitHub to view workflow run statuses and step logs, and check `main` (and `data/processed/energy_hourly.parquet`) for committed data updates.

## Application

Start the web application:

uv run streamlit run app/streamlit_app.py

## Monitoring

Data monitoring (`python -m energy_pipeline.monitoring`) checks:

* **Freshness:** age of the most recent row; fails if older than **72 hours**.
* **Completeness:** share of missing hours over the last **30 days**; fails if greater than **2%** of expected hours.
* **Drift:** distribution shift on monitored columns (`consumption_mw`, `temperature_c`, `wind_kmh`, `humidity_pct`, `solar_mw`) using Wasserstein distance in Evidently; reported in `reports/monitoring.json` and `reports/monitoring.html` without blocking the workflow.