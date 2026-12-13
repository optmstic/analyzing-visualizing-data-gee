# Power BI Build Blueprint — "The Page" (Chapter 5, GC #7)

This guide reproduces **The Page** (`charts/the_page_executive_dashboard.png`) natively in **Power BI Desktop (`.pbix`)** using the audited Star Schema CSVs in `data/powerbi/`, designed strictly for **Rui Mendes (CEO, former auditor)** under **IBCS** conventions.

---

## 1. Star Schema Data Model (`data/powerbi/`)

Import all 7 CSV files via **Get Data → Text/CSV** and configure single-direction `Many-to-One (*:1)` relationships from the Fact tables to the Dimension tables:

- **Dimensions:**
  - `dim_geo[geo]` → `fact_emissions_sector[geo]`, `fact_emissions_totals[geo]`, `fact_emissions_gas[geo]`
  - `dim_year[year]` → `fact_emissions_sector[year]`, `fact_emissions_totals[year]`, `fact_emissions_gas[year]`
  - `dim_sector[src_crf]` → `fact_emissions_sector[src_crf]`, `fact_waterfall_pt_2005_2024[src_crf]`
- **Zero-Double-Counting Guarantee:** `fact_emissions_sector` contains **strictly mutually exclusive leaf CRF codes** tagged by `dim_sector[accounting_scope]` (`Gross Territorial`, `LULUCF (Net Adjustment)`, `Memo (Off-Balance-Sheet)`). Never sum across scopes without filtering `accounting_scope`.

---

## 2. Theme JSON (Rui Mendes House Colours + IBCS)

Save as `rui_mendes_ibcs_theme.json` and import via **View → Themes → Browse for themes**:

```json
{
  "name": "Rui Mendes IBCS",
  "dataColors": [
    "#1F3864",
    "#7F7F7F",
    "#A6A6A6",
    "#D9D9D9",
    "#262626",
    "#D95F02"
  ],
  "background": "#FFFFFF",
  "foreground": "#262626",
  "tableAccent": "#1F3864",
  "visualStyles": {
    "*": {
      "*": {
        "background": [{ "show": false }],
        "border": [{ "show": false }],
        "dropShadow": [{ "show": false }]
      }
    }
  }
}
```

---

## 3. Audited DAX Measures (Create a `_Measures` Table)

```dax
// --- Core Gross, Net & Off-Ledger Totals (Mt CO2e) ---
Gross Emissions (Mt) =
CALCULATE(
    SUM(fact_emissions_sector[emissions_mt_co2e]),
    dim_sector[accounting_scope] = "Gross Territorial"
)

Reported Gross (Mt) =
DIVIDE(SUM(fact_emissions_totals[gross_excl_lulucf_kt]), 1000)

LULUCF Net Flux (Mt) =
DIVIDE(SUM(fact_emissions_totals[lulucf_kt]), 1000)

Intl Bunkers Memo (Mt) =
DIVIDE(SUM(fact_emissions_totals[intl_bunkers_kt]), 1000)

Off-Ledger Risk (Mt) =
[LULUCF Net Flux (Mt)] + [Intl Bunkers Memo (Mt)]

Full Scope Total (Mt) =
[Reported Gross (Mt)] + [Off-Ledger Risk (Mt)]

// --- Auditor Reconciliation Guard (Must Display 0.00 kt) ---
Audit Diff (kt) =
VAR LeafSumKt =
    CALCULATE(
        SUM(fact_emissions_sector[emissions_kt_co2e]),
        dim_sector[accounting_scope] = "Gross Territorial"
    )
VAR ReportedKt = SUM(fact_emissions_totals[gross_excl_lulucf_kt])
RETURN
ABS(LeafSumKt - ReportedKt)

// --- 2005 Baseline & Reduction % ---
Gross 2005 (Mt) =
CALCULATE([Reported Gross (Mt)], dim_year[year] = 2005)

Change vs 2005 (%) =
DIVIDE([Reported Gross (Mt)] - [Gross 2005 (Mt)], [Gross 2005 (Mt)])

// --- Part-to-Whole Shares ---
Sector Share of Gross (%) =
DIVIDE(
    [Gross Emissions (Mt)],
    CALCULATE([Gross Emissions (Mt)], ALLSELECTED(dim_sector[sector_name]))
)

Non-CO2 Share (%) =
VAR TotalGas = SUM(fact_emissions_gas[emissions_mt_co2e])
VAR NonCO2 =
    CALCULATE(
        SUM(fact_emissions_gas[emissions_mt_co2e]),
        fact_emissions_gas[gas_code] <> "CO2"
    )
RETURN
DIVIDE(NonCO2, TotalGas)

Non-CO2 Gap vs EU27 (pp) =
VAR PTShare = CALCULATE([Non-CO2 Share (%)], dim_geo[geo] = "PT")
VAR EUShare = CALCULATE([Non-CO2 Share (%)], dim_geo[geo] = "EU27_2020")
RETURN
(PTShare - EUShare) * 100
```

---

## 4. One-Screen Canvas Architecture (`16:9` — `1280 × 720 px`)

Set page defaults: **Filter pane hidden** (use top clean slicer for Year if interactive, default `2024`, Country fixed to `Portugal`), **zero tables**, **zero heatmaps**, **zero donut/3D charts**.

| Zone | Visual Type | Fields & Formatting |
| :--- | :--- | :--- |
| **Header (Top)** | Text Box + Horizontal Line | **Title:** *Portugal's Decarbonisation Ledger: Reallocate Capital from Power to Transport & Non-CO₂* (`#1F3864`, 18pt Bold)<br>**Subtitle:** `Portugal (vs. EU27) · GHG Emissions in Mt CO₂e · 2005–2024 AC` (`#595959`, 10pt) |
| **Row 1 (4 KPI Cards)** | New Card Visual (4 callouts, pale `#F8F9FB`, 3px top accent bar) | 1. `[Reported Gross (Mt)]` (`51.5 Mt`, subtitle `[Change vs 2005 (%)]` = `−40.1%`, Navy)<br>2. Transport Share (`35.2%`, `18.1 Mt`, Navy)<br>3. `[Non-CO2 Share (%)]` (`29.7%`, `+9.8 pp vs EU27`, Charcoal)<br>4. `[Off-Ledger Risk (Mt)]` (`+7.4 Mt`, `Full Scope 58.9 Mt`, Amber `#D95F02`) |
| **Row 2 — Left** | **Treemap** *(Rui likes)* | Category: `dim_sector[sector_name]` (filtered to `Gross Territorial`, `2024`) · Values: `[Gross Emissions (Mt)]` · Conditional colour: `Domestic Transport = #1F3864`, all others grey ramp · Data labels ON (`%` + `Mt`), Legend OFF. |
| **Row 2 — Center** | **Waterfall Chart** | Category: `fact_waterfall_pt_2005_2024[sector_name]` · Y-axis: `delta_mt` · Decrease: `#7F7F7F` (highlight Power `#1F3864`), Increase: `#D95F02`, Total: `#1F3864` / `#262626` · Y-axis hidden, Direct data labels ON. |
| **Row 2 — Right** | **Pie Chart** *(Rui likes, 4 slices)* | Legend (hidden): `fact_emissions_gas[gas_name]` · Values: `emissions_mt_co2e` (`2024`, `PT`) · Colours: `CO₂ = #1F3864`, `CH₄ = #6E6E6E`, `N₂O = #A6A6A6`, `F-gases = #D9D9D9` · Direct detail labels (`Category + % + Mt`). |
| **Row 3 (Bottom)** | 3 Text Blocks with 3px vertical left accent bar | Three concise actions tied explicitly to `[Findings 1 & 2]`, `[Finding 3]`, and `[KPI 4]`. |
| **Footer** | Text Box (8pt `#7F7F7F`) | `Source: Eurostat env_air_gge (02/06/2026) · Audit check: diff = 0.01 kt; empty codes excluded (not zero).` |

---

## 5. 7-Point Page Verification Checklist
- [x] Fits one `16:9` screen with zero scrolling.
- [x] Title states the executive decision clearly.
- [x] Top-left leads with reconciled headline KPIs + Treemap.
- [x] Period (`2005–2024 AC`), units (`Mt CO₂e`), and scope (`Portugal vs. EU27`) written explicitly.
- [x] Unified palette (`#1F3864`, `#7F7F7F`, `#262626`, `#D95F02`) across every card and visual.
- [x] Direct labels on every visual; zero detached legends, zero tables, zero heatmaps.
- [x] Source, data date, and audit check printed at the bottom.
