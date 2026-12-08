# Pipeline Sensor Data Dashboard

A Python data-analysis and visualization project that simulates operational
sensor data from an energy pipeline network, cleans it, computes summary
statistics, flags anomalies, and serves an interactive dashboard with a
downloadable report.

Built as a portfolio project demonstrating **Python + pandas + data
analysis + visualization + reporting** — core skills for operational /
analytics roles in energy infrastructure.

---

## Features

- **Synthetic data generation** — 30 days of hourly readings for 3 pipelines
  across 3 sensor types (pressure, flow rate, temperature), with realistic
  daily seasonality, noise, and injected anomalies (~2%).
- **Data cleaning** — type validation, duplicate removal, gap handling,
  out-of-range detection.
- **Analytics** — per-sensor summary stats (mean, min, max, std, percentiles),
  rolling averages, and anomaly flagging.
- **Dashboard (Streamlit + Plotly)** — trend charts per pipeline/sensor,
  anomaly overlays, KPI cards, and filters.
- **Reporting** — one-click download of the cleaned + flagged dataset as
  CSV or Excel.

---

## Project Structure

```text
pipeline-dashboard/
|-- .gitignore
|-- README.md
|-- requirements.txt
|-- data/
|   `-- .gitkeep
|-- reports/
|   `-- .gitkeep
`-- src/
    |-- __init__.py
    |-- simulate_data.py
    |-- clean_data.py
    |-- analyze.py
    `-- app.py
```

---

## Quickstart

```bash
# 1. Setup
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Generate simulated data
python -m src.simulate_data

# 3. (coming days) run the dashboard
streamlit run src/app.py