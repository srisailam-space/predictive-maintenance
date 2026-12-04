"""Simulates vibration, motor current and temperature for 3 mine machines over 60 days.

Machines: two ventilation fans and a dewatering pump.
  Main Fan A        -> bearing fault develops from day 25 (impacts at the outer-race frequency)
  Fan B             -> healthy the whole time
  Dewatering Pump C -> clogging from day 35 (current and broadband noise rise)
Replace with real data (accelerometer + CT clamp + RTD) using the same fields.
"""
import numpy as np

FS = 2000          # vibration sampling rate (Hz)
N = 2048           # samples per vibration window
DAYS = 60
WINDOWS_PER_DAY = 4
ASSETS = {            # name: (kind, shaft_hz, base_current_A, fault_start_day)
    "Main Fan A": ("fan", 24.7, 60.0, 25),
    "Fan B": ("fan", 24.7, 58.0, None),
    "Dewatering Pump C": ("pump", 29.5, 42.0, 35),
}
RESONANCE_HZ = 450  # structural resonance excited by bearing impacts


def severity(kind, day, start):
    if start is None or day < start:
        return 0.0
    if kind == "fan":                       # accelerating wear
        return float(min(1.0, ((day - start) / 35.0) ** 1.6))
    return float(min(0.7, (day - start) / 35.0 * 0.7))   # pump: slow linear clogging


def _burst_kernel():
    k = np.arange(40) / FS
    return np.exp(-k / 0.004) * np.sin(2 * np.pi * RESONANCE_HZ * k)


def make_window(rng, kind, shaft_hz, sev):
    t = np.arange(N) / FS
    x = (0.5 * np.sin(2 * np.pi * shaft_hz * t) + 0.15 * np.sin(2 * np.pi * 2 * shaft_hz * t + 0.5)
         + rng.normal(0, 0.12 + (0.25 * sev if kind == "pump" else 0.0), N))
    if kind == "fan" and sev > 0:
        bpfo = 3.05 * shaft_hz                           # outer-race defect frequency
        pos = np.arange(0, N - 40, FS / bpfo)
        pos = pos + rng.normal(0, 0.8, len(pos))         # slip / jitter in impact timing
        impulses = np.zeros(N)
        idx = np.clip(np.round(pos).astype(int), 0, N - 1)
        impulses[idx] = 1.3 * sev * rng.uniform(0.7, 1.3, len(idx))
        x = x + np.convolve(impulses, _burst_kernel())[:N]
    return x


def generate(seed=7):
    rng = np.random.default_rng(seed)
    out = []
    for day in range(DAYS):
        for w in range(WINDOWS_PER_DAY):
            for name, (kind, shaft, base_i, start) in ASSETS.items():
                sev = severity(kind, day + w / WINDOWS_PER_DAY, start)
                out.append({
                    "day": day, "window": w, "asset": name, "kind": kind, "true_severity": sev,
                    "x": make_window(rng, kind, shaft, sev),
                    "temp_c": 55 + 8 * sev + rng.normal(0, 0.6),
                    "current_a": base_i * (1 + 0.04 * sev + (0.20 * sev if kind == "pump" else 0)) + rng.normal(0, 0.4),
                })
    return out
