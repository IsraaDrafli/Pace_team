import pandas as pd
import numpy as np

# ==============================
# 1. LOAD DATA
# ==============================
df = pd.read_csv("fixed_zones.csv")

# ==============================
# 2. CLEAN NUMERIC COLUMNS
# ==============================
df["CAPITAL_ASSURE"] = pd.to_numeric(df["CAPITAL_ASSURE"], errors="coerce").fillna(0)
df["ZONE_SCORE"] = pd.to_numeric(df["ZONE_SCORE"], errors="coerce").fillna(0)
df["VULNERABILITY"] = pd.to_numeric(df["VULNERABILITY"], errors="coerce").fillna(0)

# ==============================
# 3. TOTAL PORTFOLIO
# ==============================
total_portfolio = df["CAPITAL_ASSURE"].sum()

print("=" * 50)
print("TOTAL PORTFOLIO")
print(total_portfolio)
print("=" * 50)

# ==============================
# 4. CAPITAL BY WILAYA
# ==============================
capital_by_wilaya = df.groupby("WILAYA").agg({
    "CAPITAL_ASSURE": "sum",
    "ZONE_SCORE": "mean",
    "VULNERABILITY": "mean"
}).reset_index()

capital_by_wilaya.rename(columns={
    "CAPITAL_ASSURE": "TOTAL_CAPITAL",
    "ZONE_SCORE": "AVG_ZONE_SCORE",
    "VULNERABILITY": "AVG_VULNERABILITY"
}, inplace=True)

# ==============================
# 5. CONCENTRATION RATIO
# ==============================
capital_by_wilaya["CONCENTRATION_RATIO"] = (
    capital_by_wilaya["TOTAL_CAPITAL"] / total_portfolio
)

capital_by_wilaya["PORTFOLIO_PERCENT"] = (
    capital_by_wilaya["CONCENTRATION_RATIO"] * 100
)

# ==============================
# 6. CLASSIFY CONCENTRATION
# ==============================
def classify_concentration(ratio):
    if ratio > 0.10:
        return "Surconcentration"
    elif ratio < 0.01:
        return "Sous concentration"
    else:
        return "Balanced"

capital_by_wilaya["CONCENTRATION_STATUS"] = (
    capital_by_wilaya["CONCENTRATION_RATIO"].apply(classify_concentration)
)

# ==============================
# 7. RISK SCORE
# ==============================
capital_by_wilaya["RISK_SCORE"] = (
    capital_by_wilaya["AVG_ZONE_SCORE"] *
    capital_by_wilaya["AVG_VULNERABILITY"] *
    capital_by_wilaya["CONCENTRATION_RATIO"]
)

# ==============================
# 8. RISK LEVEL
# ==============================
def classify_risk(score):
    if score >= capital_by_wilaya["RISK_SCORE"].quantile(0.75):
        return "High"
    elif score >= capital_by_wilaya["RISK_SCORE"].quantile(0.40):
        return "Medium"
    else:
        return "Low"

capital_by_wilaya["RISK_LEVEL"] = (
    capital_by_wilaya["RISK_SCORE"].apply(classify_risk)
)

# ==============================
# 9. SORT WILAYAS BY RISK
# ==============================
capital_by_wilaya = capital_by_wilaya.sort_values(
    by="RISK_SCORE",
    ascending=False
)

print("\nTOP 10 MOST EXPOSED WILAYAS")
print(capital_by_wilaya.head(10))

# ==============================
# 10. HOTSPOT COMMUNES IN ZONE III
# ==============================


# ==============================
# 11. SCENARIO LOSS ANALYSIS
# ==============================
scenario_losses = {
    "Mild_5%": total_portfolio * 0.05,
    "Moderate_15%": total_portfolio * 0.15,
    "Severe_30%": total_portfolio * 0.30
}

print("\nSCENARIO LOSSES")
for scenario, loss in scenario_losses.items():
    print(f"{scenario}: {loss:,.2f}")

# ==============================
# 12. OPTIONAL RETENTION ESTIMATE
# ==============================
retention_capacity = total_portfolio * 0.3
severe_loss = scenario_losses["Severe_30%"]
stress_ratio = severe_loss / retention_capacity

print("\nRETENTION ANALYSIS")
print("Estimated Retention Capacity:", retention_capacity)
print("Severe Scenario Loss:", severe_loss)
print("Stress Ratio:", round(stress_ratio, 2))

if stress_ratio < 1:
    print("Portfolio can absorb severe loss")
else:
    print("Severe loss exceeds estimated retention capacity")

# ==============================
# 13. KPI SUMMARY
# ==============================
zone3_capital = df[df["ZONE_NEW"] == "III"]["CAPITAL_ASSURE"].sum()

kpi_summary = {
    "Total Portfolio": total_portfolio,
    "Total Policies": len(df),
    "Highest Risk Wilaya": capital_by_wilaya.iloc[0]["WILAYA"],
    "Highest Risk Score": capital_by_wilaya.iloc[0]["RISK_SCORE"],
    "Capital in Zone III": zone3_capital,
    "Zone III %": (zone3_capital / total_portfolio) * 100
}

print("\nKPI SUMMARY")
for key, value in kpi_summary.items():
    print(f"{key}: {value}")

# ==============================
# 14. EXPORT RESULTS
# ==============================
capital_by_wilaya.to_csv("wilaya_risk_analysis.csv", index=False)
hotspots.to_csv("hotspot_communes_zone3.csv", index=False)

print("\nFiles exported successfully:")
print("- wilaya_risk_analysis.csv")
print("- hotspot_communes_zone3.csv")

