# Portugal's Decarbonisation Ledger (1990–2024): Reallocating Transition Capital from Power to Transport and Non-CO₂

**Course:** Analyzing and Visualizing Data (AVD) — Fall Semester 2026/2027, NOVA IMS  
**Assigned Reader Persona:** Rui Mendes (47-year-old CEO, former auditor)  
**Organisation Scenario:** LusoTransição Capital, S.A. (Lisbon, Portugal)  
**Group Members:** `[Student Name 1 — Student ID]` · `[Student Name 2 — Student ID]` · `[Student Name 3 — Student ID]`  
**Data Release:** Eurostat `env_air_gge` (`ESTAT:ENV_AIR_GGE 1.0`), updated `02/06/2026` (`1990–2024`, unit: `kt / Mt CO₂e`)

---

## Executive Summary & Big Idea

### Big Idea (One Sentence)
> Because Portugal's coal phase-out has already delivered **61.4%** of its 2005–2024 gross emissions cut (**−34.48 Mt CO₂e**), further national progress is now constrained by stalled **Domestic Transport (35.2% of 2024 gross)**, elevated **non-CO₂ gases (29.7%, +9.8 pp above EU27)**, and **+7.42 Mt CO₂e** of volatile land-use emissions and off-balance-sheet international bunkers—requiring **Rui Mendes** to reallocate LusoTransição Capital's 2026–2030 mandate away from power generation toward fleet electrification, landfill and agricultural methane abatement, and strict full-scope carbon accounting.

### Title-Only Story Check
Reading **only** the five explanatory chart titles in Chapter 4 conveys the full executive narrative from context to call to action:
1. **Context (Q1):** *Domestic Transport drives 35% of Portugal's gross emissions*
2. **Tension (Q2):** *Coal phase-out drove 61% of Portugal's 34.5 Mt cut since 2005*
3. **Aha Moment #1 (Q3):** *Non-CO₂ gases make up 30% of Portugal's gross emissions*
4. **Aha Moment #2 (Q4):** *Forest emissions and excluded flights add 7.4 Mt above Portugal's gross total*
5. **Call to Action (Q5):** *Portugal cut gross emissions 40%, ranking 6th across the EU27*

---

## Chapter 1 — Presentation of the Organisation and Problem Scenario

### 1.1 Organisation Profile: LusoTransição Capital, S.A.
**LusoTransição Capital, S.A.** is a Lisbon-based energy transition and green infrastructure investment firm managing a **€500 million Portuguese Decarbonisation Mandate (2026–2030)** backed by institutional pension funds and European development lenders. Historically, the firm deployed most of its capital into utility-scale wind, solar, and grid projects that helped accelerate Portugal's exit from coal-fired power generation.

### 1.2 The Decision-Maker and Business Problem
The Investment Committee is chaired by **Rui Mendes**, LusoTransição Capital's 47-year-old Chief Executive Officer. Trained as a statutory auditor before moving into executive leadership, Rui Mendes evaluates every capital proposal through a single lens: **"Do the parts make the whole?"** Earlier in his career, a misreconciled subtotal in a board presentation undermined trust in an entire investment thesis. Consequently, he insists on exact part-to-whole reconciliation, explicit treatment of excluded or off-balance-sheet items, plain units and time periods, and visual clarity free of cluttered tables or heatmaps.

As the firm prepares its **2026–2030 Capital Allocation Plan**, Rui Mendes faces a strategic capital deployment problem:
- **Core Decision:** *Where should LusoTransição Capital allocate its €500 million 2026–2030 decarbonisation budget across Portuguese sectors to achieve the highest verifiable emissions impact without falling for misleading headline totals?*
- **Why the Problem Matters:** Public commentary celebrates Portugal's headline **−40.1%** emissions drop since 2005 and treats renewable power expansion as the template for the next decade. If power generation has already been largely decarbonised, continuing to overweight power assets will produce diminishing carbon returns while leaving the largest remaining emitters unfunded—and exposing the fund to reputational risk if volatile wildfire emissions or excluded aviation bunkers undermine net-zero claims.

### 1.3 Analytical Approach and Dataset Fit
This project uses the official **Eurostat Greenhouse Gas Emissions Inventory (`env_air_gge`)** covering **1990–2024** for Portugal and all 27 EU Member States. Because Eurostat publishes audited, mutually exclusive sectoral, gas-level, land-use (LULUCF), and international bunker accounts in standardized CO₂-equivalent units (`kt CO₂e`), it directly supports a **descriptive and diagnostic** part-to-whole audit: quantifying where Portugal's remaining emissions sit today, reconciling exactly what drove the 2005–2024 reduction, separating CO₂ from non-CO₂ gases, exposing off-balance-sheet boundary risks, and benchmarking Portugal against the EU27.

---

## Chapter 2 — Data Sources and Audit Preparation

### 2.1 Dataset Overview
The sole primary dataset is **Eurostat `env_air_gge`** (`ESTAT:ENV_AIR_GGE 1.0`, last updated `02/06/2026`, sourced from EEA/UNFCCC national inventories). The compressed raw file (`data/raw/env_air_gge.csv.gz`) contains **1,852,442 rows** and **11 columns** covering:
- **Time Period:** **35 complete annual periods (`1990–2024`, frequency `A`)**. No partial 2025/2026 year is present, eliminating incomplete-period distortion.
- **Geographies:** **32 reporting entities**, encompassing all **27 EU Member States**, the **`EU27_2020`** official aggregate, and four non-EU European countries (`CH`, `IS`, `NO`, plus `LI`/`UK` sub-series). Our analysis scopes strictly to **Portugal (`PT`)**, all **27 EU Member States**, and **`EU27_2020`**.
- **Units:** Two parallel unit series are stored in the same file (`THS_T` = thousand tonnes / `kt CO₂e` and `MIO_T` = million tonnes / `Mt CO₂e`). All computations filter strictly to **`unit == "THS_T"`** to prevent 2× duplication, then convert to **`Mt CO₂e`** (`÷ 1,000`) for executive readability while retaining `kt` precision for audit checks.
- **Pollutants:** **11 air pollutant codes**, including total greenhouse gases (`GHG`), raw mass (`CH4`, `N2O`), and CO₂-equivalent GWP100 series (`CO2`, `CH4_CO2E`, `N2O_CO2E`, and fluorinated gas sub-series `HFC_CO2E`, `PFC_CO2E`, `SF6_CO2E`, `NF3_CO2E`, `HFC_PFC_NSP_CO2E`).

### 2.2 Critical Data Hazards Resolved Before Visualisation
Two structural hazards in `env_air_gge` would break credibility with an auditor if left unhandled:
1. **Nested Hierarchy Double-Counting:** The `src_crf` column mixes **166 overlapping totals, subtotals, and leaf subsectors** in a single column (for example, `CRF1` already sums `CRF1A` and `CRF1B`, and `TOTX4_MEMO` sums `CRF1`, `CRF2`, `CRF3`, `CRF5`, and `CRF_INDCO2`). Naively summing `OBS_VALUE` across rows inflates national totals by more than 4×. To enforce zero double-counting, our pipeline (`scripts/03_build_powerbi_star_schema.py`) extracts an audited **Star Schema** (`data/powerbi/`) containing strictly **10 mutually exclusive Gross Territorial leaf sectors**, tagged explicitly by accounting boundary:
   - **Gross Territorial (`TOTX4_MEMO`):** `51,507.09 kt` reported vs. `51,507.10 kt` leaf sum (**difference `0.01 kt`**, or `0.00002%`).
   - **Net National (`TOTXMEMO` = Gross + `CRF4` LULUCF):** `51,507.09 + 633.07 = 52,140.16 kt` (**difference `0.00 kt`**).
   - **Gas Reconciliation (4 CO₂e groups on Gross):** `36,224.78 + 9,927.16 + 3,452.64 + 1,902.51 = 51,507.09 kt` (**difference `0.00 kt`**).
   - **EU27 Member Reconciliation (2024 Gross):** Sum of all 27 Member States = `3,017,187.98 kt` = reported `EU27_2020` (**difference `0.00 kt`**).
   - **Off-Balance-Sheet Memo Items (`CRF1D1` International Bunkers):** `6,791.20 kt` (`5,013.50 kt` International Aviation + `1,777.70 kt` International Maritime), kept strictly separate from national totals so they are never mixed inadvertently yet always visible to the CEO.
2. **Missing Values (`Empty is not zero`):** Across the raw file, **181,704 of 1,852,442 rows (`9.81%`)** contain null `OBS_VALUE`. For Portugal's 2024 `GHG` inventory (`N = 166` CRF codes), **111 codes (`66.9%`)** have non-zero values, **44 codes (`26.5%`)** are empty/null (`NaN`), and **11 codes (`6.6%`)** are true reported zeros (`0.00 kt`). Empty codes represent non-applicable or unreported sub-categories (e.g., certain industrial or wetland sub-classes) and are retained as `NaN`—never coerced to zero.

Detailed column schemas and the complete mathematical audit log are documented in **Appendices A and B**.

---

## Chapter 3 — Exploratory View ("The Field")

Following the AVD *Field* methodology ("plot before summarising"), we explored the audited data across **four dimensions**—time, geographies and statistical skew, data completeness, and a time × sector combination—before locking our explanatory questions.

### 3.1 Dimension 1 — Time Trajectory (1990–2024)
![Portugal Gross GHG Emissions 1990–2024](../charts/exp_01_pt_timeline_boundaries.png)

Portugal's gross territorial emissions rose sharply during rapid economic and motorisation growth from **58.91 Mt CO₂e in 1990** to a **2005 baseline of 85.99 Mt CO₂e** (gross peak occurred in 2002 at `86.11 Mt`; net peak including LULUCF occurred in 2005 at `91.31 Mt`). From 2005 to 2024, gross emissions declined **−40.1%** (`−34.48 Mt`) to **51.51 Mt CO₂e**, with an especially steep descent after 2019 coinciding with Portugal's coal exit. However, the aggregate line hides *which* sectors delivered the decline and whether excluded accounting scopes moved in the opposite direction.

### 3.2 Dimension 2 — Geographies and Distribution Skew (EU27, 2024)
![EU27 Emissions Distribution and Skew 2024](../charts/exp_02_eu27_distribution_skew.png)

Plotting the 2024 cross-section across all **27 EU Member States** (`Total = 3,017.19 Mt CO₂e`) reveals severe right skew. Four economies—**Germany (`649.8 Mt`, `21.5%`), France (`367.0 Mt`, `12.2%`), Italy (`363.5 Mt`, `12.0%`), and Poland (`341.0 Mt`, `11.3%`)**—account for **57.1%** of the EU27 total. Consequently, the **EU27 arithmetic mean (`111.75 Mt`)** is **2.17× larger** than the **EU27 median (`51.51 Mt`)**, which is **literally Portugal (Rank #14 of 27, `1.71%` of EU27)**. Applying the Anscombe/skew rule, any comparison against an "average EU country" in absolute tonnes would distort reality; benchmarking must instead use **percentage reductions** and **within-country sector shares**.

### 3.3 Dimension 3 — Data Completeness and Quantity Outliers
![Portugal 2024 Eurostat Category Completeness Audit](../charts/exp_03_lulucf_volatility_and_missingness.png)

Auditing the **166 Eurostat CRF categories** for Portugal in 2024 confirms that **44 codes (`26.5%`)** are empty (`NaN`), distinct from the **11 true zeros (`6.6%`)** and **111 populated categories (`66.9%`)**. Separately, inspecting Portugal's 35-year annual **LULUCF (`CRF4`)** series reveals extreme outlier skew: Portugal's land and forestry sector acted as a carbon sink in **27 of 35 years** (median **`−2.03 Mt/yr`**), but **8 severe wildfire/emitter years**—most dramatically **2017 (`+15.77 Mt`)** and **2003 (`+8.62 Mt`)**, plus recent flips back to net emitter in **2022 (`+1.77 Mt`)** and **2024 (`+0.63 Mt`)**—pull the 35-year mean sink to **`−0.81 Mt/yr`** (60% weaker than the median).

### 3.4 Dimension 4 — Combination: Time × Sector Structural Shift (1990–2024)
![Top 4 Portuguese Sectors 1990–2024 Small Multiples](../charts/exp_04_pt_sector_shift_small_multiples.png)

Slicing time by Portugal's **top four gross sectors** on a shared `0–28 Mt` y-axis exposes a dramatic structural inversion. **Power & Refining (`CRF1A1`)** dropped **−83.1%** from `25.50 Mt` in 2005 to **`4.32 Mt`** in 2024, falling below Manufacturing (`5.81 Mt`) and Agriculture (`6.92 Mt`). Over the same 19 years, **Domestic Transport (`CRF1A3`)** barely moved (`19.94 Mt` → **`18.11 Mt`**, `−9.2%`) and **Agriculture (`CRF3`)** stayed completely flat (`6.95 Mt` → **`6.92 Mt`**, `−0.4%`).

### 3.5 Bridge from Exploration to Five Business Questions
The four exploratory findings directly generate five objective, data-answerable questions for CEO Rui Mendes:
- **Q1 (Composition — from Exploration 4):** *What makes up Portugal's 51.51 Mt CO₂e gross emissions in 2024, and where is the remaining emissions mass concentrated?*
- **Q2 (Variance Bridge — from Explorations 1 & 4):** *How did Portugal cut gross emissions by 34.48 Mt (−40.1%) from 2005 to 2024, and which sectors delivered—or stalled—the reduction?*
- **Q3 (Gas Structure — from Exploration 4):** *Which greenhouse gases comprise Portugal's 2024 gross footprint, and how does Portugal's non-CO₂ share compare to the EU27?*
- **Q4 (Accounting Boundary Risk — from Explorations 1 & 3):** *How much do land-use emissions (LULUCF) and excluded international bunkers add above Portugal's 2024 headline gross total?*
- **Q5 (External Benchmark — from Exploration 2):** *How does Portugal's 2005–2024 gross emissions reduction rank across the EU27?*

---

## Chapter 4 — Explanatory View ("The Classroom")

Every explanatory chart in this chapter adheres strictly to **IBCS minimalist visual standards** and **Rui Mendes's persona constraints**: unified house colours (**Navy `#1F3864`** for Portugal/focus, **Grey `#7F7F7F`/`#D9D9D9`** for context, **Charcoal `#262626`** for baselines/totals, and restrained **Amber `#D95F02`** exclusively for increases/risks), plain-English two-line IBCS headers with explicit units and periods, direct data labels with zero gridlines or detached legends, zero tables, zero heatmaps, zero 3D or donut charts, and exact mathematical reconciliation.

---

### 4.1 Question 1 — Sectoral Composition of Portugal's 2024 Gross Footprint

![Portugal 2024 Gross GHG Sector Treemap](../charts/fig_01_treemap_pt_2024_sectors.png)

- **Answer:** In 2024, **Domestic Transport** alone accounts for **35.2% (`18.11 Mt CO₂e`)** of Portugal's **`51.51 Mt`** gross territorial ledger—more than a third of the national total and **2.6×** larger than the second-largest sector, **Agriculture (`6.92 Mt`, `13.4%`)**. **Manufacturing (`5.81 Mt`, `11.3%`)**, **Waste (`5.61 Mt`, `10.9%`)**, **Buildings & Other (`5.60 Mt`, `10.9%`: Buildings `4.16 Mt` + Fugitive `1.25 Mt` + Indirect CO₂ `0.13 Mt` + Other `0.05 Mt`)**, and **Industrial Processes (`5.15 Mt`, `10.0%`)** form a tightly clustered middle tier. Meanwhile, **Power & Refining**—historically Portugal's dominant emitter—now represents only **8.4% (`4.32 Mt`)**. All 10 mutually exclusive leaf sectors reconcile to `51,507.10 kt` vs. reported `51,507.09 kt` (`diff = 0.01 kt`).
- **Visual Choice Justification:** A **Treemap** directly matches Rui Mendes's chart preference and his core audit question (*"Do the parts make the whole?"*). Encoding each sector as a proportional rectangle inside one unified 100% frame shows immediately that Transport occupies more than one-third of the national canvas, while Navy highlight isolates the strategic priority without distracting colour noise.

---

### 4.2 Question 2 — Reconciling the 2005–2024 Reduction (Waterfall vs. Out-of-the-Box Slopegraph)

![Portugal 2005 to 2024 Gross GHG Waterfall Bridge](../charts/fig_02_waterfall_pt_2005_2024.png)

- **Answer:** Portugal reduced gross territorial emissions by **−34.48 Mt CO₂e (`−40.1%`)**, from **85.99 Mt in 2005** to **51.51 Mt in 2024**. The audit waterfall proves that **Power & Refining (`−21.19 Mt`, `−83.1%`)** single-handedly delivered **61.4%** of the entire net national reduction, driven by renewable deployment and the 2021 closures of the Sines and Pego coal plants. **Industry & Buildings** delivered a combined **−10.80 Mt** (`Manufacturing −4.77 Mt`, `Buildings −3.02 Mt`, `IPPU −3.01 Mt`). In stark contrast, **Domestic Transport fell only −1.84 Mt (`−9.2%`)** and **Waste & Agriculture fell just −1.28 Mt** (`Waste −1.15 Mt`, `Agriculture −0.03 Mt`, minor `−0.10 Mt`) across 19 years, while **Fugitive Fuels rose +0.62 Mt (`+98.6%`)**.
- **Visual Choice Justification:** An **IBCS Vertical Waterfall Bridge** starting strictly at `0` is the canonical auditor's chart for variance analysis: dotted connector lines prove visually and arithmetically that `86.0 − 21.2 − 10.8 − 1.8 − 1.3 + 0.6 = 51.5 Mt`.

#### Out-of-the-Box Alternative #1 (GC #8 — Same Q2 Data): Rank-Crossover Slopegraph
![Out-of-the-Box #1: Rank-Crossover Slopegraph 2005 to 2024](../charts/fig_02b_ootb_slopegraph_pt_2005_2024.png)

Using the **exact same five mutually exclusive sector groups and exact same totals (`85.99 Mt → 51.51 Mt`)**, the minimalist **Slopegraph** re-encodes the 2005–2024 shift as direct trajectories between two vertical rails:
- **What is gained:** Immediately reveals the **structural rank crossover**—Power & Refining plunging diagonally from `25.5 Mt` to `4.3 Mt` (4th place), while nearly flat Domestic Transport (`19.9 → 18.1 Mt`) crosses above both Power and Industry & Buildings to become Portugal's **#1 emitter**, and Fugitive Fuels slopes visibly upward (`0.6 → 1.3 Mt`).
- **What is lost:** Does not stack sector deltas additively from `86.0` to `51.5 Mt`, so the reader cannot visually verify the total net cut (`−34.5 Mt`) by bar height alone.
- **When the plain Waterfall wins:** When an executive board or auditor needs direct visual confirmation that individual positive and negative contributions reconcile precisely from opening balance to closing balance.

---

### 4.3 Question 3 — Greenhouse Gas Composition (4-Slice Pie vs. Out-of-the-Box 10×10 Waffle)

![Portugal 2024 Gross GHG Gas Mix Pie Chart](../charts/fig_03_pie_pt_2024_gases.png)

- **Answer:** **Carbon Dioxide (`CO₂`)** accounts for **70.3% (`36.22 Mt`)** of Portugal's 2024 gross emissions, leaving **29.7% (`15.28 Mt`)** in **non-CO₂ gases**: **Methane (`CH₄`, `9.93 Mt`, `19.3%`)**, **Nitrous Oxide (`N₂O`, `3.45 Mt`, `6.7%`)**, and **Fluorinated Gases (`1.90 Mt`, `3.7%`)**. All four groups reconcile with **`0.00 kt`** error to `51,507.09 kt`. Critically, Portugal's non-CO₂ share (`29.67%`) is **+9.8 percentage points higher** than the **EU27 average (`19.85%`: `80.15%` CO₂ vs. `19.85%` non-CO₂)**, reflecting Portugal's larger relative exposure to Waste landfills (`10.9%` of gross vs. `3.7%` in EU27) and Agriculture (`13.4%` vs. `11.9%`).
- **Explicit Justification for the Pie Chart (GC #4.2):** Although pie charts are frequently misused with many slices or 3D distortion, a **2D pie chart is rigorously justified here** for three reasons: (1) it contains strictly **4 mutually exclusive parts summing to exactly 100.0%**; (2) it aligns directly with Rui Mendes's stated preference for pie charts on simple part-to-whole questions; and (3) ordering slices clockwise from 12 o'clock with direct `%` and `Mt` labels highlights a clean **70% CO₂ vs. 30% non-CO₂** strategic split at a glance.

#### Out-of-the-Box Alternative #2 (GC #8 — Same Q3 Data): Paired 10×10 Audit Waffle Grids
![Out-of-the-Box #2: Paired 10x10 Audit Waffle Grids PT vs EU27](../charts/fig_03b_ootb_waffle_pt_vs_eu27_gases.png)

Using the **exact same 2024 CO₂e gas shares** (Largest-Remainder rounded to exact `100` squares per entity, `1 square = 1%`), paired **10×10 Audit Waffle Grids** compare Portugal (`70` CO₂, `19` CH₄, `7` N₂O, `4` F-gases) side-by-side against the EU27 (`80` CO₂, `12` CH₄, `6` N₂O, `2` F-gases):
- **What is gained:** Eliminates pie-angle perception error, turns shares into **countable 1% audit units**, and visually exposes Portugal's **+10-square (`+9.8 pp`) non-CO₂ gap** versus the EU27—a comparison two side-by-side pies cannot communicate cleanly.
- **What is lost:** Integer-square rounding hides decimal precision (`6.7%` rounds to `7` squares; `3.7%` to `4` squares) and requires a wider canvas footprint.
- **When the plain Pie wins:** When communicating a single entity's simple 70/30 composition inside a compact executive dashboard tile (such as Panel 3 of *The Page* in Chapter 5).

---

### 4.4 Question 4 — Reconciling Off-Balance-Sheet Risks (LULUCF and International Bunkers)

![Portugal 2024 Full-Scope GHG Reconciliation Bridge](../charts/fig_04_boundary_reconciliation_lulucf_bunkers.png)

- **Answer:** Headline gross emissions (`51.51 Mt`) understate Portugal's full climate footprint by **+7.42 Mt CO₂e (`+14.4%`)** once off-balance-sheet items are reconciled:
  - **Headline Gross Territorial (`TOTX4_MEMO`):** **`51.51 Mt`**
  - **+ Land Use & Forestry (`CRF4` LULUCF):** **`+0.63 Mt`** — Portugal's forests flipped from historic sink (median `−2.03 Mt/yr`) to **net emitter in both 2022 (`+1.77 Mt`) and 2024 (`+0.63 Mt`)**, following extreme wildfire shocks such as 2017 (`+15.77 Mt`).
  - **+ Excluded International Bunkers (`CRF1D1`):** **`+6.79 Mt`** (`5.01 Mt` International Aviation + `1.78 Mt` International Maritime). Excluded from national UNFCCC/EU compliance totals, Portugal's international bunkers surged **+75.6%** since 2005—driven by **International Aviation jumping +118.1%** (`2.30 Mt → 5.01 Mt`).
  - **= Full Reconciled 2024 Scope:** **`58.93 Mt CO₂e`**.
- **Visual Choice Justification:** Rather than tangling three overlapping 35-year lines, a crisp **4-bar IBCS reconciliation bridge** starting at `0` lets auditor Rui Mendes verify `51.5 + 0.6 + 6.8 = 58.9 Mt` in two seconds, with muted Amber (`#D95F02`) signalling the two off-ledger additions clearly.

---

### 4.5 Question 5 — Benchmarking Portugal Against the EU27 (2005–2024)

![Portugal vs EU27 Gross GHG Reduction Benchmark 2005 to 2024](../charts/fig_05_eu27_benchmark_pt_ranking.png)

- **Answer:** Portugal reduced gross territorial emissions by **−40.1%** from 2005 to 2024, **ranking #6 out of 27 EU Member States** and outperforming the **EU27 Aggregate (`−33.5%`)** by **6.6 percentage points**, ahead of Spain (`−39.1%`), Germany (`−34.3%`), France (`−33.9%`), and Poland (`−14.6%`), and trailing only Estonia (`−46.6%`), Greece (`−46.4%`), Denmark (`−46.3%`), Finland (`−43.8%`), and Luxembourg (`−42.4%`). Crucially, cross-checking 2024 sector shares against the EU27 explains *why* Portugal's next phase is harder: Portugal is already **−12.9 pp below the EU27 in Power share** (`8.4%` vs. `21.3%`) and **−6.2 pp lower in Buildings** (`8.1%` vs. `14.3%`), leaving its remaining footprint heavily over-indexed in **Domestic Transport (`35.2%` vs. `26.7%`, `+8.5 pp`)** and **Waste (`10.9%` vs. `3.7%`, `+7.2 pp`)**.
- **Visual Choice Justification:** Instead of cramming 27 tiny bars onto one page, an **8-bar minimalist IBCS horizontal ranking** (Top 3 EU leaders, Portugal `#6`, key peers Spain/Germany/Poland, and the EU27 average) starting strictly at `0%` preserves exact length comparison while remaining effortless to scan in three seconds.

---

### 4.6 Data Limits ("What the Data Cannot Answer" — GC #3.3)
To maintain audit-grade causal integrity, four structural limits of `env_air_gge` must be factored into LusoTransição Capital's investment decisions:
1. **Territorial vs. Consumption Accounting:** Eurostat records emissions physically generated inside national borders; it excludes carbon embodied in imported manufactured goods or fuels (Scope 3 trade leakage).
2. **No Economic or Activity Denominators Inside This File:** Without externally joined GDP, population, freight tonne-km, or tourist arrival statistics, inventory changes alone cannot separate true technological decarbonisation from macroeconomic contractions (such as the 2011–2013 Eurozone recession or 2020 COVID-19 lockdowns).
3. **No Marginal Abatement Cost Curves (`€ / t CO₂e`):** The inventory pinpoints *where* tonnes sit and *where* reductions stalled, but ranking individual investment tickets requires external capex-per-tonne abatement cost models.
4. **Inventory Recalculations and GWP100 Conventions:** National UNFCCC/Eurostat series are revised annually when emission factors or IPCC Global Warming Potential factors update; all figures here are anchored strictly to the `02/06/2026` release.

---

## Chapter 5 — The Page (Executive Decision Canvas)

Distinct from Chapter 4's question-by-question exhibits, **The Page** integrates the complete narrative onto a **single 16:9 IBCS screen** (`charts/the_page_executive_dashboard.png`) so that a busy CEO who views **only The Page** can verify reconciliation and act immediately. A complete Power BI Desktop (`.pbix`) implementation blueprint—including Star Schema wiring, Rui Mendes theme JSON, and audited DAX measures such as `[Audit Diff (kt)]`—is provided in `docs/powerbi_the_page_guide.md`.

![Chapter 5 — The Page: Portugal's Decarbonisation Ledger for CEO Rui Mendes](../charts/the_page_executive_dashboard.png)

### 5.1 Design Architecture (7-Point Page Compliance)
- **Z-Pattern & Layout A (KPI Strip First):** Top-left leads immediately with the four reconciled headline KPIs (`51.5 Mt` Gross, `35.2%` Domestic Transport, `29.7%` Non-CO₂, `+7.4 Mt` Off-Ledger Risk), each carrying a benchmark or share denominator.
- **Three Unique, Non-Redundant Visuals:** Row 2 combines Rui Mendes's two preferred part-to-whole forms (**Treemap** + **4-Slice Gas Pie**) flanking his auditor's **2005 → 2024 Waterfall Bridge**. Zero tables, zero heatmaps, zero detached legends, and zero scrolling.
- **Zero-Tolerance Cross-Page Reconciliation:** Every single percentage and subtotal matches across cards, charts, and actions (`35.2%` Transport in Card #2, Treemap, and Action A; `29.7%` Non-CO₂ = `19.3% + 6.7% + 3.7%` and `+9.8 pp` vs. EU27 in Card #3 and Action B; `86.0 − 21.2 − 10.8 − 1.8 − 0.7 = 51.5 Mt` in Waterfall; `51.5 + 0.6 + 6.8 = 58.9 Mt` in Card #4 and Action C).

### 5.2 Actionable Recommendations for CEO Rui Mendes (2026–2030 Mandate)
- **Recommendation A — Pivot CapEx from Power to Domestic Transport `[Findings 1 & 2]`:** Because Power & Refining has already fallen **−83.1%** to just **8.4%** of gross emissions, utility generation can no longer drive portfolio carbon returns. Reallocate the core share of LusoTransição Capital's €500M mandate toward commercial fleet electrification, heavy-duty charging corridors, and rail freight shifting—targeting the **18.1 Mt (`35.2%`)** transport block that declined only `−9.2%` in 19 years.
- **Recommendation B — Carve Out a Dedicated Non-CO₂ Abatement Tranche `[Finding 3]`:** Electrifying vehicles abates CO₂, but cannot touch Portugal's **15.3 Mt (`29.7%`, `+9.8 pp` above EU27)** non-CO₂ base. Establish a dedicated investment tranche for municipal landfill methane capture and waste-to-biogas (**Waste `10.9%`**) alongside precision agriculture and anaerobic manure digestion (**Agriculture `13.4%`**).
- **Recommendation C — Ring-Fence Off-Ledger Carbon Risk `[KPI 4]`:** Adopt a strict fund governance rule prohibiting portfolio companies from relying on Portuguese LULUCF forest offsets—which flipped back to a net emitter in **2022 (`+1.77 Mt`)** and **2024 (`+0.63 Mt`)**—to mask hard-to-abate operational emissions. Simultaneously require full-scope disclosure tracking international aviation and maritime exposure (**`+6.79 Mt`**, up `+75.6%` since 2005, bringing full scope to **`58.93 Mt`**).

---

## Chapter 6 — Conclusions and Critical Review

### 6.1 Organisational Value Created
This analysis protects **LusoTransição Capital, S.A.** from fighting the last decade's battle. By auditing Portugal's 35-year emissions ledger down to `0.01 kt` reconciliation accuracy, the work proves that Portugal's widely praised **−40.1%** reduction (#6 in the EU27) was overwhelmingly a one-off coal-exit windfall (**61.4%** from Power & Refining). Reallocating the €500M 2026–2030 mandate toward **Domestic Transport (`35.2%`)** and **non-CO₂ methane/agriculture abatement (`29.7%`)**—while ring-fencing **+7.42 Mt** of LULUCF and bunker risk—directly aligns capital deployment with Portugal's true remaining abatement frontier.

### 6.2 Key Methodological Difficulties Encountered and Resolved
1. **Eurostat Hierarchical Double-Counting:** Raw `src_crf` rows mix parent totals and leaf sectors. Resolved by building an automated Star Schema pipeline (`scripts/03_build_powerbi_star_schema.py`) with strictly mutually exclusive leaf codes and hard `assert diff < 0.05 kt` reconciliation guards.
2. **Distinguishing Missingness from Zero (`Empty is not zero`):** `9.81%` of raw observations and `26.5%` of PT 2024 CRF codes are empty (`NaN`), distinct from true reported zeros (`6.6%`). Resolved by preserving `NaN` values explicitly and documenting the full `111 + 44 + 11 = 166` audit trail.
3. **Eliminating Visual Clutter Through IBCS Simplification:** Early chart iterations packed multi-panel layouts, all 27 EU countries, overlapping trend lines, and boxed callout paragraphs onto single canvases—creating cognitive overload. Adopting strict **minimalist IBCS** (1 visual = 1 idea, ≤8 items per chart, plain-English two-line headers, crisp zero-baselines, zero floating text boxes) transformed every exhibit into a 3-second executive read.
4. **Cross-Page Rounding Reconciliation:** Visual inspection of *The Page* caught a `0.1 pp` discrepancy between KPI Card #3 (`+9.8 pp` computed from unrounded `29.67% − 19.85%`) and Recommendation B (`+9.9 pp` from rounded `29.7 − 19.8`). Resolved programmatically so every number across the notebook, charts, and *The Page* reconciles identically (`+9.8 pp`).

### 6.3 Critical Self-Assessment and Next Steps
Did this project solve Rui Mendes's business need? **Yes—at the strategic sector-prioritisation level.** Rui Mendes now has an audit-verified, zero-double-counting evidence base proving *where* capital should shift and *which* accounting traps to avoid. However, consistent with the data limits in Section 4.6, this inventory alone cannot price individual investment deals. The immediate Phase 2 extension is to join these audited sector ledgers with **INE Portuguese GDP and fleet-age statistics** and **marginal abatement cost benchmarks (`€ / t CO₂e`)** to build a deal-level investment scoring model.

---

## Appendices (Reference Tables & Technical Audit Trail)

*(In compliance with Rui Mendes's persona preference, detailed reference tables are placed strictly in Appendices rather than the Explanatory View or The Page.)*

### Appendix A — Power BI Star Schema Data Dictionary (`data/powerbi/`)

| File | Grain / Role | Key Fields | Purpose |
| :--- | :--- | :--- | :--- |
| `dim_sector.csv` | 13 mutually exclusive CRF leaf codes | `src_crf`, `sector_name`, `sector_group`, `accounting_scope`, `sort_order` | Enforces zero double-counting across Gross, LULUCF, and Memo scopes. |
| `dim_geo.csv` | 28 geographies | `geo`, `country_name`, `geo_role` | Separates Focus (`PT`), 26 EU peers, and `EU27_2020` benchmark. |
| `dim_year.csv` | 35 years (`1990–2024`) | `year`, `is_esr_baseline_2005`, `is_latest_year`, `period_era` | Standardises 2005 baseline and post-coal era slicing. |
| `fact_emissions_sector.csv` | `geo × year × src_crf` (GHG) | `emissions_kt_co2e`, `emissions_mt_co2e`, `obs_flag` | Powers Treemap, Small Multiples, and Sector Share analysis. |
| `fact_emissions_totals.csv` | `geo × year` (official scopes) | `gross_excl_lulucf_kt`, `lulucf_kt`, `net_incl_lulucf_kt`, `intl_bunkers_kt`, `net_plus_bunkers_kt` | Powers Timeline, EU27 Benchmark, and Full-Scope Reconciliation. |
| `fact_emissions_gas.csv` | `geo × year × 4 gas groups` | `gas_code`, `gas_name`, `emissions_kt_co2e`, `share_pct` | Powers 4-Slice Pie Chart and Paired 10×10 Audit Waffle Grids. |
| `fact_waterfall_pt_2005_2024.csv` | 10 PT Gross leaves (`2005 vs 2024`) | `kt_2005`, `kt_2024`, `delta_kt`, `delta_mt`, `pct_change`, `share_2024_pct` | Powers 2005→2024 Audit Waterfall Bridge and Slopegraph. |

### Appendix B — Complete Mathematical Reconciliation Audit Log (Portugal & EU27, 2024)

| Audit Check | Sum of Parts (`kt CO₂e`) | Official Reported Total (`kt CO₂e`) | Absolute Diff (`kt`) | Status |
| :--- | :---: | :---: | :---: | :---: |
| PT 2024 Gross (10 mutually exclusive leaf sectors) | `51,507.10` | `51,507.09` (`TOTX4_MEMO`) | `0.01` | PASSED |
| PT 2024 Net (`TOTX4_MEMO` + `CRF4` `633.07 kt`) | `52,140.16` | `52,140.16` (`TOTXMEMO`) | `0.00` | PASSED |
| PT 2024 Full Scope (`TOTXMEMO` + `CRF1D1` `6,791.20 kt`) | `58,931.36` | `58,931.36` (computed) | `0.00` | PASSED |
| PT 2024 Gas Mix (`CO2 + CH4 + N2O + F-gases`) | `51,507.09` | `51,507.09` (`TOTX4_MEMO`) | `0.00` | PASSED |
| PT 2005 → 2024 Gross Variance Bridge (10 sector deltas) | `−34,482.54` | `−34,482.56` (`51,507.09 − 85,989.65`) | `0.02` | PASSED |
| EU27 2024 Gross (Sum of 27 individual Member States) | `3,017,187.98` | `3,017,187.98` (`EU27_2020`) | `0.00` | PASSED |
| PT 2024 CRF Code Completeness (`111 + 44 + 11`) | `166` codes | `166` total CRF codes | `0` | PASSED |

### Appendix C — Reproducible Code & Deliverable Inventory
- **Raw Dataset:** `data/raw/env_air_gge.csv.gz` (Eurostat `ESTAT:ENV_AIR_GGE 1.0`, `02/06/2026`).
- **Python Pipeline:** `scripts/01_explore_audit.py` → `02_deep_analysis.py` → `03_build_powerbi_star_schema.py` → `04_generate_exploratory_charts.py` → `05_generate_explanatory_charts.py` → `07_generate_the_page.py` → `06_build_notebook.py`.
- **Executed Notebook:** `notebooks/avd_portugal_ghg_analysis.ipynb` (22 cells, validated and executed end-to-end).
- **Power BI Blueprint:** `docs/powerbi_the_page_guide.md` + audited Star Schema CSVs in `data/powerbi/`.
