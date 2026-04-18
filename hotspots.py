import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ==============================
# 1. LOAD DATA
# ==============================
df = pd.read_csv("fixed_zones.csv")

# ==============================
# 2. CLEAN COLUMNS
# ==============================
df["CAPITAL_ASSURE"] = pd.to_numeric(df["CAPITAL_ASSURE"], errors="coerce").fillna(0)
df["ZONE_SCORE"] = pd.to_numeric(df["ZONE_SCORE"], errors="coerce").fillna(0)
df["VULNERABILITY"] = pd.to_numeric(df["VULNERABILITY"], errors="coerce").fillna(0)

# ==============================
# 3. TOTAL PORTFOLIO
# ==============================
total_portfolio = df["CAPITAL_ASSURE"].sum()
total_prime_net = 431604194.41

# estimated retention capacity = 10%
retention_capacity = total_prime_net* 0.7

print("Total portfolio :", total_portfolio)
print("Capacité de rétention estimée :", retention_capacity)

# ==============================
# 4. HOTSPOT CLASSIFICATION
# ==============================
def classify_hotspot(index):
    if index > 1:
        return "Critique (Point chaud)"
    elif index > 0.7:
        return "Modéré"
    else:
        return "Faible"

# ==============================
# 5. HOTSPOTS BY WILAYA
# ==============================
hotspots = df.groupby("WILAYA")["CAPITAL_ASSURE"].sum().reset_index()

hotspots["POINTS_CHAUX_INDICE"] = (
    hotspots["CAPITAL_ASSURE"] / retention_capacity
)

hotspots["POINTS_CHAUX_STATUT"] = (
    hotspots["POINTS_CHAUX_INDICE"].apply(classify_hotspot)
)

hotspots = hotspots.sort_values(
    by="POINTS_CHAUX_INDICE",
    ascending=False
)

# export
hotspots.to_csv("hotspot_wilayas.csv", index=False)
hotspots.to_excel("hotspot_wilayas.xlsx", index=False)

print("\nTOP 20 POINTS CHAUDS PAR WILAYA")
print(hotspots.head(20))

# ==============================
# 6. TOP 10 HOTSPOT COMMUNES
# ==============================
communes_hotspots = (
    df[df["ZONE_NEW"] == "III"]
    .groupby(["WILAYA", "COMMUNE"])["CAPITAL_ASSURE"]
    .sum()
    .reset_index()
)

communes_hotspots["POINTS_CHAUX_INDICE"] = (
    communes_hotspots["CAPITAL_ASSURE"] / retention_capacity
)

communes_hotspots["POINTS_CHAUX_STATUT"] = (
    communes_hotspots["POINTS_CHAUX_INDICE"].apply(classify_hotspot)
)

communes_hotspots = communes_hotspots.sort_values(
    by="POINTS_CHAUX_INDICE",
    ascending=False
)

top10_communes = communes_hotspots.head(10)

# export
top10_communes.to_csv("top10_communes_points_chauds.csv", index=False)
top10_communes.to_excel("top10_communes_points_chauds.xlsx", index=False)

print("\nTOP 10 POINTS CHAUDS COMMUNES")
print(top10_communes)

# ==============================
# 7. GRAPH HOTSPOTS BY WILAYA
# ==============================
top10_wilayas = hotspots.head(10)

plt.figure(figsize=(12, 6))
plt.bar(top10_wilayas["WILAYA"], top10_wilayas["POINTS_CHAUX_INDICE"])
plt.title("Points Chauds par Wilaya")
plt.xlabel("Wilaya")
plt.ylabel("Indice de Point Chaud")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# ==============================
# 8. HOTSPOTS BY SEISMIC ZONE
# ==============================
zone_hotspots = df.groupby("ZONE_NEW")["CAPITAL_ASSURE"].sum().reset_index()

zone_hotspots["ZONE_POINT_CHAUD_INDICE"] = (
    zone_hotspots["CAPITAL_ASSURE"] / retention_capacity
)

zone_hotspots["STATUT"] = (
    zone_hotspots["ZONE_POINT_CHAUD_INDICE"].apply(classify_hotspot)
)

# logical order of zones
zone_order = ["0", "I", "IIa", "IIb", "III"]

zone_hotspots["ZONE_NEW"] = pd.Categorical(
    zone_hotspots["ZONE_NEW"],
    categories=zone_order,
    ordered=True
)

zone_hotspots = zone_hotspots.sort_values("ZONE_NEW")

# export
zone_hotspots.to_csv("zone_hotspots.csv", index=False)
zone_hotspots.to_excel("zone_hotspots.xlsx", index=False)

print("\nPOINTS CHAUDS PAR ZONE SISMIQUE")
print(zone_hotspots)

# ==============================
# 9. GRAPH HOTSPOTS BY ZONE
# ==============================
plt.figure(figsize=(10, 6))
plt.bar(zone_hotspots["ZONE_NEW"], zone_hotspots["ZONE_POINT_CHAUD_INDICE"])

plt.axhline(1, linestyle="--")
plt.axhline(0.7, linestyle="--")

plt.title("Points Chauds par Zone Sismique")
plt.xlabel("Zone Sismique")
plt.ylabel("Indice de Point Chaud")

plt.tight_layout()
plt.show()