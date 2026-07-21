"""
Monte Carlo Cash Flow and Supply Chain Risk Simulator
------------------------------------------------------
Simulates 12 months of business operations under uncertainty:
- Customer demand varies month to month
- Supplier lead times vary (can cause stockouts)
- Unit costs fluctuate
- Cash balance rolls forward based on revenue, COGS and fixed costs

Run thousands of iterations to see the RANGE of possible outcomes,
not just a single forecast number.
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

# ------------------------
# 1. Data client´s
# ------------------------
N_SIMULATIONS = 10_000
N_MONTHS = 12

STARTING_CASH = 3_000

JOBS_MEAN = 5 * 0.6 # projects/month
JOBS_STD = 2

LEAD_TIME_MEAN = 7
LEAD_TIME_STD = 4
LEAD_TIME_THRESHOLD = 15 #days beyond which delivery is "late" for that month

REVENUE_PER_JOB = 620.0
MATERIALES_COST_PER_JOB = 132.0 * 1.20
LABOR_COST_PER_JOB = 22.0


FIXED_COSTS_MONTHLY = 1_000

np.random.seed(42) # remove or change for different random runs

# ----------------------
# 2. SIMULATION ENGINE
# ----------------------
def run_simulation():
    """Runs N_SIMULATIONS independent 12-month paths. 
    Returns array of shape (N_SIMULATIONS, N_MONTHS). """
    
    cash_paths = np.zeros((N_SIMULATIONS, N_MONTHS))
    stockout_flags = np.zeros((N_SIMULATIONS, N_MONTHS), dtype=bool)
    
    for sim in range(N_SIMULATIONS):
        cash = STARTING_CASH
        
        for month in range(N_MONTHS):
            # --- Random draws for this month ---
            jobs_booked = max(0, np.random.normal(JOBS_MEAN, JOBS_STD))
            lead_time = max(1, np.random.normal(LEAD_TIME_MEAN, LEAD_TIME_STD))
            
            # --- SUPPLY CHAIN IMPACT ---
            # If lead time exceeds threshold, assume only 60% of demand can be fulfilled
            
            job_delayed = lead_time > LEAD_TIME_THRESHOLD
            completion_rate = 0.6 if job_delayed else 1.0
            jobs_complete = jobs_booked * completion_rate
            
            # --- Financials for the month ---
            revenue = jobs_complete * REVENUE_PER_JOB
            materials_cost = jobs_complete * MATERIALES_COST_PER_JOB
            labor_cost = jobs_complete * LABOR_COST_PER_JOB
            net_cash_flow = revenue - materials_cost - labor_cost - FIXED_COSTS_MONTHLY
            
            cash += net_cash_flow
            
            cash_paths[sim, month] = cash
            stockout_flags[sim, month] = job_delayed
            
    return cash_paths, stockout_flags


# ----------------------
#   3. RUN & ANALYZE
# ----------------------
cash_paths, stockout_flags = run_simulation()

final_cash = cash_paths[:, -1]
p10, p50, p90 = np.percentile(final_cash,[10,50,90])

prob_negative_ever = np.mean(np.any(cash_paths < 0, axis=1)) * 100
prob_delay_any_month = np.mean(np.any(stockout_flags, axis=1)) * 100

print("=" * 50)
print("MONTE CARLO RESULTS (12 months horizon)")
print("=" * 50)
print(f"Simulations run:        {N_SIMULATIONS}")
print(f"Starting cash:          ${STARTING_CASH:,.0f}")
print("-" * 50)
print(f"Ending cash - Pessimistic (P10): ${p10:,.0f}")
print(f"Ending cash - Medium (P50): ${p50:,.0f}")
print(f"Ending cash - Optimistic (P90): ${p90:,.0f}")
print("-" * 50)
print(f"Probability of running out of cash at some point: {prob_negative_ever:.1f}%")
print(f"Probability of at least one delayed job: {prob_delay_any_month:.1f}%")
print("=" * 50)


# ---------------------
#   4. VISUALIZE (fan chart of sample paths + final distribution)
# ---------------------
fig, axes = plt.subplots(1, 2, figsize=(14,5))

# Left: sample of simulated paths over time
sample_idx = np.random.choice(N_SIMULATIONS, size=100, replace=False)
months = np.arange(1, N_MONTHS + 1)
for idx in sample_idx:
    axes[0].plot(months, cash_paths[idx], color="steelblue", alpha=0.1)
    
# Percentile bands
p10_path = np.percentile(cash_paths, 10, axis=0)
p50_path = np.percentile(cash_paths, 50, axis=0)
p90_path = np.percentile(cash_paths, 90, axis=0)
axes[0].plot(months, p50_path, color="darkblue", linewidth=2, label="Median (P50)")
axes[0].fill_between(months, p10_path, p90_path, color="steelblue", alpha=0.2, label="P10-P90 range")
axes[0].axhline(0, color="red", linestyle="--", linewidth=1, label= "Zero cash")

axes[0].set_title("Cash Balance Over Time (100 sample paths)")
axes[0].set_xlabel("Month")
axes[0].set_ylabel("Cash Balance ($)")
axes[0].legend()


# Right: distribution of final cash balance
axes[1].hist(final_cash, bins=50, color="steelblue", edgecolor="white")
axes[1].axvline(p10, color="orange", linestyle="--", label=f"P10: ${p10:,.0f}")
axes[1].axvline(p50, color="darkblue", linestyle="--", label=f"P50: ${p50:,.0f}")
axes[1].axvline(p90, color="green", linestyle="--", label=f"P90: ${p90:,.0f}")

axes[1].axvline(0, color="red", linestyle="--", label="Zero cash")
axes[1].set_title("Distribution of Ending Cash (Month 12)")
axes[1].set_xlabel("Cash Balance ($)")
axes[1].set_ylabel("Frecuency")
axes[1].legend()

plt.tight_layout()
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"monte_carlo_results_{timestamp}.png"
plt.savefig(rf"C:\Users\Gibram Castellon\Desktop\ejercicios de python\projects\Project-Monte-Carlo\{filename}", dpi=150)
plt.show()
print("\nChart saved to monte_carlo_results.png")

