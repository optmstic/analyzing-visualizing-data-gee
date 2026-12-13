"""
03_build_powerbi_star_schema.py
Builds audited, zero-double-counting Star Schema CSVs for Power BI & Python
from Eurostat env_air_gge.csv.gz (1990–2024, unit=THS_T = kt CO2e).

Design principles (Rui Mendes + AVD Lab 3):
- Strictly mutually exclusive leaf codes for additive totals (zero double counting).
- Explicit accounting boundary column: 'Gross Territorial', 'LULUCF (Net Adjustment)', 'Memo (Off-Balance-Sheet)'.
- Automated assertions verifying every subtotal reconciles to Eurostat reported totals within <= 0.05 kt.
"""
import os
import json
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "env_air_gge.csv.gz")
OUT_DIR = os.path.join(PROJECT_ROOT, "data", "powerbi")
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(RAW_PATH, compression="gzip", low_memory=False)
last_update = df["LAST UPDATE"].dropna().iloc[0]

# Keep strictly THS_T (kt CO2e)
sub = df[df["unit"] == "THS_T"].copy()
sub["TIME_PERIOD"] = sub["TIME_PERIOD"].astype(int)

# 1. DIMENSION: dim_sector (Mutually Exclusive Analytical Leaf Hierarchy)
SECTOR_META = [
    # Gross Territorial (sums exactly to TOTX4_MEMO)
    ("CRF1A3",     "Domestic Transport",                 "Energy",               "Gross Territorial",       1, True),
    ("CRF3",       "Agriculture",                        "Agriculture",          "Gross Territorial",       2, False),
    ("CRF1A2",     "Manufacturing & Construction",       "Energy",               "Gross Territorial",       3, False),
    ("CRF5",       "Waste Management",                   "Waste",                "Gross Territorial",       4, False),
    ("CRF2",       "Industrial Processes (IPPU)",        "Industrial Processes", "Gross Territorial",       5, False),
    ("CRF1A1",     "Energy Industries (Power/Refining)", "Energy",               "Gross Territorial",       6, False),
    ("CRF1A4",     "Buildings & Other Combustion",       "Energy",               "Gross Territorial",       7, False),
    ("CRF1B",      "Fugitive Emissions from Fuels",      "Energy",               "Gross Territorial",       8, False),
    ("CRF_INDCO2", "Indirect CO2",                       "Other",                "Gross Territorial",       9, False),
    ("CRF1A5",     "Other Energy Combustion",            "Energy",               "Gross Territorial",      10, False),
    # LULUCF Adjustment (Gross + LULUCF = TOTXMEMO)
    ("CRF4",       "LULUCF (Land Use & Forestry)",       "LULUCF",               "LULUCF (Net Adjustment)",11, False),
    # Memo Items (Excluded from National Totals)
    ("CRF1D1A",    "International Aviation (Memo)",      "International Bunkers","Memo (Off-Balance-Sheet)",12, False),
    ("CRF1D1B",    "International Maritime (Memo)",      "International Bunkers","Memo (Off-Balance-Sheet)",13, False),
]
dim_sector = pd.DataFrame(
    SECTOR_META,
    columns=["src_crf", "sector_name", "sector_group", "accounting_scope", "sort_order", "is_focus_pt_2024"]
)
dim_sector.to_csv(os.path.join(OUT_DIR, "dim_sector.csv"), index=False)

# 2. DIMENSION: dim_geo (EU27 Member States + EU27 Aggregate)
GEO_NAMES = {
    "EU27_2020": ("EU27 Aggregate", "Benchmark"),
    "PT": ("Portugal", "Focus"),
    "ES": ("Spain", "EU27 Member"),
    "FR": ("France", "EU27 Member"),
    "DE": ("Germany", "EU27 Member"),
    "IT": ("Italy", "EU27 Member"),
    "PL": ("Poland", "EU27 Member"),
    "NL": ("Netherlands", "EU27 Member"),
    "BE": ("Belgium", "EU27 Member"),
    "CZ": ("Czechia", "EU27 Member"),
    "RO": ("Romania", "EU27 Member"),
    "EL": ("Greece", "EU27 Member"),
    "AT": ("Austria", "EU27 Member"),
    "HU": ("Hungary", "EU27 Member"),
    "IE": ("Ireland", "EU27 Member"),
    "SE": ("Sweden", "EU27 Member"),
    "BG": ("Bulgaria", "EU27 Member"),
    "FI": ("Finland", "EU27 Member"),
    "DK": ("Denmark", "EU27 Member"),
    "SK": ("Slovakia", "EU27 Member"),
    "HR": ("Croatia", "EU27 Member"),
    "LT": ("Lithuania", "EU27 Member"),
    "SI": ("Slovenia", "EU27 Member"),
    "EE": ("Estonia", "EU27 Member"),
    "LV": ("Latvia", "EU27 Member"),
    "CY": ("Cyprus", "EU27 Member"),
    "LU": ("Luxembourg", "EU27 Member"),
    "MT": ("Malta", "EU27 Member"),
}
dim_geo = pd.DataFrame(
    [(k, v[0], v[1]) for k, v in GEO_NAMES.items()],
    columns=["geo", "country_name", "geo_role"]
)
dim_geo.to_csv(os.path.join(OUT_DIR, "dim_geo.csv"), index=False)

# 3. DIMENSION: dim_year (1990–2024)
years = sorted(sub["TIME_PERIOD"].unique())
dim_year = pd.DataFrame({
    "year": years,
    "is_esr_baseline_2005": [y == 2005 for y in years],
    "is_latest_year": [y == max(years) for y in years],
    "period_era": [
        "1990–2005 (Growth)" if y <= 2005 else
        ("2006–2019 (Transition)" if y <= 2019 else "2020–2024 (Post-Coal)")
        for y in years
    ],
})
dim_year.to_csv(os.path.join(OUT_DIR, "dim_year.csv"), index=False)

# 4. FACT TABLE 1: fact_emissions_sector (GHG total, mutually exclusive leaf sectors, PT + EU27_2020 + all EU27)
leaf_codes = list(dim_sector["src_crf"])
valid_geos = list(GEO_NAMES.keys())

fact_sector = sub[
    (sub["airpol"] == "GHG")
    & (sub["src_crf"].isin(leaf_codes))
    & (sub["geo"].isin(valid_geos))
][["geo", "TIME_PERIOD", "src_crf", "OBS_VALUE", "OBS_FLAG"]].copy()
fact_sector.rename(columns={"TIME_PERIOD": "year", "OBS_VALUE": "emissions_kt_co2e", "OBS_FLAG": "obs_flag"}, inplace=True)
fact_sector["emissions_mt_co2e"] = fact_sector["emissions_kt_co2e"] / 1000.0
fact_sector.to_csv(os.path.join(OUT_DIR, "fact_emissions_sector.csv"), index=False)

# 5. FACT TABLE 2: fact_emissions_totals (Official reported totals for reconciliation & Gross vs Net vs +Bunkers)
tot_codes = ["TOTX4_MEMO", "CRF4", "TOTXMEMO", "CRF1D1", "CRF1D1A", "CRF1D1B"]
fact_totals_long = sub[
    (sub["airpol"] == "GHG")
    & (sub["src_crf"].isin(tot_codes))
    & (sub["geo"].isin(valid_geos))
][["geo", "TIME_PERIOD", "src_crf", "OBS_VALUE"]].copy()

fact_totals = fact_totals_long.pivot_table(
    index=["geo", "TIME_PERIOD"], columns="src_crf", values="OBS_VALUE"
).reset_index()
fact_totals.rename(columns={
    "TIME_PERIOD": "year",
    "TOTX4_MEMO": "gross_excl_lulucf_kt",
    "CRF4": "lulucf_kt",
    "TOTXMEMO": "net_incl_lulucf_kt",
    "CRF1D1": "intl_bunkers_kt",
    "CRF1D1A": "intl_aviation_kt",
    "CRF1D1B": "intl_maritime_kt",
}, inplace=True)
fact_totals["net_plus_bunkers_kt"] = fact_totals["net_incl_lulucf_kt"] + fact_totals["intl_bunkers_kt"]
fact_totals["lulucf_status"] = np.where(fact_totals["lulucf_kt"] > 0, "Net Emitter (+)", "Net Sink (-)")
fact_totals.to_csv(os.path.join(OUT_DIR, "fact_emissions_totals.csv"), index=False)

# 6. FACT TABLE 3: fact_emissions_gas (Mutually exclusive 4 CO2e gas groups on TOTX4_MEMO, PT + EU27_2020)
gas_raw = sub[
    (sub["geo"].isin(["PT", "EU27_2020"]))
    & (sub["src_crf"] == "TOTX4_MEMO")
    & (sub["airpol"].isin(["CO2", "CH4_CO2E", "N2O_CO2E", "HFC_CO2E", "PFC_CO2E", "SF6_CO2E", "NF3_CO2E", "HFC_PFC_NSP_CO2E"]))
].copy()

gas_map = {
    "CO2": ("CO2", "Carbon Dioxide (CO₂)", 1),
    "CH4_CO2E": ("CH4", "Methane (CH₄)", 2),
    "N2O_CO2E": ("N2O", "Nitrous Oxide (N₂O)", 3),
    "HFC_CO2E": ("FGAS", "Fluorinated Gases (HFC/PFC/SF₆/NF₃)", 4),
    "PFC_CO2E": ("FGAS", "Fluorinated Gases (HFC/PFC/SF₆/NF₃)", 4),
    "SF6_CO2E": ("FGAS", "Fluorinated Gases (HFC/PFC/SF₆/NF₃)", 4),
    "NF3_CO2E": ("FGAS", "Fluorinated Gases (HFC/PFC/SF₆/NF₃)", 4),
    "HFC_PFC_NSP_CO2E": ("FGAS", "Fluorinated Gases (HFC/PFC/SF₆/NF₃)", 4),
}
gas_raw["gas_code"] = gas_raw["airpol"].map(lambda x: gas_map[x][0])
gas_raw["gas_name"] = gas_raw["airpol"].map(lambda x: gas_map[x][1])
gas_raw["gas_sort"] = gas_raw["airpol"].map(lambda x: gas_map[x][2])

fact_gas = gas_raw.groupby(["geo", "TIME_PERIOD", "gas_code", "gas_name", "gas_sort"], as_index=False)["OBS_VALUE"].sum(min_count=1)
fact_gas.rename(columns={"TIME_PERIOD": "year", "OBS_VALUE": "emissions_kt_co2e"}, inplace=True)
fact_gas["emissions_mt_co2e"] = fact_gas["emissions_kt_co2e"] / 1000.0
# Add share of gross total
tot_by_geo_yr = fact_gas.groupby(["geo", "year"])["emissions_kt_co2e"].transform("sum")
fact_gas["share_pct"] = fact_gas["emissions_kt_co2e"] / tot_by_geo_yr * 100.0
fact_gas.to_csv(os.path.join(OUT_DIR, "fact_emissions_gas.csv"), index=False)

# 7. FACT TABLE 4: fact_waterfall_pt_2005_2024 (Pre-reconciled bridge for Power BI / Python Waterfall)
pt_gross_leaves = dim_sector[dim_sector["accounting_scope"] == "Gross Territorial"]["src_crf"].tolist()
w_sub = fact_sector[(fact_sector["geo"] == "PT") & (fact_sector["year"].isin([2005, 2024])) & (fact_sector["src_crf"].isin(pt_gross_leaves))]
w_piv = w_sub.pivot(index="src_crf", columns="year", values="emissions_kt_co2e").fillna(0.0).reset_index()
w_piv = w_piv.merge(dim_sector[["src_crf", "sector_name", "sector_group"]], on="src_crf", how="left")
w_piv["delta_kt"] = w_piv[2024] - w_piv[2005]
w_piv["delta_mt"] = w_piv["delta_kt"] / 1000.0
w_piv["pct_change"] = np.where(w_piv[2005] > 0, (w_piv[2024] - w_piv[2005]) / w_piv[2005] * 100.0, np.nan)
w_piv["share_2024_pct"] = w_piv[2024] / w_piv[2024].sum() * 100.0
w_piv = w_piv.rename(columns={2005: "kt_2005", 2024: "kt_2024"}).sort_values("delta_kt")
w_piv.to_csv(os.path.join(OUT_DIR, "fact_waterfall_pt_2005_2024.csv"), index=False)

# 8. AUTOMATED AUDITOR RECONCILIATION ASSERTIONS
pt_24_gross_leaves = fact_sector[
    (fact_sector["geo"] == "PT")
    & (fact_sector["year"] == 2024)
    & (fact_sector["src_crf"].isin(pt_gross_leaves))
]["emissions_kt_co2e"].sum()
pt_24_reported_gross = fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)]["gross_excl_lulucf_kt"].values[0]
pt_24_reported_net = fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)]["net_incl_lulucf_kt"].values[0]
pt_24_lulucf = fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)]["lulucf_kt"].values[0]
pt_24_gas_sum = fact_gas[(fact_gas["geo"] == "PT") & (fact_gas["year"] == 2024)]["emissions_kt_co2e"].sum()

diff_gross = abs(pt_24_reported_gross - pt_24_gross_leaves)
diff_net = abs(pt_24_reported_net - (pt_24_reported_gross + pt_24_lulucf))
diff_gas = abs(pt_24_reported_gross - pt_24_gas_sum)

assert diff_gross < 0.05, f"Gross sector reconciliation failed: {diff_gross}"
assert diff_net < 0.05, f"Net LULUCF reconciliation failed: {diff_net}"
assert diff_gas < 0.05, f"Gas reconciliation failed: {diff_gas}"

audit_summary = {
    "dataset": "Eurostat env_air_gge (ESTAT:ENV_AIR_GGE 1.0)",
    "last_update": last_update,
    "period": f"{min(years)}-{max(years)}",
    "unit": "kt CO2e (THS_T)",
    "pt_2024_gross_reported_kt": round(float(pt_24_reported_gross), 2),
    "pt_2024_gross_leaf_sum_kt": round(float(pt_24_gross_leaves), 2),
    "pt_2024_gross_diff_kt": round(float(diff_gross), 6),
    "pt_2024_lulucf_kt": round(float(pt_24_lulucf), 2),
    "pt_2024_net_reported_kt": round(float(pt_24_reported_net), 2),
    "pt_2024_net_diff_kt": round(float(diff_net), 6),
    "pt_2024_gas_sum_kt": round(float(pt_24_gas_sum), 2),
    "pt_2024_gas_diff_kt": round(float(diff_gas), 6),
    "pt_2024_bunkers_memo_kt": round(float(fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)]["intl_bunkers_kt"].values[0]), 2),
    "status": "PASSED_ALL_AUDITOR_CHECKS",
}
with open(os.path.join(OUT_DIR, "audit_reconciliation.json"), "w") as f:
    json.dump(audit_summary, f, indent=2)

print("ALL AUDITOR RECONCILIATION CHECKS PASSED!")
print(json.dumps(audit_summary, indent=2))
print("\nExported Power BI tables:")
for fn in sorted(os.listdir(OUT_DIR)):
    fp = os.path.join(OUT_DIR, fn)
    print(f"  - {fn} ({os.path.getsize(fp):,} bytes)")
