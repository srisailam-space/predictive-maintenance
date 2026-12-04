"""Run: python main.py   -> simulates 60 days, scores health, writes Excel report + charts."""
import os
from src.simulate import generate
from src.features import build_table
from src.health import health_index, daily, first_alert_day
from src.report import build
from src.plot import trend, spectra

WATCH, ALERT, OUT = 3.0, 6.0, "sample_output"

records = generate()
table = health_index(build_table(records))
d = daily(table)
os.makedirs(OUT, exist_ok=True)
table.drop(columns="true_severity").to_csv(f"{OUT}/features.csv", index=False)
build(d, table, f"{OUT}/maintenance_report.xlsx", WATCH, ALERT)
trend(d, f"{OUT}/health_trend.png", WATCH, ALERT)
spectra(records, f"{OUT}/fan_a_spectrum.png")

print("First day each machine crossed WATCH / ALERT (fault was injected on day 25 for Fan A, 35 for Pump C):")
for a in [c for c in d.columns if c != "day"]:
    print(f"  {a:20s} watch: day {first_alert_day(table, a, WATCH)}   alert: day {first_alert_day(table, a, ALERT)}")
