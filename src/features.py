"""Condition-monitoring features from one vibration window + process signals."""
import numpy as np
import pandas as pd
from .simulate import FS

BAND = (300, 700)   # band around the bearing resonance


def window_features(x):
    x = x - x.mean()
    rms = float(np.sqrt(np.mean(x ** 2)))
    kurt = float(np.mean(x ** 4) / (np.mean(x ** 2) ** 2))          # impulsiveness
    crest = float(np.max(np.abs(x)) / rms)
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    freqs = np.fft.rfftfreq(len(x), 1 / FS)
    band = float(spec[(freqs >= BAND[0]) & (freqs <= BAND[1])].sum() / spec.sum())
    return {"rms": rms, "kurtosis": kurt, "crest": crest, "band_ratio": band}


def build_table(records):
    rows = []
    for r in records:
        f = window_features(r["x"])
        rows.append({"day": r["day"], "window": r["window"], "asset": r["asset"],
                     **f, "temp_c": r["temp_c"], "current_a": r["current_a"],
                     "true_severity": r["true_severity"]})
    return pd.DataFrame(rows)
