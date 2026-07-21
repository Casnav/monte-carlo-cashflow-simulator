"""
Excel Export Add-On for Monte Carlo Cash Flow Simulator
--------------------------------------------------------
This produce a client-friendly .xlsx with:
- Summary sheet: headline risk numbers, key assumptions documented
- Monthly Detail sheet: P10/ P50/ P90 cash balance per month + a native Excel chart
"""
import monte_carlo_cashflow as mc
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference
from openpyxl.utils import get_column_letter

cash_paths = mc.run_simulation()
np.random.seed(42)
N_SIMULATIONS = mc.N_SIMULATIONS
N_MONTHS = mc.N_MONTHS
STARTING_CASH = mc.STARTING_CASH
cash_paths, stockout_flags = mc.run_simulation()

# ------------------------------
#   Compute summary stats (same logic as your printed console output)
# ------------------------------
final_cash = cash_paths[:, -1]
p10 = mc.p10
p50 = mc.p50
p90 = mc.p90

prob_negative_ever = mc.prob_negative_ever
prob_delay_any_month = mc.prob_delay_any_month

p10_path = np.percentile(cash_paths, 10, axis=0)
p50_path = np.percentile(cash_paths, 50, axis=0)
p90_path = np.percentile(cash_paths, 90, axis=0)

# ------------------------------
#   Styling constants (professional font, consistent with financial model conventions)
# ------------------------------
FONT = "Arial"
NAVY = "1F3864"
LIGHT_BLUE = "DCE6F1"
header_font = Font(name=FONT, bold=True, color="FFFFFF", size=12)
header_fill = PatternFill(start_color=NAVY, end_color=NAVY, fill_type="solid")
label_font = Font(name=FONT, bold=True, size=12)
normal_font = Font(name=FONT, size=12)

title_font = Font(name=FONT, bold=True, size=16, color=NAVY)
thin_border = Border(*[Side(style="thin", color="BFBFBF")]* 4)

wb = Workbook()

# -----------------------------
#   SHEET 1: Summary
# -----------------------------
ws = wb.active
ws.title = "Summary"
ws.sheet_view.showGridLines = False

ws["B2"] = "Monte Carlo Cash Flow Simulation - Results Summary"
ws["B2"].font = title_font
ws["B3"] = "Residential Window and Glass Installation Business"
ws["B3"].font = Font(name=Font, italic=True, size=11, color="595959")

ws["B5"] = "Simulations run"
ws["C5"] = N_SIMULATIONS
ws["B6"] = "Starting cash"
ws["C6"] = STARTING_CASH
ws["C6"].number_format = '$#,##0'

for row in [5, 6]:
    ws[f"B{row}"].font = label_font

headers = ["Metric", "Value"]
ws["B8"] = "Ending Cash After 12 Months"
ws["B8"].font = Font(name=FONT, bold=True, size=12, color=NAVY)

rows_data = [
    ("Pessimistac (P10)", p10, '$#,##0'),
    ("Median (P50)", p50, '$#,##0'),
    ("Optimistic (P90)", p90, '$#,##0'),
]
r = 9
for label, value, fmt in rows_data:
    ws[f"B{r}"] = label
    ws[f"B{r}"].font = normal_font
    ws[f"C{r}"] = value
    ws[f"C{r}"].number_format = fmt
    ws[f"C{r}"].font = normal_font
    r += 1
    
r += 1
ws[f"B{r}"] = "Key Risk Probabilities"
ws[f"B{r}"].font = Font(name=FONT, bold=True, size=12, color=NAVY)
r += 1
risk_rows = [
    ("Probability of running out of cash (any month)", prob_negative_ever / 100, "0.0%"),
    ("Probability of at least one delayed job", prob_delay_any_month / 100, "0.0%"),
]
for label, value, fmt in risk_rows:
    ws[f"B{r}"] = label
    ws[f"B{r}"].font = normal_font
    ws[f"C{r}"] = value
    ws[f"C{r}"].number_format = fmt
    ws[f"C{r}"].font = normal_font
    r += 1
    
r += 2
ws[f"B{r}"] = "Note: P10/P50/P90 = the value that 10%/50%/90% of all simulated outcomes fall below"
ws[f"B{r}"].font = Font(name=FONT, italic=True, size=9, color="808080")

ws.column_dimensions["A"].width = 3
ws.column_dimensions["B"].width = 48
ws.column_dimensions["C"].width = 16


# ---------------------------------------
#   Sheet 2: MONTHLU DETAIL (+ native Excel chart)
# ---------------------------------------
ws2 = wb.create_sheet("Monthly Detail")
ws2.sheet_view.showGridLines = False

ws2["A1"] = "Month"
ws2["B1"] = "Pessimistric (P10)"
ws2["C1"] = "Median (P50)"
ws2["D1"] = "Optimistic (P90)"

for col in ["A", "B", "C", "D"]:
    cell = ws2[f"{col}1"]
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center")
    
for i in range(N_MONTHS):
    row = i + 2
    ws2[f"A{row}"] = i + 1
    ws2[f"B{row}"] = round(p10_path[i], 2)
    ws2[f"C{row}"] = round(p50_path[i], 2)
    ws2[f"D{row}"] = round(p90_path[i], 2)
    
    for col in ["B", "C", "D"]:
        ws2[f"{col}{row}"].number_format = '$#,##0'
    for col in ["A", "B", "C", "D"]:
        ws2[f"{col}{row}"].font = normal_font
        ws2[f"{col}{row}"].border = thin_border
        
for col, width in zip(["A", "B", "C", "D"], [8, 18, 18, 18]):
    ws2.column_dimensions[col].width = width
    
# Native Excel line chart, built from the cells above (recalculates if data changes)
chart = LineChart()
chart.title = "Cash Balance Over Time - P10 / P50 / P90"
chart.y_axis.title = "Cash Balance ($)"
chart.x_axis.title = "Month"
chart.width = 20
chart.height = 10

data = Reference(ws2, min_col=2, max_col=4, min_row=1, max_row=N_MONTHS + 1)
cats = Reference(ws2, min_col=1, min_row=2, max_row=N_MONTHS + 1)

chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)

ws2.add_chart(chart, "F2")

wb.save(r"C:\Users\Gibram Castellon\Desktop\ejercicios de python\projects\Project-Monte-Carlo\Monte_Carlo_Results.xlsx")
print("Excel file saved: Monte_Carlo_Results")        