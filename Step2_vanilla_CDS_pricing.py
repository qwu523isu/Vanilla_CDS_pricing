import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os

# CDS inputs
r = 0.06  # risk-free rate (continuous compounding)
T = 2.0   # maturity in years
R = 0.40  # recovery rate

# Input and Output
base_path = r"G:\My Drive\1_Career\Working Note\Related_Codes\5_Vanilla_CDS"
output_dir = os.path.join(base_path, "Output", "Step2_cds_spread_pricing")
os.makedirs(output_dir, exist_ok=True)

implied_default_intensity_csv = os.path.join(base_path, 
                                             "Output",
                                             "Step1_imply_survival_probability", 
                                             "survival_and_hazard.csv")
# ----------------------------------------------------------------------
# Step 1: Load survival curve from previous file step 1
df = pd.read_csv(implied_default_intensity_csv)
print(df.head())
maturities = df["Maturity"].values
survival_probs = df["Survival_Probability"].values

# Compute the default probabilities in each interval
default_probs = []
for i in range(1, len(survival_probs)):
    p = survival_probs[i-1] - survival_probs[i]
    default_probs.append(p)
default_probs = np.array(default_probs)

# Discount factor function
def discount(t, r=r):
    return np.exp(-r*t)

# ----------------------------------------------------------------------
# Step 2: Compute Premium Leg
payment_times = maturities[1:]
premium_leg_contrib = []
for i, t in enumerate(payment_times):
    sp = survival_probs[i+1]
    df_t = discount(t)
    contrib = sp * df_t
    premium_leg_contrib.append(contrib)
premium_leg = sum(premium_leg_contrib)

# ----------------------------------------------------------------------
# Step 3: Compute Protection Leg
protection_leg_contrib = []
for j, t in enumerate(payment_times):
    pj = default_probs[j]
    sp_prev = survival_probs[j]
    df = discount(t)
    contrib = pj * (1 - R) * df * sp_prev
    protection_leg_contrib.append(contrib)

protection_leg = sum(protection_leg_contrib)

# ----------------------------------------------------------------------
# Step 4: Compute CDS spread
cds_spread = protection_leg / premium_leg

# Display results
print("Premium Leg Value       =", round(premium_leg, 6))
print("Protection Leg Value    =", round(protection_leg, 6))
print("CDS Spread (annualized) =", round(cds_spread, 6))

# Plot
plt.figure(figsize=(10, 6))
plt.plot(payment_times, premium_leg_contrib, marker='o', label='Premium Leg Contribution')
plt.plot(payment_times, protection_leg_contrib, marker='x', linestyle='--', label='Protection Leg Contribution')
plt.xlabel("Time (Years)")
plt.ylabel("Present Value Contribution")
plt.title("CDS Cash Flow Contributions (Per Time Period)")
plt.legend()
plt.grid(True)
plt.tight_layout()
#plt.show()

plot_file = os.path.join(output_dir, "cds_cashflow_contributions.png")
plt.savefig(plot_file)
plt.close()
print(f"Saved plot to {plot_file}")

# ----------------------------------------------------------------------
# Step 5: Save results to csv
results_df = pd.DataFrame({
    "Payment_Time": payment_times,
    "Premium_Leg_contribution": premium_leg_contrib,
    "Protection_Leg_contribution": protection_leg_contrib,
})

results_df.loc[len(results_df)] = ["Total", premium_leg, protection_leg]
output_csv = os.path.join(output_dir, "cds_pricing_results.csv")
results_df.to_csv(output_csv, index=False)

# Step 6: CVA and FVA adjustment
# Assumptions fo the counterparty and funding curve
recovery_counterparty = 0.40
monthly_cdr_counterparty = 0.005 # e.g. 0.5% monthly counterparty PD
funding_rate = 0.08 # dealer's funding rate
risk_free_rate = r

cva_total = 0
fva_total = 0

# Assume EE_t = fair MTM = protection_leg - premium_leg = zero at inception,
# but we use the absolute protection_leg as proxy for peak exposure
exposure_proxy = protection_leg

for j, t in enumerate(payment_times):
    df = discount(t)
    pd = monthly_cdr_counterparty # flat PD per interval
    lgd = 1 - recovery_counterparty
    cva_total += exposure_proxy * pd * lgd * df
    
    # FVA: funding spread times exposure
    funding_spread = funding_rate - risk_free_rate
    fva_total += exposure_proxy * funding_spread * df

adjusted_cds_price = protection_leg - cva_total - fva_total


    
























