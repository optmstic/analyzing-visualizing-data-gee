"""
02_deep_analysis.py
Deep multi-dimensional exploration & exact Rui Mendes reconciliation audit
on Eurostat env_air_gge (1990–2024) for Portugal (PT) and EU27_2020.
"""
import os
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "env_air_gge.csv.gz")
df = pd.read_csv(RAW_PATH, compression="gzip", low_memory=False)

# Filter strictly to unit == 'THS_T' (kt CO2e)
sub = df[df["unit"] == "THS_T"].copy()
sub["TIME_PERIOD"] = sub["TIME_PERIOD"].astype(int)

# 1. FULL RECONCILIATION CHECK FOR PT ACROSS ALL YEARS (1990-2024)
pt_ghg = sub[(sub["geo"] == "PT") & (sub["airpol"] == "GHG")].pivot(
    index="TIME_PERIOD", columns="src_crf", values="OBS_VALUE"
)

top_sectors = ["CRF1", "CRF2", "CRF3", "CRF5", "CRF_INDCO2"]
pt_ghg["SUM_GROSS_PARTS"] = pt_ghg[top_sectors].fillna(0).sum(axis=1)
pt_ghg["DIFF_GROSS"] = pt_ghg["TOTX4_MEMO"] - pt_ghg["SUM_GROSS_PARTS"]
pt_ghg["DIFF_NET"] = pt_ghg["TOTXMEMO"] - (pt_ghg["TOTX4_MEMO"] + pt_ghg["CRF4"])

print("=== 1. AUDITOR RECONCILIATION CHECK (PT, 1990–2024) ===")
print(f"Max abs diff (Gross TOTX4_MEMO vs sum of CRF1+2+3+5+INDCO2): {pt_ghg['DIFF_GROSS'].abs().max():.6f} kt")
print(f"Max abs diff (Net TOTXMEMO vs Gross + CRF4 LULUCF):          {pt_ghg['DIFF_NET'].abs().max():.6f} kt")

# Check Energy subsectors sum to CRF1
energy_subs = ["CRF1A1", "CRF1A2", "CRF1A3", "CRF1A4", "CRF1A5", "CRF1B"]
pt_ghg["DIFF_CRF1"] = pt_ghg["CRF1"] - pt_ghg[energy_subs].fillna(0).sum(axis=1)
print(f"Max abs diff (CRF1 vs CRF1A1..1A5 + CRF1B):                  {pt_ghg['DIFF_CRF1'].abs().max():.6f} kt")

# Check Peak Gross Year & Key Milestone Years
peak_gross_yr = pt_ghg["TOTX4_MEMO"].idxmax()
peak_net_yr = pt_ghg["TOTXMEMO"].idxmax()
print(f"\nPT Gross Peak Year: {peak_gross_yr} ({pt_ghg.loc[peak_gross_yr, 'TOTX4_MEMO']:,.2f} kt CO2e)")
print(f"PT Net Peak Year:   {peak_net_yr} ({pt_ghg.loc[peak_net_yr, 'TOTXMEMO']:,.2f} kt CO2e)")

print("\n=== 2. PT KEY MILESTONE YEARS (kt CO2e) ===")
cols_show = ["TOTX4_MEMO", "CRF4", "TOTXMEMO", "CRF1D1", "CRF1D1A", "CRF1D1B", "CRF1A1", "CRF1A3", "CRF1A2", "CRF1A4", "CRF2", "CRF3", "CRF5"]
milestones = [1990, 2000, 2003, 2005, 2010, 2015, 2017, 2019, 2020, 2021, 2022, 2023, 2024]
print(pt_ghg.loc[milestones, cols_show].round(1).to_string())

# 3. 2005 vs 2024 WATERFALL BRIDGE (Mutually Exclusive Subsectors -> TOTX4_MEMO)
print("\n=== 3. PT WATERFALL BRIDGE: 2005 -> 2024 (kt CO2e) ===")
bridge_codes = {
    "CRF1A1": "Energy Industries (Power & Refining)",
    "CRF1A2": "Manufacturing & Construction Energy",
    "CRF1A3": "Domestic Transport",
    "CRF1A4": "Buildings & Other Fuel Combustion",
    "CRF1A5": "Other Energy Combustion",
    "CRF1B":  "Fugitive Emissions from Fuels",
    "CRF2":   "Industrial Processes & Product Use (IPPU)",
    "CRF3":   "Agriculture",
    "CRF5":   "Waste",
    "CRF_INDCO2": "Indirect CO2",
}
y0, y1 = 2005, 2024
tot0 = pt_ghg.loc[y0, "TOTX4_MEMO"]
tot1 = pt_ghg.loc[y1, "TOTX4_MEMO"]
rows = []
for code, label in bridge_codes.items():
    v0 = pt_ghg.loc[y0, code]
    v1 = pt_ghg.loc[y1, code]
    v0 = 0.0 if pd.isna(v0) else v0
    v1 = 0.0 if pd.isna(v1) else v1
    delta = v1 - v0
    pct = (delta / v0 * 100) if v0 != 0 else np.nan
    rows.append((code, label, v0, v1, delta, pct, v1 / tot1 * 100))

bridge_df = pd.DataFrame(rows, columns=["code", "sector", "kt_2005", "kt_2024", "delta_kt", "pct_chg", "share_2024_pct"])
bridge_df = bridge_df.sort_values("delta_kt")
print(bridge_df.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))
print(f"\n2005 Gross Total: {tot0:,.2f} kt -> 2024 Gross Total: {tot1:,.2f} kt | Net Change: {tot1 - tot0:,.2f} kt ({(tot1-tot0)/tot0*100:.2f}%)")
print(f"Sum of deltas:    {bridge_df['delta_kt'].sum():,.2f} kt (reconciliation error = {(tot1-tot0) - bridge_df['delta_kt'].sum():.6f} kt)")

# Also check International Bunkers 2005 -> 2024
b0, b1 = pt_ghg.loc[y0, "CRF1D1"], pt_ghg.loc[y1, "CRF1D1"]
print(f"International Bunkers (Memo, excl.): 2005 = {b0:,.2f} kt -> 2024 = {b1:,.2f} kt (delta = {b1-b0:+,.2f} kt, {(b1-b0)/b0*100:+.1f}%)")
print(f"  of which Intl Aviation (CRF1D1A):  2005 = {pt_ghg.loc[y0, 'CRF1D1A']:,.2f} -> 2024 = {pt_ghg.loc[y1, 'CRF1D1A']:,.2f} ({(pt_ghg.loc[y1, 'CRF1D1A']-pt_ghg.loc[y0, 'CRF1D1A'])/pt_ghg.loc[y0, 'CRF1D1A']*100:+.1f}%)")

# 4. LULUCF VOLATILITY (1990-2024)
print("\n=== 4. PT LULUCF (CRF4) EXTREMES & SIGN FLIPS (1990–2024) ===")
lulucf = pt_ghg[["TOTX4_MEMO", "CRF4", "TOTXMEMO"]].copy()
lulucf["LULUCF_status"] = np.where(lulucf["CRF4"] > 0, "NET EMITTER (+)", "NET SINK (-)")
print("Years as NET EMITTER:", list(lulucf[lulucf["CRF4"] > 0].index))
print("Count emitter years:", (lulucf["CRF4"] > 0).sum(), "/ 35 | sink years:", (lulucf["CRF4"] < 0).sum(), "/ 35")
print("\nTop 5 worst LULUCF emitter years:")
print(lulucf.sort_values("CRF4", ascending=False).head(5).round(1).to_string())
print("\nTop 5 strongest LULUCF sink years:")
print(lulucf.sort_values("CRF4", ascending=True).head(5).round(1).to_string())

# 5. GAS BREAKDOWN RECONCILIATION (2024 PT & EU27)
print("\n=== 5. GAS BREAKDOWN (CO2e, TOTX4_MEMO, 2024) ===")
gas_codes = ["CO2", "CH4_CO2E", "N2O_CO2E", "HFC_CO2E", "PFC_CO2E", "SF6_CO2E", "NF3_CO2E", "HFC_PFC_NSP_CO2E"]
for g in ["PT", "EU27_2020"]:
    g_sub = sub[(sub["geo"] == g) & (sub["TIME_PERIOD"] == 2024) & (sub["src_crf"] == "TOTX4_MEMO")]
    tot = g_sub[g_sub["airpol"] == "GHG"]["OBS_VALUE"].values[0]
    g_map = g_sub.set_index("airpol")["OBS_VALUE"]
    co2 = g_map.get("CO2", 0.0)
    ch4 = g_map.get("CH4_CO2E", 0.0)
    n2o = g_map.get("N2O_CO2E", 0.0)
    fgas = sum(0.0 if pd.isna(g_map.get(c, 0.0)) else g_map.get(c, 0.0) for c in ["HFC_CO2E", "PFC_CO2E", "SF6_CO2E", "NF3_CO2E", "HFC_PFC_NSP_CO2E"])
    print(f"\n{g} 2024 Gross GHG = {tot:,.2f} kt:")
    for name, val in [("CO2", co2), ("CH4 (CO2e)", ch4), ("N2O (CO2e)", n2o), ("F-gases (CO2e)", fgas)]:
        print(f"  {name:16s}: {val:12,.2f} kt ({val/tot*100:5.2f}%)")
    print(f"  Sum of 4 groups : {co2+ch4+n2o+fgas:12,.2f} kt (diff = {tot-(co2+ch4+n2o+fgas):.4f})")

# 6. EU27 MEMBER STATES COMPARISON (2005 vs 2024, TOTX4_MEMO & Sector Shares)
print("\n=== 6. EU27 MEMBER STATES COMPARISON (2005 vs 2024, TOTX4_MEMO) ===")
eu27_members = [
    "AT","BE","BG","CY","CZ","DE","DK","EE","EL","ES","FI","FR","HR","HU",
    "IE","IT","LT","LU","LV","MT","NL","PL","PT","RO","SE","SI","SK"
]
eu_cmp = sub[(sub["geo"].isin(eu27_members + ["EU27_2020"])) & (sub["airpol"] == "GHG") & (sub["src_crf"] == "TOTX4_MEMO") & (sub["TIME_PERIOD"].isin([2005, 2024]))]
eu_piv = eu_cmp.pivot(index="geo", columns="TIME_PERIOD", values="OBS_VALUE")
eu_piv["delta_kt"] = eu_piv[2024] - eu_piv[2005]
eu_piv["pct_chg_05_24"] = (eu_piv[2024] - eu_piv[2005]) / eu_piv[2005] * 100
eu_tot_24 = eu_piv.loc["EU27_2020", 2024]
eu_piv["share_eu27_2024"] = eu_piv[2024] / eu_tot_24 * 100

# Verify sum of 27 members == EU27_2020
members_sum_24 = eu_piv.loc[eu27_members, 2024].sum()
print(f"EU27_2020 2024 Gross = {eu_tot_24:,.2f} kt | Sum of 27 members = {members_sum_24:,.2f} kt | Diff = {eu_tot_24 - members_sum_24:,.2f} kt")
print(eu_piv.sort_values("pct_chg_05_24").round(2).to_string())

# Check Transport share of TOTX4_MEMO across PT vs EU27 in 2024
eu_tr = sub[(sub["geo"].isin(["PT", "EU27_2020"])) & (sub["airpol"] == "GHG") & (sub["src_crf"].isin(["TOTX4_MEMO", "CRF1A1", "CRF1A3", "CRF1A2", "CRF1A4", "CRF2", "CRF3", "CRF5"])) & (sub["TIME_PERIOD"] == 2024)]
eu_tr_p = eu_tr.pivot(index="src_crf", columns="geo", values="OBS_VALUE")
for g in ["PT", "EU27_2020"]:
    eu_tr_p[f"{g}_share_%"] = eu_tr_p[g] / eu_tr_p.loc["TOTX4_MEMO", g] * 100
print("\n=== 7. SECTOR SHARE COMPARISON: PT vs EU27 (2024, % of Gross TOTX4_MEMO) ===")
print(eu_tr_p.round(2).to_string())
