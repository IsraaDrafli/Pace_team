import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
#This code uses a stochastic model to simulate 10,000 different earthquake scenarios.
#  It varies the Magnitude ($M \sim \text{Normal}(7.3, 0.45)$) and the Distance of each building from the epicenter to calculate the Mean Damage Ratio (MDR).
#  Load Data & Clean Numeric Types
df = pd.read_csv('fixed_zones.csv')
df['CAPITAL_ASSURE'] = pd.to_numeric(df['CAPITAL_ASSURE'], errors='coerce').fillna(0)

#  Filter for Zone III (High Seismicity)
zone_iii = df[df['ZONE_NEW'] == 'III'].copy()

#  Define Structural Vulnerability (MDR)
v_matrix = {
    '1 - Installation Industrielle': 0.15,
    '2 - Installation Commerciale': 0.25,
    'Bien immobilier': 0.40 # Residential is most fragile
}
zone_iii['v_base'] = zone_iii['TYPE'].map(v_matrix).fillna(0.30)

#  Simulation Engine
def run_simulation(data, iterations=10000):
    losses = []
    # Stochastic Magnitudes (Normal distribution around major events like Boumerdes)
    mags = np.random.normal(7.3, 0.45, iterations)
    
    for mag in mags:
        # Distance jitter (simulating varied proximity to epicenter)
        dist = np.random.uniform(5, 40, len(data))
        
        # Intensity Attenuation (MMI Proxy: I = 1.5M - 3*log10(dist))
        mmi = (1.5 * mag) - (3.0 * np.log10(dist))
        
        # Structural Quality Noise (Random variation in build quality)
        noise = np.random.uniform(0.7, 1.3, len(data))
        
        # Calculate Damage Ratio (Exponential growth with intensity)
        mdr = ((mmi / 11)**5.5) * data['v_base'] * noise
        mdr = mdr.clip(0, 1.0) # Limit to 100% damage
        
        # Total loss for this specific iteration
        losses.append((data['CAPITAL_ASSURE'] * mdr).sum())
        
    return np.array(losses)

#  Execute and Plot
losses = run_simulation(zone_iii)
pml_99 = np.percentile(losses, 99)

plt.figure(figsize=(10, 6))
plt.hist(losses / 1e9, bins=50, color='#085424', alpha=0.7)
plt.axvline(pml_99 / 1e9, color='black', linestyle='--', label=f'PML 99%: {pml_99/1e9:.1f}B')
plt.title('Zone III: Distribution of Potential Earthquake Losses', fontsize=14)
plt.xlabel('Loss in Billion DZD')
plt.ylabel('Frequency')
plt.legend()
plt.show()

