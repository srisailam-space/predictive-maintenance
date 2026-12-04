"""Health index = how far features drift above the machine's own healthy baseline."""
import numpy as np
import pandas as pd

FEATURES = ["rms", "kurtosis", "band_ratio", "temp_c", "current_a"]
BASELINE_DAYS = 14
Z_CAP = 25.0


def health_index(table):
    t = table.copy()
    for asset, g in t.groupby("asset"):
        base = g[g.day < BASELINE_DAYS]
        zs = []
        for f in FEATURES:
            mu = base[f].mean()
            sd = max(base[f].std(), 0.02 * abs(mu), 1e-6)       # floor avoids huge z from tiny spread
            zs.append(((g[f] - mu) / sd).clip(0, Z_CAP))
        t.loc[g.index, "health_index"] = np.mean(zs, axis=0)
    return t


def daily(t):
    """Wide table: one row per day, one column per asset (mean health index)."""
    return t.pivot_table(index="day", columns="asset", values="health_index", aggfunc="mean").reset_index()


def first_alert_day(t, asset, threshold):
    d = daily(t)
    hit = d[d[asset] >= threshold]
    return None if hit.empty else int(hit.day.iloc[0])
