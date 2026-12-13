"""
01_explore_audit.py
Exploratory Analysis & Rui Mendes Reconciliation Audit for Eurostat env_air_gge.
"""
import os
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(PROJECT_ROOT, "data", "raw", "env_air_gge.csv.gz")

print("Loading env_air_gge.csv.gz ...")
df = pd.read_csv(RAW_PATH, compression="gzip", low_memory=False)

print(f"\nShape: {df.shape}")
print("Columns:", list(df.columns))
print("\nFirst 5 rows:")
print(df.head())

print("\nMissing values per column:")
print(df.isna().sum())

for col in ["freq", "unit", "airpol", "src_crf", "geo", "OBS_FLAG"]:
    if col in df.columns:
        vals = df[col].dropna().unique()
        print(f"\nUnique {col} ({len(vals)}): {vals[:30]}")

print(f"\nTIME_PERIOD min={df['TIME_PERIOD'].min()}, max={df['TIME_PERIOD'].max()}")
print("Years count:", df["TIME_PERIOD"].nunique())

# Filter to PT and EU27_2020, unit=THS_T
sub = df[df["unit"] == "THS_T"].copy()
pt = sub[sub["geo"] == "PT"].copy()
eu = sub[sub["geo"] == "EU27_2020"].copy()

print(f"\nPT rows (unit=THS_T): {len(pt)}, years: {pt['TIME_PERIOD'].min()}–{pt['TIME_PERIOD'].max()}")
print(f"EU27_2020 rows (unit=THS_T): {len(eu)}, years: {eu['TIME_PERIOD'].min()}–{eu['TIME_PERIOD'].max()}")

# Check latest year with full PT GHG data
pt_ghg = pt[pt["airpol"] == "GHG"]
print("\nPT GHG non-null counts by year (last 10 years):")
print(pt_ghg.groupby("TIME_PERIOD")["OBS_VALUE"].count().tail(10))

latest_yr = int(pt_ghg.dropna(subset=["OBS_VALUE"])["TIME_PERIOD"].max())
print(f"\nLatest year for PT GHG: {latest_yr}")

# Inspect all src_crf codes available for PT in latest_yr
pt_latest = pt_ghg[pt_ghg["TIME_PERIOD"] == latest_yr].sort_values("src_crf")
print(f"\nPT GHG src_crf codes in {latest_yr} ({len(pt_latest)} rows):")
for _, r in pt_latest.iterrows():
    print(f"  {r['src_crf']:25s} : {r['OBS_VALUE']:12.2f}")

# Check gases in latest_yr for TOTX4_MEMO (Total excl LULUCF and memo) and TOTXMEMO (Total incl LULUCF excl memo)
print(f"\nPT by airpol in {latest_yr} for TOTX4_MEMO and TOTXMEMO:")
pt_gases = pt[(pt["TIME_PERIOD"] == latest_yr) & (pt["src_crf"].isin(["TOTX4_MEMO", "TOTXMEMO", "TOTX4_MEMONIA", "TOTXMEMONIA"]))]
print(pt_gases.pivot(index="airpol", columns="src_crf", values="OBS_VALUE"))
