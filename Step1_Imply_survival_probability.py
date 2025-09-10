import numpy as np
import pandas as pd
import os
import matplotlib.pyplot as plt

# Define paths
base_path = r"G:\My Drive\1_Career\Working Note\Related_Codes\5_Vanilla_CDS"
output_dir = os.path.join(base_path, "Output", "Step1_imply_survival_probability")
os.makedirs(output_dir, exist_ok=True)

#----------------------------------------------------------------------------------
# Step 1. Initialization
# Example market data
# Maturities (years) and the corresponding CDS spreads in basis points (bps)
# (Note: 1 bp = 0.0001 in decimal terms)
maturities = np.array([1, 2, 3, 5])
spreads_in_bps = np.array([50, 70, 100, 150])
# Convert CDS spreads from basis points to decimal
spreads = spreads_in_bps / 1e4
R = 0.4
# S(0) is always 1 (no default at time 0)
survival_probs = [1.0]
hazard_rates = []
#----------------------------------------------------------------------------------
# Step 2. Bootstrap survival probabilities
# Bootstrapping: for each interval, solve for S(t_i) and then h_i
previous_time = 0.0
for i, t in enumerate(maturities):
    delta_t = t - previous_time
    spread_i = spreads[i]
    Survival_probs_prev = survival_probs[-1]
    
    # The relationship between the premium and protection leg in the interval is:
    #   s_i * delta_t * S(t) = (1 - R) * (S_prev - S(t))
    #
    # We solve for S(t) (denoted here as S_current):
    #   s_i * delta_t * S_current + (1 - R) * S_current = (1 - R) * S_prev
    #   S_current * [s_i * delta_t + (1 - R)] = (1 - R) * S_prev
    Survival_probs_current = (1 - R) * Survival_probs_prev / (spread_i * delta_t + (1 - R))
    print(f'The survival probability for maturity {i} equals to {Survival_probs_current}')
    survival_probs.append(Survival_probs_current)
    
    # Given the survival probability in the interval, we solve for h_i where:
    #   S_current = S_prev * exp(-h_i * delta_t)
    # => h_i = -1/delta_t * ln(S_current / S_prev)
    hazard_rate_i = -np.log(Survival_probs_current / Survival_probs_prev) / delta_t
    print(f'The default intensity for period {i-1} to {i} equals to {hazard_rate_i}')
    hazard_rates.append(hazard_rate_i)
    
    previous_time = t

# Convert lists to NumPy arrays for consistency
survival_probs = np.array(survival_probs)
hazard_rates = np.array(hazard_rates)

# Display the results
print("Maturities (years):", np.insert(maturities, 0, 0.0))
print("Survival Probabilities:", survival_probs)
print("Hazard Rates per interval:")
for i, t in enumerate(maturities):
    print(f"Interval [t_{i}, t_{i+1}]: {hazard_rates[i]:.4f}")

#----------------------------------------------------------------------------------
# Step 3. Save the results into csv
results_df = pd.DataFrame({
    "Maturity": np.insert(maturities, 0, 0.0),
    "Survival_Probability": survival_probs
})

results_df["Hazard_Rate"] = np.append([np.nan], hazard_rates)
output_csv = os.path.join(output_dir, "survival_and_hazard.csv")
results_df.to_csv(output_csv, index=False)

#----------------------------------------------------------------------------------
# Step 4. Plot
import numpy as np
import os
import matplotlib.pyplot as plt
import pandas as pd
import pickle

# Define base path
base_path = r"G:\My Drive\1_Career\Working Note\Related_Codes\5_Vanilla_CDS"
output_dir = os.path.join(base_path, "Output", "Step1_imply_survival_probability")
os.makedirs(output_dir, exist_ok=True)

#----------------------------------------------------------------------------------
# Step 1. Initialization
maturities = np.array([1, 2, 3, 5])              # years
spreads_in_bps = np.array([50, 70, 100, 150])    # CDS spreads (bps)
spreads = spreads_in_bps / 1e4                   # decimal form
R = 0.4
survival_probs = [1.0]   # S(0) = 1
hazard_rates = []
#----------------------------------------------------------------------------------
# Step 2. Bootstrap survival probabilities
previous_time = 0.0
for i, t in enumerate(maturities):
    delta_t = t - previous_time
    spread_i = spreads[i]
    Survival_probs_prev = survival_probs[-1]
    
    Survival_probs_current = (1 - R) * Survival_probs_prev / (spread_i * delta_t + (1 - R))
    survival_probs.append(Survival_probs_current)
    
    hazard_rate_i = -np.log(Survival_probs_current / Survival_probs_prev) / delta_t
    hazard_rates.append(hazard_rate_i)
    
    previous_time = t

# Convert lists to NumPy arrays
survival_probs = np.array(survival_probs)
hazard_rates = np.array(hazard_rates)

#----------------------------------------------------------------------------------
# Step 3. Save results into CSV
results_df = pd.DataFrame({
    "Maturity": np.insert(maturities, 0, 0.0),
    "Survival_Probability": survival_probs,
})
results_df["Hazard_Rate"] = np.append([np.nan], hazard_rates)  # align dimensions

output_csv = os.path.join(output_dir, "survival_and_hazard.csv")
results_df.to_csv(output_csv, index=False)
print(f"Saved results to {output_csv}")

#----------------------------------------------------------------------------------
# Step 4. Save plots as .fig (pickle format)
# Survival curve
# --- Build data for survival curve plot ---
times = [0]
survival_steps = [survival_probs[0]]
for i in range(len(maturities)):
    times.extend([maturities[i]])
    survival_steps.extend([survival_probs[i+1]])

plt.figure(figsize=(8, 5))
plt.step(times, survival_steps, where='post')
plt.xlabel('Time (years)')
plt.ylabel('Survival Probability S(t)')
plt.title('Bootstrapped Survival Curve')
plt.grid(True)
plt.savefig(os.path.join(output_dir, "survival_curve.png"))

# --- Build data for hazard rate plot ---
hazard_times = [0]
hazard_steps = [hazard_rates[0]]
for i in range(len(maturities)):
    hazard_times.extend([maturities[i]])
    hazard_steps.extend([hazard_rates[i]])

plt.figure(figsize=(8, 5))
plt.step(hazard_times, hazard_steps, where='post')
plt.xlabel('Time (years)')
plt.ylabel('Default Intensity h(t)')
plt.title('Bootstrapped Default Intensity')
plt.grid(True)
plt.savefig(os.path.join(output_dir, "hazard_rates.png"))
