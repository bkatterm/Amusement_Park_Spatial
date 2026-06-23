# Spatial Market Access Analysis: Major U.S. Amusement Parks
# BK Research & Analytics
# GitHub: https://github.com/bkatterm/Amusement_Park_Spatial
## Data: Amusement_Parks.csv (74 parks), zcta_demographics.csv (33,622 ZCTAs),
#       cb_2020_us_zcta520_500k.shp (Census TIGER/Line, local)\

# IMPORT LIBRARIES
import numpy as np, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt, warnings
from sklearn.preprocessing import MinMaxScaler
from scipy.stats import mannwhitneyu
warnings.filterwarnings("ignore")

# INGEST DATA FROM CSV
parks_df = pd.read_csv("Amusement_Parks.csv")
zcta_df = pd.read_csv("zcta_demographics.csv")
SHAPEFILE_PATH = r"cb_2020_us_zcta520_500k.shp" # Census ZCTA shapefile (2020, 500k), all companion files must be in project dir

# MANAGE DATA TYPES
parks_df["Patroned_Acres"] = parks_df["Patroned_Acres"].fillna(0) # one null, Park ID 42 NV
zcta_df["ZCTA"] = zcta_df["ZCTA"].astype(str).str.zfill(5) # stored as int, needs leading zeros

# State info derived from first 3-characters of ZCTA (USPS postal code info)
PREFIX_STATE = {} # First 2 of 50 entries shown for display purposes (space saving), see full PREFIX_STATE dict on GitHub.
for i in range(10, 28): PREFIX_STATE[str(i).zfill(3)] = "Massachusetts"
for i in range(28, 30): PREFIX_STATE[str(i).zfill(3)] = "Rhode Island"
# first 2 lines shown -- see full PREFIX_STATE on GitHub
for i in range(30, 32): PREFIX_STATE[str(i).zfill(3)] = "New Hampshire"
for i in range(32, 50): PREFIX_STATE[str(i).zfill(3)] = "Maine"
PREFIX_STATE["034"] = "Vermont"
for i in range(50, 60): PREFIX_STATE[str(i).zfill(3)] = "Vermont"
for i in range(60, 70): PREFIX_STATE[str(i).zfill(3)] = "Connecticut"
for i in range(70, 90): PREFIX_STATE[str(i).zfill(3)] = "New Jersey"
for i in range(90, 150): PREFIX_STATE[str(i).zfill(3)] = "New York"
for i in range(150, 197): PREFIX_STATE[str(i).zfill(3)] = "Pennsylvania"
for i in range(197, 200): PREFIX_STATE[str(i).zfill(3)] = "Delaware"
for i in range(200, 205): PREFIX_STATE[str(i).zfill(3)] = "District of Columbia"
for i in range(205, 220): PREFIX_STATE[str(i).zfill(3)] = "Maryland"
for i in range(220, 247): PREFIX_STATE[str(i).zfill(3)] = "Virginia"
for i in range(247, 270): PREFIX_STATE[str(i).zfill(3)] = "West Virginia"
for i in range(270, 290): PREFIX_STATE[str(i).zfill(3)] = "North Carolina"
for i in range(290, 300): PREFIX_STATE[str(i).zfill(3)] = "South Carolina"
for i in range(300, 320): PREFIX_STATE[str(i).zfill(3)] = "Georgia"
for i in range(320, 350): PREFIX_STATE[str(i).zfill(3)] = "Florida"
for i in range(350, 370): PREFIX_STATE[str(i).zfill(3)] = "Alabama"
for i in range(370, 385): PREFIX_STATE[str(i).zfill(3)] = "Tennessee"
for i in range(385, 400): PREFIX_STATE[str(i).zfill(3)] = "Mississippi"
for i in range(400, 427): PREFIX_STATE[str(i).zfill(3)] = "Kentucky"
for i in range(427, 450): PREFIX_STATE[str(i).zfill(3)] = "Ohio"
for i in range(450, 480): PREFIX_STATE[str(i).zfill(3)] = "Indiana"
for i in range(480, 500): PREFIX_STATE[str(i).zfill(3)] = "Michigan"
for i in range(500, 529): PREFIX_STATE[str(i).zfill(3)] = "Iowa"
for i in range(530, 550): PREFIX_STATE[str(i).zfill(3)] = "Wisconsin"
for i in range(550, 570): PREFIX_STATE[str(i).zfill(3)] = "Minnesota"
for i in range(570, 580): PREFIX_STATE[str(i).zfill(3)] = "South Dakota"
for i in range(580, 590): PREFIX_STATE[str(i).zfill(3)] = "North Dakota"
for i in range(590, 600): PREFIX_STATE[str(i).zfill(3)] = "Montana"
for i in range(600, 620): PREFIX_STATE[str(i).zfill(3)] = "Illinois"
for i in range(620, 660): PREFIX_STATE[str(i).zfill(3)] = "Missouri"
for i in range(660, 680): PREFIX_STATE[str(i).zfill(3)] = "Kansas"
for i in range(680, 700): PREFIX_STATE[str(i).zfill(3)] = "Nebraska"
for i in range(700, 730): PREFIX_STATE[str(i).zfill(3)] = "Louisiana"
for i in range(730, 750): PREFIX_STATE[str(i).zfill(3)] = "Oklahoma"
for i in range(750, 800): PREFIX_STATE[str(i).zfill(3)] = "Texas"
for i in range(800, 820): PREFIX_STATE[str(i).zfill(3)] = "Colorado"
for i in range(820, 832): PREFIX_STATE[str(i).zfill(3)] = "Wyoming"
for i in range(832, 840): PREFIX_STATE[str(i).zfill(3)] = "Idaho"
for i in range(840, 850): PREFIX_STATE[str(i).zfill(3)] = "Utah"
for i in range(850, 870): PREFIX_STATE[str(i).zfill(3)] = "Arizona"
for i in range(870, 890): PREFIX_STATE[str(i).zfill(3)] = "New Mexico"
for i in range(889, 900): PREFIX_STATE[str(i).zfill(3)] = "Nevada"
for i in range(900, 967): PREFIX_STATE[str(i).zfill(3)] = "California"
for i in range(967, 970): PREFIX_STATE[str(i).zfill(3)] = "Hawaii"
for i in range(970, 980): PREFIX_STATE[str(i).zfill(3)] = "Oregon"
for i in range(980, 995): PREFIX_STATE[str(i).zfill(3)] = "Washington"
for i in range(995, 1000): PREFIX_STATE[str(i).zfill(3)] = "Alaska"

zcta_df["prefix_str"] = zcta_df["ZCTA"].str[:3] # Extract prefix
zcta_df["State_Derived"] = zcta_df["prefix_str"].map(PREFIX_STATE) # map prefix to state
zcta_df = zcta_df[zcta_df["State_Derived"].notna() & zcta_df["Population"].notna()].copy() # drop unresolved and null-population rows

# WRANGLE DATA
parks_gdf = gpd.GeoDataFrame(parks_df, geometry=gpd.points_from_xy(parks_df["Longitude"], parks_df["Latitude"]), crs="EPSG:4326").to_crs("EPSG:5070") # convert GeoDataFrame, EPSG:5070 (better for 2D map)

zcta_shp = gpd.read_file(SHAPEFILE_PATH).to_crs("EPSG:5070") # load shapefile
zcta_col = "ZCTA5CE20" if "ZCTA5CE20" in zcta_shp.columns else zcta_shp.columns[0]
zcta_shp = zcta_shp.rename(columns={zcta_col: "ZCTA"})[["ZCTA", "geometry"]]
zcta_geo = zcta_shp.merge(zcta_df, on="ZCTA", how="inner") # inner merge
zcta_geo["centroid"] = zcta_geo.geometry.centroid
zcta_centroids = gpd.GeoDataFrame(zcta_geo, geometry="centroid", crs="EPSG:5070") #centroids for distance calcs

# USER-DEFINED FUNCTION
def compute_market_size(park_geom, zcta_gdf, radius_miles):
    """Buffer park point, find ZCTAs within radius, return population and income totals."""
    within = zcta_gdf[zcta_gdf.geometry.within(park_geom.buffer(radius_miles * 1609.34))] # 1609.34 meters per mile
    return {"population": within["Population"].sum(), "agg_income": within["Agg_Income"].sum(skipna=True), "median_income": within["Median_Inc"].median(skipna=True), "zcta_count": len(within)}

# run at 50, 100, 200 mile rings and merge results back to parks
ring_rows = []
for _, park in parks_gdf.iterrows():
    row = {"Park_ID": park["Park_ID"]}
    for r in [50, 100, 200]:
        ms = compute_market_size(park.geometry, zcta_centroids, r)
        row["pop_" + str(r) + "mi"] = ms["population"]
        row["agg_income_" + str(r) + "mi"] = ms["agg_income"]
        row["med_inc_" + str(r) + "mi"] = ms["median_income"]
    ring_rows.append(row)
parks_gdf = parks_gdf.merge(pd.DataFrame(ring_rows), on="Park_ID")

# distance from ZCTA centroid to nearest park - over 200mi is underserved
zcta_centroids = zcta_centroids.copy()
zcta_centroids["dist_mi"] = zcta_centroids.geometry.distance(parks_gdf.geometry.union_all()) / 1609.34
underserved = zcta_centroids[zcta_centroids["dist_mi"] > 200].copy()
served = zcta_centroids[zcta_centroids["dist_mi"] <= 200].copy()

# opportunity score - population and income weighted equally (40%), proximity (20%) as tiebreaker between otherwise similar ZCTAs
opp = underserved[underserved["Population"] > 0].dropna(subset=["Agg_Income"]).copy()
opp["inv_dist"] = 1.0 / opp["dist_mi"].clip(lower=1.0) # floor at 1 to avoid div/0
opp[["n_pop", "n_inc", "n_inv_dist"]] = MinMaxScaler().fit_transform(opp[["Population", "Agg_Income", "inv_dist"]])
opp["opportunity_score"] = opp["n_pop"] * 0.40 + opp["n_inc"] * 0.40 + opp["n_inv_dist"] * 0.20

# Mann-Whitney U -- nonparametric, income distributions are right-skewed so t-test isn't appropriate
served_inc = served["Median_Inc"].dropna()
unserved_inc = underserved["Median_Inc"].dropna()
stat, p_value = mannwhitneyu(served_inc, unserved_inc, alternative="two-sided")

# Outputs
print("\nTop 10 opportunity ZCTAs:")
print(opp.nlargest(10, "opportunity_score")[["ZCTA", "State_Derived", "Population", "Median_Inc", "opportunity_score"]].to_string(index=False))
print("\nIncome segmentation — served vs. underserved ZCTAs:")
print(f"Served ZCTAs      — median income: ${served_inc.median():,.0f}")
print(f"Underserved ZCTAs — median income: ${unserved_inc.median():,.0f}")
print(f"Mann-Whitney U: {stat:.0f}  |  p-value: {p_value:.4e}")
print(f"{'Statistically significant difference (p < 0.05)' if p_value < 0.05 else 'No statistically significant difference'}")

# VISUALIZE DATA
# Figure 1: Opportunity score choropleth - CONUS 48 only (no medium or large parks occur outside lower 48 in US)
lower48 = [s for s in zcta_df["State_Derived"].unique() if s not in ["Alaska", "Hawaii"]]
opp_conus = gpd.GeoDataFrame(opp[opp["State_Derived"].isin(lower48)], geometry="geometry", crs="EPSG:5070")
parks_conus = parks_gdf[parks_gdf["Location_State"].isin(lower48)]
state_bounds = zcta_geo[zcta_geo["State_Derived"].isin(lower48)].dissolve(by="State_Derived") # state outlines from ZCTA shapefile

fig, ax = plt.subplots(figsize=(14, 8))
state_bounds.plot(ax=ax, color="none", edgecolor="gray", linewidth=0.5)
opp_conus.plot(column="opportunity_score", cmap="YlOrRd", legend=True, legend_kwds={"label": "Opportunity Score (0-1)", "shrink": 0.6}, ax=ax, markersize=3, alpha=0.75)
parks_conus.plot(ax=ax, color="royalblue", markersize=20, zorder=5, label="Major Amusement Park")
ax.set_title("Amusement Park Market Opportunity Scores\n(Underserved ZCTAs: >200 miles from nearest major park)", fontsize=13, fontweight="bold")
ax.legend(loc="lower left", fontsize=9); ax.set_axis_off()
plt.tight_layout(); plt.savefig("opportunity_choropleth.png", dpi=150, bbox_inches="tight")
plt.show(); plt.close()

# Figure 2: income distribution -- served vs underserved
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(served_inc.clip(upper=150000), np.linspace(0, 150000, 50), alpha=0.6, density=True, color="steelblue", label=f"Served ZCTAs (n={len(served_inc):,})")
ax.hist(unserved_inc.clip(upper=150000), np.linspace(0, 150000, 50), alpha=0.6, density=True, color="tomato", label=f"Underserved ZCTAs (n={len(unserved_inc):,})")
ax.axvline(served_inc.median(), color="steelblue", linestyle="--", label=f"Served median: ${served_inc.median():,.0f}")
ax.axvline(unserved_inc.median(), color="tomato", linestyle="--", label=f"Underserved median: ${unserved_inc.median():,.0f}")
ax.set_xlabel("ZCTA Median Household Income ($)", fontsize=11); ax.set_ylabel("Density", fontsize=11)
ax.set_title(f"Income Distribution: Served vs. Underserved ZCTAs\n(Mann-Whitney U, p = {p_value:.2e})", fontsize=12, fontweight="bold")
ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig("income_distribution.png", dpi=150, bbox_inches="tight")
plt.show(); plt.close()
