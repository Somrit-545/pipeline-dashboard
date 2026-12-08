"""
Simulate realistic pipeline sensor data (pressure, flow rate, temperature)
for multiple pipelines over a configurable time window.

Output: data/sensor_data.csv
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
SEED = 42
DAYS = 30
START = datetime(2024, 1, 1, 0, 0, 0)

PIPELINES = ["PL-001", "PL-002", "PL-003"]

# Baseline + realistic range per sensor type
SENSOR_CONFIG = {
    "pressure": {
        "base": 850.0,        # kPa
        "daily_amp": 25.0,
        "noise_std": 8.0,
        "min_valid": 600.0,
        "max_valid": 1100.0,
        "unit": "kPa",
    },
    "flow_rate": {
        "base": 1200.0,       # m3/h
        "daily_amp": 90.0,
        "noise_std": 25.0,
        "min_valid": 800.0,
        "max_valid": 1600.0,
        "unit": "m3/h",
    },
    "temperature": {
        "base": 45.0,         # °C
        "daily_amp": 4.0,
        "noise_std": 1.2,
        "min_valid": 25.0,
        "max_valid": 70.0,
        "unit": "C",
    },
}

ANOMALY_RATE = 0.02       # ~2% of readings are anomalies
OUTPUT_PATH = os.path.join("data", "sensor_data.csv")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _build_timestamp_index(days: int, start: datetime) -> pd.DatetimeIndex:
    """Hourly timestamps for `days` days starting at `start`."""
    return pd.date_range(start=start, periods=days * 24, freq="h")


def _seasonal_component(ts: pd.DatetimeIndex, amp: float) -> np.ndarray:
    """Daily sine wave (period = 24h) plus a small multi-day drift."""
    hours = (ts - ts[0]).total_seconds().values / 3600.0
    daily = amp * np.sin(2 * np.pi * hours / 24.0)
    drift = 0.3 * amp * np.sin(2 * np.pi * hours / (24.0 * 7.0))
    return daily + drift


def _inject_anomalies(
    values: np.ndarray,
    rng: np.random.Generator,
    min_valid: float,
    max_valid: float,
    rate: float,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Randomly corrupt ~`rate` fraction of readings with one of:
      - spike (above max_valid)
      - drop (below min_valid)
      - stuck value (repeat previous value for a short run)

    Returns (corrupted_values, is_anomaly_mask).
    """
    n = len(values)
    mask = np.zeros(n, dtype=bool)
    out = values.copy()

    n_anom = int(n * rate)
    if n_anom == 0:
        return out, mask

    idx = rng.choice(n, size=n_anom, replace=False)
    kinds = rng.choice(["spike", "drop", "stuck"], size=n_anom, p=[0.4, 0.4, 0.2])

    for i, kind in zip(idx, kinds):
        if kind == "spike":
            out[i] = max_valid + abs(rng.normal(0, (max_valid - min_valid) * 0.1))
        elif kind == "drop":
            out[i] = min_valid - abs(rng.normal(0, (max_valid - min_valid) * 0.1))
        else:  # stuck: repeat previous value for a short run
            if i > 0:
                run = rng.integers(2, 6)
                end = min(i + run, n)
                out[i:end] = out[i - 1]
                mask[i:end] = True
                continue
            else:
                out[i] = out[i]  # no-op; skip
        mask[i] = True

    return out, mask


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def generate_sensor_data(
    days: int = DAYS,
    start: datetime = START,
    pipelines: list[str] | None = None,
    seed: int = SEED,
) -> pd.DataFrame:
    """Return a tidy DataFrame of simulated sensor readings."""
    pipelines = pipelines or PIPELINES
    rng = np.random.default_rng(seed)
    ts = _build_timestamp_index(days, start)

    rows = []
    for pipeline in pipelines:
        # Per-pipeline offset so sensors differ slightly
        pipe_offset = rng.normal(0, 15.0)

        for sensor, cfg in SENSOR_CONFIG.items():
            base = cfg["base"] + pipe_offset * (1.0 if sensor != "temperature" else 0.05)
            signal = (
                base
                + _seasonal_component(ts, cfg["daily_amp"])
                + rng.normal(0, cfg["noise_std"], size=len(ts))
            )

            values, mask = _inject_anomalies(
                signal,
                rng,
                cfg["min_valid"],
                cfg["max_valid"],
                ANOMALY_RATE,
            )

            rows.append(
                pd.DataFrame(
                    {
                        "timestamp": ts,
                        "pipeline_id": pipeline,
                        "sensor_type": sensor,
                        "value": np.round(values, 3),
                        "unit": cfg["unit"],
                        "is_anomaly_injected": mask,
                    }
                )
            )

    df = pd.concat(rows, ignore_index=True)
    df = df.sort_values(["pipeline_id", "sensor_type", "timestamp"]).reset_index(drop=True)
    return df


def main() -> None:
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df = generate_sensor_data()
    df.to_csv(OUTPUT_PATH, index=False)

    print(f"Wrote {len(df):,} rows -> {OUTPUT_PATH}")
    print(df.groupby(["pipeline_id", "sensor_type"])["value"].agg(["count", "mean", "min", "max"]))
    print(f"\nInjected anomalies: {int(df['is_anomaly_injected'].sum()):,} "
          f"({df['is_anomaly_injected'].mean() * 100:.2f}%)")


if __name__ == "__main__":
    main()