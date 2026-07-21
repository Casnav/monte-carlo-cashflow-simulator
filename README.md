# Monte Carlo Cash Flow & Supply Chain Risk Simulator

A Monte Carlo simulation tool that models 12 months of cash flow for a small,
product-based business — showing a **range of realistic outcomes**, not just
one guessed number.

Built as a portfolio project using a residential window/glass installation
business as a real-world example client.

## The Problem

Most small businesses forecast cash flow with a spreadsheet and a single
growth assumption ("we expect 5% growth"). That hides the real risk: it
doesn't show what happens if a supplier is late, demand drops, or costs
spike — and how likely those events actually are.

This tool runs **10,000 simulated versions** of the next 12 months, using
randomized (but realistic) monthly variation in job volume, supplier lead
times, and costs — then reports the probability of specific risks, like
running out of cash.

## What It Does

- Simulates monthly job volume, materials cost, and supplier lead time
- Links supply chain delays directly to lost revenue that month
- Rolls cash balance forward month-to-month across a 12-month horizon
- Reports P10 / P50 / P90 outcomes (pessimistic / typical / optimistic)
- Includes stress-test scenarios: a materials cost shock and a demand drop
- Exports a clean, client-ready Excel workbook with a native chart

## Example Output

![Cash flow simulation results](monte_carlo_results.png)

## Real-World Example: Residential Glass Installer

Using estimated numbers for a small two-person glass installation business
(one installer, one admin), the simulation found:

- A 20% materials cost spike barely affects the business's cash position
- A 30% drop in job bookings is a far bigger risk — meaningfully increasing
  the chance of running low on cash

**Key insight:** this business is more exposed to *demand risk* than to
*cost risk* — a non-obvious finding that a single-number forecast would
never reveal.

## How to Run It

```bash
pip install -r requirements.txt
python monte_carlo_cashflow.py
```

This prints the summary statistics to the console and saves a chart image.

To generate the Excel version:

```bash
python build_excel.py
```

This produces `Monte_Carlo_Results.xlsx` with a summary sheet and a
month-by-month detail sheet with a built-in chart.

## Tech Stack

- Python (numpy, matplotlib)
- openpyxl for Excel export
- Monte Carlo simulation methodology (10,000+ iterations)

## Notes

The numbers used here are illustrative estimates, not real financial data
from any business. This project is intended as a portfolio piece
demonstrating the simulation methodology and its practical application for
small business risk assessment.
