import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from .simulate import FS


def trend(daily_df, path, watch, alert):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for a in [c for c in daily_df.columns if c != "day"]:
        ax.plot(daily_df.day, daily_df[a], lw=1.8, label=a)
    ax.axhline(watch, ls="--", c="orange", label="Watch")
    ax.axhline(alert, ls="--", c="red", label="Alert")
    ax.set_xlabel("Day"); ax.set_ylabel("Health index"); ax.grid(alpha=.3); ax.legend()
    ax.set_title("Machine health index over time")
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def spectra(records, path):
    fa = [r for r in records if r["asset"] == "Main Fan A"]
    healthy, faulty = fa[0]["x"], fa[-1]["x"]
    fig, ax = plt.subplots(figsize=(9, 4))
    for x, lab in ((healthy, "Day 0 (healthy)"), (faulty, "Day 59 (bearing fault)")):
        sp = np.abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x))))
        ax.semilogy(np.fft.rfftfreq(len(x), 1 / FS), sp, lw=.9, label=lab)
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Amplitude"); ax.legend(); ax.grid(alpha=.3)
    ax.set_title("Main Fan A vibration spectrum: fault energy appears near the 450 Hz resonance")
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)
