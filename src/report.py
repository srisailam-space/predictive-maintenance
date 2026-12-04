"""Excel maintenance report. Status and days-to-alert are live formulas driven by threshold cells."""
import datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.utils import get_column_letter

F = "Arial"
HEAD = PatternFill("solid", start_color="1F3864")
START = dt.date(2026, 10, 1)


def build(daily_df, features_df, path, watch=3.0, alert=6.0, trend_days=10):
    wb = Workbook()
    s = wb.active
    s.title = "Summary"
    d = wb.create_sheet("DailyHealth")
    f = wb.create_sheet("Features")
    assets = [c for c in daily_df.columns if c != "day"]

    # DailyHealth sheet: Date + one column per asset
    d.append(["Date"] + assets)
    for _, r in daily_df.iterrows():
        d.append([START + dt.timedelta(days=int(r["day"]))] + [round(float(r[a]), 2) for a in assets])
    for c in range(1, len(assets) + 2):
        d.cell(row=1, column=c).font = Font(name=F, bold=True, color="FFFFFF")
        d.cell(row=1, column=c).fill = HEAD
        d.column_dimensions[get_column_letter(c)].width = 20
    for row in d.iter_rows(min_row=2):
        row[0].number_format = "dd-mmm-yy"
        for c in row:
            c.font = Font(name=F)
    d.freeze_panes = "A2"
    n = len(daily_df) + 1
    r0 = n - trend_days + 1

    # Features sheet
    cols = ["day", "window", "asset", "rms", "kurtosis", "crest", "band_ratio", "temp_c", "current_a", "health_index"]
    f.append(cols)
    for rec in features_df[cols].round(3).itertuples(index=False):
        f.append(list(rec))
    for c in range(1, len(cols) + 1):
        f.cell(row=1, column=c).font = Font(name=F, bold=True, color="FFFFFF")
        f.cell(row=1, column=c).fill = HEAD
        f.column_dimensions[get_column_letter(c)].width = 14
    f.freeze_panes = "A2"

    # Summary
    s["A1"] = "Predictive Maintenance Report: Fans and Pumps"
    s["A1"].font = Font(name=F, bold=True, size=14)
    s["A2"] = "Simulated data. Edit the blue cells to change thresholds; everything else recalculates."
    s["A2"].font = Font(name=F, italic=True, size=9)
    s["A4"], s["B4"] = "Watch threshold (health index)", watch
    s["A5"], s["B5"] = "Alert threshold (health index)", alert
    s["A6"] = f"Trend is the slope over the last {trend_days} days of DailyHealth"
    for a in ("A4", "A5"):
        s[a].font = Font(name=F)
    for b in ("B4", "B5"):
        s[b].font = Font(name=F, color="0000FF")
        s[b].fill = PatternFill("solid", start_color="FFFF00")

    hdr = ["Asset", "Latest health index", "Trend (index/day)", "Status", "Est. days to alert", "Action"]
    for j, h in enumerate(hdr, 1):
        c = s.cell(row=8, column=j, value=h)
        c.font, c.fill = Font(name=F, bold=True, color="FFFFFF"), HEAD
        c.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, a in enumerate(assets, 9):
        col = get_column_letter(i - 9 + 2)       # column of this asset in DailyHealth
        s.cell(row=i, column=1, value=a)
        s.cell(row=i, column=2, value=f"=DailyHealth!{col}{n}").number_format = "0.0"
        s.cell(row=i, column=3,
               value=f"=SLOPE(DailyHealth!{col}{r0}:{col}{n},DailyHealth!$A{r0}:$A{n})").number_format = "0.00"
        s.cell(row=i, column=4, value=f'=IF(B{i}>=$B$5,"ALERT",IF(B{i}>=$B$4,"WATCH","HEALTHY"))')
        s.cell(row=i, column=5,
               value=f'=IF(B{i}>=$B$5,0,IF(C{i}>0.01,ROUND(($B$5-B{i})/C{i},0),"No upward trend"))')
        s.cell(row=i, column=6,
               value=f'=IF(D{i}="ALERT","Plan shutdown and inspect now",IF(D{i}="WATCH","Schedule inspection this week","Routine checks"))')
        for j in range(1, 7):
            s.cell(row=i, column=j).font = Font(name=F)
    last = 8 + len(assets)
    s.conditional_formatting.add(f"D9:D{last}", FormulaRule(formula=['D9="ALERT"'], fill=PatternFill("solid", bgColor="F8CBAD")))
    s.conditional_formatting.add(f"D9:D{last}", FormulaRule(formula=['D9="WATCH"'], fill=PatternFill("solid", bgColor="FFE699")))
    s.conditional_formatting.add(f"D9:D{last}", FormulaRule(formula=['D9="HEALTHY"'], fill=PatternFill("solid", bgColor="C6E0B4")))
    s.cell(row=last + 2, column=1,
           value="Health index = mean z-score of RMS, kurtosis, resonance-band energy, temperature and current vs the first 14 days (healthy baseline).").font = Font(name=F, italic=True, size=9)
    s.column_dimensions["A"].width = 32
    for L in "BCDE":
        s.column_dimensions[L].width = 18
    s.column_dimensions["F"].width = 34
    wb.save(path)
