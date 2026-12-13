"""
06_build_notebook.py
Builds the fully reproducible NOVA IMS AVD Jupyter Notebook:
  notebooks/avd_portugal_ghg_analysis.ipynb

Covers:
  - Executive Big Idea & Rui Mendes Persona Alignment
  - Section 1: Data Audit & Zero-Tolerance Reconciliation ('Empty is not zero')
  - Section 2: Chapter 3 Exploratory View (4 Dimensions -> 5 Business Questions)
  - Section 3: Chapter 4 Explanatory View (Q1-Q5) + GC #8 Out-of-the-Box Charts (2)
  - Section 4: Data Limits & Pre-Delivery Rui Mendes Audit Checklist
"""
import os
import nbformat as nbf

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_NB = os.path.join(PROJECT_ROOT, "notebooks", "avd_portugal_ghg_analysis.ipynb")

nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {
    "display_name": "Python 3.12 (avd-gee-project .venv)",
    "language": "python",
    "name": "avd-gee-project",
}
nb.metadata["language_info"] = {
    "name": "python",
    "version": "3.12",
}

cells = []


def md(text: str):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(src: str):
    cells.append(nbf.v4.new_code_cell(src.strip()))


# --- HEADER ---
md("""
# Portugal Greenhouse Gas Emissions Audit (1990–2024)
## NOVA IMS — Analyzing and Visualizing Data (AVD 2026/2027)
**Reader Persona:** **Rui Mendes** (47-year-old CEO, former auditor — *"Do the parts make the whole?"*)  
**Dataset:** Eurostat `env_air_gge` (`ESTAT:ENV_AIR_GGE 1.0`, updated `02/06/2026`, `1990–2024`, unit: `kt / Mt CO₂e`)

---

### Big Idea (1 Sentence — GC #5.1)
> Because Portugal's coal phase-out has already delivered **61.4%** of its 2005–2024 gross emissions cut (**−34.48 Mt CO₂e**), further progress toward 2030/2050 targets is now blocked by stalled **Domestic Transport (35.2% of 2024 gross)**, elevated **non-CO₂ gases (29.7%)**, and **+7.42 Mt** of volatile LULUCF and off-balance-sheet international bunkers—requiring Rui Mendes to reallocate decarbonisation capital away from power generation toward fleet electrification, landfill/agricultural methane abatement, and wildfire-resilient forest management.

### Title-Only Story Test (GC #5.2 — Minimalist IBCS Messages)
Reading **only** the 5 explanatory chart titles tells the complete executive story:
1. **Context (Q1):** *Domestic Transport drives 35% of Portugal's gross emissions*
2. **Tension (Q2):** *Coal phase-out drove 61% of Portugal's 34.5 Mt cut since 2005*
3. **Aha Moment #1 (Q3):** *Non-CO₂ gases make up 30% of Portugal's gross emissions*
4. **Aha Moment #2 (Q4):** *Forest emissions and excluded flights add 7.4 Mt above Portugal's gross total*
5. **Call to Action (Q5):** *Portugal cut gross emissions 40%, ranking 6th across the EU27*
""")

# --- SECTION 1: SETUP & AUDITOR RECONCILIATION ---
md("""
---
## 1. Environment Setup & Rui Mendes Zero-Tolerance Reconciliation Audit
Before plotting a single summary, we enforce Rui Mendes's #1 rule: **every part must sum to its reported whole**, and **empty/null observations are never coerced to zero** (`Empty is not zero`).
""")

code("""
import os
import sys
import json
import pandas as pd
import numpy as np
from IPython.display import Image, display

# Ensure project scripts are importable and Matplotlib uses a writable cache
PROJECT_ROOT = os.path.abspath(os.path.join(os.getcwd(), "..")) if os.path.basename(os.getcwd()) == "notebooks" else os.getcwd()
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

DATA_DIR = os.path.join(PROJECT_ROOT, "data", "powerbi")
CHART_DIR = os.path.join(PROJECT_ROOT, "charts")

fact_totals = pd.read_csv(os.path.join(DATA_DIR, "fact_emissions_totals.csv"))
fact_sector = pd.read_csv(os.path.join(DATA_DIR, "fact_emissions_sector.csv"))
fact_gas = pd.read_csv(os.path.join(DATA_DIR, "fact_emissions_gas.csv"))
fact_wf = pd.read_csv(os.path.join(DATA_DIR, "fact_waterfall_pt_2005_2024.csv"))
dim_sector = pd.read_csv(os.path.join(DATA_DIR, "dim_sector.csv"))
dim_geo = pd.read_csv(os.path.join(DATA_DIR, "dim_geo.csv"))

with open(os.path.join(DATA_DIR, "audit_reconciliation.json")) as f:
    audit = json.load(f)

print(json.dumps(audit, indent=2))
""")

code("""
# Independent Auditor Verification Checks (Rui Mendes #1 Test)
gross_leaves = dim_sector.loc[dim_sector["accounting_scope"] == "Gross Territorial", "src_crf"].tolist()

pt24_leaves_sum = fact_sector[
    (fact_sector["geo"] == "PT") & (fact_sector["year"] == 2024) & (fact_sector["src_crf"].isin(gross_leaves))
]["emissions_kt_co2e"].sum()

pt24_tot = fact_totals[(fact_totals["geo"] == "PT") & (fact_totals["year"] == 2024)].iloc[0]
pt24_gas_sum = fact_gas[(fact_gas["geo"] == "PT") & (fact_gas["year"] == 2024)]["emissions_kt_co2e"].sum()

eu24_members = fact_totals.merge(dim_geo, on="geo")
eu24_members_sum = eu24_members[(eu24_members["geo_role"] != "Benchmark") & (eu24_members["year"] == 2024)]["gross_excl_lulucf_kt"].sum()
eu24_reported = fact_totals[(fact_totals["geo"] == "EU27_2020") & (fact_totals["year"] == 2024)]["gross_excl_lulucf_kt"].values[0]

assert abs(pt24_leaves_sum - pt24_tot["gross_excl_lulucf_kt"]) < 0.05
assert abs((pt24_tot["gross_excl_lulucf_kt"] + pt24_tot["lulucf_kt"]) - pt24_tot["net_incl_lulucf_kt"]) < 0.05
assert abs(pt24_gas_sum - pt24_tot["gross_excl_lulucf_kt"]) < 0.05
assert abs(eu24_members_sum - eu24_reported) < 0.05

print(f"PT 2024 Gross Leaves Sum : {pt24_leaves_sum:,.2f} kt  vs Reported: {pt24_tot['gross_excl_lulucf_kt']:,.2f} kt")
print(f"PT 2024 Net (Gross+LULUCF): {pt24_tot['gross_excl_lulucf_kt'] + pt24_tot['lulucf_kt']:,.2f} kt  vs Reported: {pt24_tot['net_incl_lulucf_kt']:,.2f} kt")
print(f"PT 2024 Gas Sum (4 groups): {pt24_gas_sum:,.2f} kt  vs Reported: {pt24_tot['gross_excl_lulucf_kt']:,.2f} kt")
print(f"EU27 2024 Sum of 27 States: {eu24_members_sum:,.2f} kt  vs Reported: {eu24_reported:,.2f} kt")
print("ALL RECONCILIATION ASSERTIONS PASSED.")
""")

# --- SECTION 2: CHAPTER 3 EXPLORATORY VIEW ---
md("""
---
## 2. Chapter 3 — Exploratory View ("The Field", GC #2)
We explore the dataset across **4 distinct dimensions** before locking our explanatory questions:
1. **Time (`exp_01`):** 35-year trajectory (`1990–2024`) across Gross Territorial, Net incl. LULUCF, and International Bunkers.
2. **Groups/Places & Distribution (`exp_02`):** EU27 cross-section (`N = 27`) exposing extreme right skew (`Mean = 111.75 Mt` vs. `Median = 51.51 Mt = Portugal`).
3. **Measured Quantity Outliers & Data Completeness (`exp_03`):** LULUCF skew (`Median −2.03 Mt` vs. `Mean −0.81 Mt` pulled by 2017 `+15.77 Mt` wildfires) and missingness audit (`181,704` null raw rows = `9.81%`; `44` empty PT 2024 CRF codes = `26.5%`, never zero).
4. **Combination — Time × Sector (`exp_04`):** Shared-scale small multiples exposing Portugal's structural inversion (Power `−83.1%` vs. Transport `−9.2%`).
""")

code("""
# Regenerate all 4 Exploratory charts directly from audited data
import importlib
exp_mod = importlib.import_module("04_generate_exploratory_charts")
exp_mod.build_exp_01()
exp_mod.build_exp_02()
exp_mod.build_exp_03()
exp_mod.build_exp_04()

for fname in [
    "exp_01_pt_timeline_boundaries.png",
    "exp_02_eu27_distribution_skew.png",
    "exp_03_lulucf_volatility_and_missingness.png",
    "exp_04_pt_sector_shift_small_multiples.png",
]:
    display(Image(filename=os.path.join(CHART_DIR, fname), width=920))
""")

md("""
### Logical Bridge from Exploration to Business Questions (GC #2.2 & #2.3)
| Exploratory Signal | Resulting Business Question for Rui Mendes |
| :--- | :--- |
| `exp_04` shows Power shrinking below Buildings while Transport stays high (~18 Mt). | **Q1 (Composition):** *What makes up Portugal's 51.51 Mt CO₂e gross emissions in 2024, and where is remaining emissions mass concentrated?* |
| `exp_01` shows a −40.1% headline drop since 2005, but `exp_04` suggests uneven sector contributions. | **Q2 (Bridge):** *How did Portugal cut gross emissions by 34.48 Mt (−40.1%) from 2005 to 2024, and which sectors delivered—or stalled—the cut?* |
| `exp_04` shows Agriculture (6.92 Mt) and Waste (5.61 Mt) as #2 and #4 emitters, implying heavy non-CO₂ gases. | **Q3 (Gas Mix):** *Which greenhouse gases comprise Portugal's 2024 gross footprint, and how does Portugal's non-CO₂ share compare to the EU27?* |
| `exp_01` and `exp_03` expose wildfire LULUCF spikes (+15.77 Mt in 2017; emitter again in 2024) and +75.6% growth in excluded bunkers. | **Q4 (Boundary Risk):** *Do headline gross reductions tell the full story once volatile LULUCF sinks and off-balance-sheet international bunkers are reconciled?* |
| `exp_02` places Portugal at the exact EU27 median (51.51 Mt, 1.71% share), prompting peer comparison. | **Q5 (Benchmark):** *How does Portugal's 2005–2024 cut (−40.1%) and remaining 2024 sectoral exposure rank against the EU27?* |
""")

# --- SECTION 3: CHAPTER 4 EXPLANATORY VIEW & OOTB ---
md("""
---
## 3. Chapter 4 — Explanatory View ("The Classroom", GC #3, GC #4 & GC #8)
All explanatory charts strictly follow **Rui Mendes's persona constraints**:
- **House Colours:** Navy (`#1F3864`) for focal signal + Grey (`#7F7F7F` / tints) for context + muted Amber (`#D95F02`) sparingly for risk/increases (colour-blind safe; never red vs. green).
- **Chart Tastes:** Includes **Treemap** (`Fig 1`) and **4-Slice Pie Chart** (`Fig 3`, explicitly argued); **zero tables, zero heatmaps, zero 3D, zero donut charts**.
- **Four Text Layers:** Action Title, Supporting Reason with exact numbers/units/period, Small Grey Chart Title + in-chart "So what?" annotations, and Source + Date footer.
""")

code("""
# Regenerate all 5 Explanatory + 2 Out-of-the-Box charts
expl_mod = importlib.import_module("05_generate_explanatory_charts")
expl_mod.build_fig_01()
expl_mod.build_fig_02()
expl_mod.build_fig_02b_ootb()
expl_mod.build_fig_03()
expl_mod.build_fig_03b_ootb()
expl_mod.build_fig_04()
expl_mod.build_fig_05()
""")

# Q1
md("""
### Q1: What makes up Portugal's 51.51 Mt CO₂e gross emissions in 2024?
- **Answer:** **Domestic Transport** alone generates **18.11 Mt CO₂e (35.2%)**—more than a third of the entire gross ledger and **2.6×** larger than #2 **Agriculture (6.92 Mt, 13.4%)**. Manufacturing (**5.81 Mt, 11.3%**), Waste (**5.61 Mt, 10.9%**), and Industrial Processes (**5.15 Mt, 10.0%**) form a tight middle tier, while Power & Refining has shrunk to **4.32 Mt (8.4%)**. All 10 mutually exclusive leaf sectors reconcile to **51,507.10 kt** vs. reported **51,507.09 kt** (diff `0.01 kt`, `100.0%`).
""")

code("""
display(Image(filename=os.path.join(CHART_DIR, "fig_01_treemap_pt_2024_sectors.png"), width=900))
""")

# Q2 + OOTB #1
md("""
### Q2: How did Portugal cut gross emissions by 34.48 Mt (−40.1%) from 2005 to 2024?
- **Answer:** **Power & Refining** delivered **−21.19 Mt (−83.1%)**—accounting for **61.4%** of Portugal's entire net reduction since 2005. Industry & Buildings (`Manufacturing −4.77 + Buildings −3.02 + IPPU −3.01 = −10.80 Mt`) contributed solid secondary cuts. By contrast, **Domestic Transport fell only −1.84 Mt (−9.2%)** and **Waste & Agriculture −1.28 Mt** over 19 years, while **Fugitive Fuels rose +0.62 Mt (+98.6%)**.
- **Audit Check:** `85.99 Mt (2005) − 34.48 Mt (sum of 5 sector group deltas) = 51.51 Mt (2024)` (error `< 0.02 kt`).
- **Out-of-the-Box Pairing #1 (GC #8 — Waterfall Bridge vs. Rank-Crossover Slopegraph, exact same Q2 data):**
  - *What is gained:* Instantly reveals the **structural rank crossover** (Domestic Transport overtaking Power & Industry to become Portugal's #1 emitter while Power plunges from 25.5 to 4.3 Mt and Fugitive slopes upward).
  - *What is lost:* Does not visually stack parts vertically to prove `Start + ΔParts = End` (`86.0 → 51.5 Mt`).
  - *When the plain Waterfall wins:* When an auditor needs direct visual proof that individual sector changes add up exactly from the 2005 total to the 2024 total.
""")

code("""
display(Image(filename=os.path.join(CHART_DIR, "fig_02_waterfall_pt_2005_2024.png"), width=900))
display(Image(filename=os.path.join(CHART_DIR, "fig_02b_ootb_slopegraph_pt_2005_2024.png"), width=900))
""")

# Q3 + OOTB #2
md("""
### Q3: Which greenhouse gases comprise Portugal's 2024 gross footprint vs. the EU27?
- **Answer:** **CO₂** accounts for **36.22 Mt (70.3%)** of Portugal's 2024 gross total, leaving **15.28 Mt (29.7%)** in **non-CO₂ gases**—**CH₄ (9.93 Mt, 19.3%)**, **N₂O (3.45 Mt, 6.7%)**, and **F-gases (1.90 Mt, 3.7%)** (exact sum `51,507.09 kt`, diff `0.00 kt`). Compared to the **EU27** (**80.2% CO₂** / **19.8% non-CO₂**), Portugal carries **+9.8 percentage points** more non-CO₂ exposure (`29.67% − 19.85% = +9.82 pp`), reflecting its higher Agriculture and Waste shares.
- **Justification for Pie Chart (GC #4.2):** Strictly **4 mutually exclusive slices** summing to `100.0%`, ordered clockwise from 12 o'clock, no 3D/donut, directly labelled, showcasing a clean ~70/30 binary split that aligns with Rui Mendes's chart preference.
- **Out-of-the-Box Pairing #2 (GC #8 — Pie Chart vs. Paired 100-Square Audit Waffle Grids):**
  - *What is gained:* Eliminates pie-angle perception error, makes each `1%` literally countable (`70 + 19 + 7 + 4 = 100`), and enables effortless side-by-side comparison showing Portugal's **+10-square** non-CO₂ gap vs. EU27.
  - *What is lost:* Wider two-panel footprint and integer-square rounding (e.g., `6.7%` -> `7 sq.`).
  - *When the plain Pie wins:* Single-entity executive summary showing one dominant share (`70.3%` CO₂) in minimal space.
""")

code("""
display(Image(filename=os.path.join(CHART_DIR, "fig_03_pie_pt_2024_gases.png"), width=920))
display(Image(filename=os.path.join(CHART_DIR, "fig_03b_ootb_waffle_pt_vs_eu27_gases.png"), width=920))
""")

# Q4
md("""
### Q4: Do headline gross cuts tell the full story once LULUCF and International Bunkers are reconciled?
- **Answer:** **No.** Reconciling all three Eurostat accounting boundaries in 2024 adds **+7.42 Mt CO₂e (+14.4%)** above headline gross emissions:
  - **Headline Gross (`TOTX4_MEMO`):** `51.51 Mt`
  - **+ LULUCF (`CRF4`):** `+0.63 Mt` (Portugal's land/forests flipped back to a **net emitter** in 2022 and 2024; across 1990–2024, 8 severe wildfire years—peaking at `+15.77 Mt` in 2017—dragged the mean sink to `−0.81 Mt` vs. median `−2.03 Mt`).
  - **= Net National (`TOTXMEMO`):** `52.14 Mt`
  - **+ Off-Balance-Sheet International Bunkers (`CRF1D1`, excluded from national targets):** `+6.79 Mt` (`+75.6%` since 2005, driven by International Aviation surging **+118.1%** from `2.30 Mt` to `5.01 Mt`).
  - **= Full Reconciled Scope:** **`58.93 Mt CO₂e`**.
""")

code("""
display(Image(filename=os.path.join(CHART_DIR, "fig_04_boundary_reconciliation_lulucf_bunkers.png"), width=920))
""")

# Q5
md("""
### Q5: How does Portugal rank against the EU27 in cuts (2005–2024) and remaining 2024 sector exposure?
- **Answer:** Portugal ranks **#6 of 27 EU Member States** in 2005–2024 Gross GHG reduction (**−40.1%** vs. **EU27 −33.5%**), trailing only Estonia (−46.6%), Greece (−46.4%), Denmark (−46.3%), Finland (−43.8%), and Luxembourg (−42.4%). However, the 2024 sector share comparison reveals a sharp strategic pivot: Portugal is already **−12.9 pp** below the EU27 in Power share (`8.4%` vs. `21.3%`) and **−6.2 pp** lower in Buildings (`8.1%` vs. `14.3%`), leaving its remaining footprint heavily over-indexed in **Domestic Transport (`35.2%` vs. `26.7%`, `+8.5 pp`)** and **Waste Management (`10.9%` vs. `3.7%`, `+7.2 pp`)**.
""")

code("""
display(Image(filename=os.path.join(CHART_DIR, "fig_05_eu27_benchmark_pt_ranking.png"), width=920))
""")

# --- SECTION 4: CHAPTER 5 — THE PAGE ---
md("""
---
## 4. Chapter 5 — "The Page" (Single-Screen Executive Canvas, GC #7)
Distinct from Chapter 4's question-by-question answers, **The Page** integrates all headline KPIs, Rui Mendes's preferred part-to-whole visuals (Treemap + 4-Slice Pie + 2005→2024 Audit Waterfall), and three concrete capital allocation decisions onto a **single 16:9 IBCS screen** — so a CEO who sees *only* The Page can act immediately. (Full Power BI `.pbix` + DAX build guide: `docs/powerbi_the_page_guide.md`.)
""")

code("""
page_mod = importlib.import_module("07_generate_the_page")
page_mod.build_the_page()
display(Image(filename=os.path.join(CHART_DIR, "the_page_executive_dashboard.png"), width=980))
""")

# --- SECTION 5: DATA LIMITS & AUDIT ---
md("""
---
## 5. Data Limits ("What the Data Cannot Answer" — GC #3.3) & Pre-Delivery Audit
1. **Territorial vs. Consumption-Based Footprint:** Eurostat `env_air_gge` measures **territorial** emissions inside national borders; it excludes carbon embodied in imported goods (Scope 3 trade leakage).
2. **No Economic or Demographic Denominators Inside This File:** Without GDP, population, vehicle-km, or tourism arrivals joined externally, `env_air_gge` cannot disentangle efficiency gains from recessionary output drops (e.g., 2011–2013 Eurozone crisis or 2020 COVID-19 lock-down).
3. **No Abatement Cost Curves (EUR / t CO₂e):** The inventory identifies *where* emissions sit and *where* reductions stalled, but capital allocation budgets require external marginal abatement cost estimates.
4. **Provisional Revisions & GWP Conventions:** National UNFCCC/Eurostat inventories are routinely recalculated when emission factors or IPCC Global Warming Potentials (GWP100) update; all figures here reflect the exact `02/06/2026` Eurostat release.

### Rui Mendes Persona & Craft Audit Checklist
- [x] Zero-tolerance reconciliation passed (`diff <= 0.01 kt` across Gross, Net, Gas, and EU27 totals).
- [x] Empty/null records audited (`181,704` raw rows = `9.81%`; `44` PT 2024 CRF codes = `26.5%`) and never coerced to zero.
- [x] Part-against-whole framing drives all 5 business questions.
- [x] Includes **Treemap** (`Fig 1`) and argued **Pie Chart** (`Fig 3`); **zero tables, zero heatmaps, zero 3D, zero donut charts**.
- [x] House colours **Navy (`#1F3864`)** and **Grey (`#7F7F7F`)** applied consistently on every chart (+ muted Amber `#D95F02` sparingly for alerts).
- [x] All 4 mandatory text layers + exact units (`kt / Mt CO₂e`) + exact periods (`1990–2024`, `2005–2024`, `2024`) on every chart.
- [x] Two distinct GC #8 Out-of-the-Box charts (`Fig 2b` Rank-Crossover Slopegraph, `Fig 3b` 100-Square Audit Waffle) built on exact same numbers with explicit trade-offs.
""")

nb["cells"] = cells
nbf.validate(nb)

os.makedirs(os.path.dirname(OUT_NB), exist_ok=True)
with open(OUT_NB, "w", encoding="utf-8") as f:
    nbf.write(nb, f)

print(f"Validated and saved reproducible notebook: {OUT_NB} ({len(cells)} cells)")
