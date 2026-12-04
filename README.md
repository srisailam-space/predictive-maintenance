# Predictive Maintenance for Mine Fans and Pumps

Detects developing faults in ventilation fans and dewatering pumps from vibration, motor current and temperature, and estimates how many days remain before action is needed. Unplanned fan or pump stoppages are costly and unsafe underground, so catching wear early matters.

![Health trend](sample_output/health_trend.png)

## How it works
1. **Signals (simulated):** 2 kHz vibration windows, motor current and temperature for Main Fan A, Fan B and Dewatering Pump C over 60 days. Fan A gets a bearing fault (impacts at the outer-race frequency exciting a 450 Hz resonance), Pump C gets clogging (current and broadband noise rise), Fan B stays healthy.
2. **Feature extraction (signal processing):** RMS, kurtosis, crest factor and resonance-band energy ratio (FFT with Hann window), plus temperature and current.
3. **Health index:** mean z-score of the features against each machine's own first 14 days. No labels are needed.
4. **Excel report:** status, 10-day trend and estimated days to alert are live formulas (`SLOPE`, `IF`); change the threshold cells and everything updates.

## Result on the simulated data
Fan A crosses the alert level around day 41 and Pump C around day 49, weeks before the simulated failure; the healthy Fan B never alerts.

## Run
```bash
pip install -r requirements.txt
python main.py
```
Outputs go to `sample_output/` (Excel report, features CSV, trend chart, spectrum chart).

## Notes and limits
- Data is simulated; thresholds are illustrative and must be tuned per machine on real data.
- Days-to-alert is a simple linear extrapolation. Real wear accelerates, so treat it as a rough guide.
- Next steps: ISO 10816 vibration severity limits, envelope analysis, ML-based anomaly detection, live data feed.
