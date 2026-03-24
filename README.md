# 🏦 European Banking Financial Dashboard

**Interactive KPI dashboard comparing ING, BNP Paribas & Deutsche Bank — 2018–2023**

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Dash](https://img.shields.io/badge/Dash-2.14+-darkblue)
![Plotly](https://img.shields.io/badge/Plotly-5.17+-brightgreen)

| Tool | Data Source | Banks | Period |
|---|---|---|---|
| Plotly Dash | Annual Reports | ING · BNP Paribas · Deutsche Bank | 2018–2023 |

---

## Project Overview

Financial performance monitoring is a core deliverable in banking advisory and consulting. This project builds an interactive dashboard that tracks and benchmarks 10 key banking KPIs across three major European banks over a 6-year period — covering pre-COVID stability, pandemic stress, and the high-rate recovery cycle of 2022–2023.

**Business question:** How did ING, BNP Paribas, and Deutsche Bank perform across profitability, efficiency, capital adequacy, and asset quality — and which bank navigated the post-COVID rate environment most effectively?

**Key finding:** ING demonstrated the strongest profitability recovery post-COVID, reaching a 14.8% ROE in 2023 — above the 10% industry benchmark. Deutsche Bank's decade-long restructuring translated into meaningful improvement: from a loss-making 2019 (ROE: -9.9%) to a 7.7% ROE in 2023. BNP Paribas maintained the most consistent performance across all cycles, reflecting the resilience of its diversified business model.

---

## Dashboard Features

- **KPI Scorecard** — 2023 snapshot with YoY delta for each bank (ROE, CET1, NPL, Cost-to-Income)
- **Trend Chart** — Any KPI plotted over time for selected banks, with COVID-19 annotation
- **Radar Chart** — Overall health score comparing all banks in a selected year across 6 dimensions
- **Net Profit Waterfall** — Year-by-year profit trajectory per bank
- **KPI Heatmap** — Any metric visualized across all banks and years simultaneously
- **Interactive controls** — Bank filter, metric selector, year slider

---

## Technologies Used

| Tool | Purpose |
|---|---|
| Plotly Dash | Interactive web application framework |
| Plotly Graph Objects | Custom chart building (trend, radar, waterfall, heatmap) |
| pandas | Data loading and transformation |
| Python | Application logic and callbacks |

---

## Project Process

```
Data Collection (Annual Reports — ING, BNP Paribas, Deutsche Bank)
        ↓
Manual Data Compilation → banking_kpis.csv (10 KPIs × 3 banks × 6 years)
        ↓
KPI Definition & Business Interpretation
        ↓
Dashboard Architecture Design (layout, components, interactivity)
        ↓
Chart Building (trend, radar, waterfall, heatmap)
        ↓
Callback Logic — interactive filtering & metric switching
        ↓
Business Commentary & Key Findings
```

---

## Data

- **Source:** ING Group, BNP Paribas, Deutsche Bank — Official Annual Reports & IR Pages
- **Frequency:** Annual | **Period:** 2018–2023 | **N = 18 observations** (3 banks × 6 years)

| KPI | Unit | Interpretation |
|---|---|---|
| ROE | % | Profitability — higher is better, benchmark: 10%+ |
| ROA | % | Asset efficiency — higher is better |
| CET1 Ratio | % | Capital strength (Basel III) — higher is safer |
| NPL Ratio | % | Credit quality — lower is better |
| Cost-to-Income | % | Operational efficiency — lower is better, target: <60% |
| Net Interest Margin | % | Lending profitability — sensitive to ECB rate cycle |

See `data/DATA_DESCRIPTION.md` for full variable definitions.

---

## Project Structure

```
banking-financial-dashboard/
├── README.md
├── requirements.txt
├── app.py                        # Main Dash application
├── data/
│   ├── banking_kpis.csv          # Compiled KPI dataset
│   └── DATA_DESCRIPTION.md       # Variable definitions & sources
└── outputs/
    └── dashboard_screenshot.png  # (add after running)
```

---

## Results & Key Findings

### Profitability (ROE)
- **ING** leads in 2023 at **14.8% ROE** — above the 10% industry benchmark, driven by NIM expansion in the high-rate environment
- **Deutsche Bank** completed its turnaround: from **-9.9% ROE in 2019** to **+7.7% in 2023**
- **BNP Paribas** shows the most stable trajectory, never falling below 7.6% even during COVID

### Efficiency (Cost-to-Income)
- All three banks improved post-2020
- ING is the most efficient at **50.4%** in 2023 — well below the 60% benchmark
- Deutsche Bank shows the most dramatic improvement: from **130.6% in 2019** to **75.2% in 2023**

### Capital Adequacy (CET1)
- All banks comfortably above regulatory minimums (4.5%) and internal targets (~12%)
- BNP Paribas at **13.9%** in 2023 — strongest capital position

### Rate Cycle Impact (NIM)
- NIM expanded significantly in 2022–2023 across all banks, reflecting ECB rate hikes
- ING benefited most: NIM rose from **1.71% (2021)** to **2.15% (2023)**

---

## What I Learned

- How to structure a multi-page Dash application with reactive callbacks — metric changes propagate instantly across all charts
- The difference between accounting metrics (ROE, ROA) and regulatory metrics (CET1) — and why analysts need both
- How the ECB rate cycle directly impacts Net Interest Margin — and how to show that story visually
- Waterfall charts as a storytelling tool for multi-year profit trajectory — more intuitive than bar charts for showing turning points
- Radar charts for multi-dimensional benchmarking — normalizing different KPIs to a single 0–1 scale

---

## What Could Be Improved

- **Live data via ECB API** — automate data ingestion instead of manual CSV compilation
- **Quarterly granularity** — annual data masks intra-year dynamics; quarterly would show rate impact more precisely
- **Peer expansion** — add HSBC, Santander, UniCredit for a fuller European benchmark
- **Forecast module** — add simple trend projections for 2024–2025 based on consensus analyst estimates
- **Export functionality** — allow users to download filtered charts as PNG or data as Excel

---

## How to Run the Project

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/banking-financial-dashboard.git
cd banking-financial-dashboard

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py

# 4. Open in browser
# → http://localhost:8050
```

---

## Video Presentation

📹 *Coming soon — walkthrough of dashboard features and key banking insights*
