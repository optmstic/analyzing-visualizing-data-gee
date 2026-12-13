# Portugal's Decarbonisation Ledger (1990–2024)

**NOVA IMS — Analyzing and Visualizing Data (AVD 2026/2027)**  
**Reader Persona:** Rui Mendes (CEO, former statutory auditor — *"Do the parts make the whole?"*)  
**Dataset:** Eurostat `env_air_gge` (`ESTAT:ENV_AIR_GGE 1.0`, updated `02/06/2026`, `1990–2024`, `kt / Mt CO₂e`)

---

## Project Structure
- `data/raw/env_air_gge.csv.gz` — Original Eurostat dataset (`1,852,442` rows, `1990–2024`).
- `data/powerbi/` — Audited, zero-double-counting Star Schema CSVs + `audit_reconciliation.json`.
- `scripts/` — Reproducible Python pipeline (`01`–`08`) generating the Star Schema, 11 minimalist IBCS charts, Chapter 5 *The Page*, executed Jupyter notebook, and publication PDF.
- `charts/` — 4 Exploratory charts (`exp_01`–`exp_04`), 5 Explanatory charts (`fig_01`–`fig_05`), 2 Out-of-the-Box charts (`fig_02b`, `fig_03b`), and `the_page_executive_dashboard.png`.
- `notebooks/avd_portugal_ghg_analysis.ipynb` — Executed end-to-end Jupyter notebook.
- `docs/powerbi_the_page_guide.md` — Power BI Desktop (`.pbix`) layout, IBCS theme JSON, and audited DAX measures.
- `report/avd_portugal_ghg_report.md` & `report/avd_portugal_ghg_report.pdf` — Complete 6-chapter executive report + Appendices.

## Reproduce Everything
```bash
uv sync
uv run python scripts/03_build_powerbi_star_schema.py
uv run python scripts/04_generate_exploratory_charts.py
uv run python scripts/05_generate_explanatory_charts.py
uv run python scripts/07_generate_the_page.py
uv run python scripts/08_build_pdf_report.py
```

Open the notebook in JupyterLab:
```bash
uv run jupyter lab notebooks/avd_portugal_ghg_analysis.ipynb
```
