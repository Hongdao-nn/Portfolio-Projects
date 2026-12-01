# FMCG Demand Forecasting & Replenishment Risk Core

An end-to-end **28-day SKU-level demand forecasting and inventory risk prioritization pipeline** built on the public Walmart M5 Foods dataset. The project translates machine learning demand forecasts into actionable supply-chain replenishment decisions and stress-tests the plan against inbound supply disruptions.

> **Transparency & Scope Disclosure:** The underlying sales, calendar, and pricing data come from the **public Walmart M5 Forecasting competition dataset** (not proprietary corporate or Nestlé data). On-hand inventory, inbound supply, safety stock, shortages, excess, and sales value at risk are **simulated portfolio assumptions** designed to demonstrate supply-chain decision logic.

---

## Executive Summary & Key Results

| Metric / KPI | Lag-28 Baseline | XGBoost Model | Impact / Outcome |
| :--- | :---: | :---: | :--- |
| **Holdout MAE** (Days `1886–1913`) | `5.68` units/day | **`4.77` units/day** | **`-16.10%` error reduction** |
| **Aggregate Abs. Error Rate (WAPE)** | `54.31%` | **`45.56%`** | **`-8.75 pts`** improvement |
| **Signed Forecast Bias Rate** | `+1.17%` | **`-0.04%`** | Near-zero aggregate bias |
| **3-Fold Expanding CV MAE** | `6.21 / 5.74 / 5.92` | **`4.67 / 5.09 / 4.83`** | Outperforms baseline on all 3 folds |
| **Base Stockout-Risk SKUs** | — | `45 / 100` SKUs | **`$4,496.38`** simulated value at risk |
| **Excess-Inventory SKUs** | — | `36 / 100` SKUs | Flagged to reduce or redistribute |
| **-20% Inbound Stress Test** | — | `49 / 100` SKUs (`+4` new) | **`$4,882.90`** risk (**`+$386.52`** / `+8.6%`) |

---

## Business Problem & Decision Framework

In FMCG supply chain planning, forecasting accuracy only creates business value when translated into **inventory allocation and risk mitigation**:

1. **Predict Future Demand (`28-day horizon`)**: Forecast daily unit demand across the top `100` high-volume `FOODS` SKUs in store `CA_1` (`FOODS_1`: 9 SKUs, `FOODS_2`: 10 SKUs, `FOODS_3`: 81 SKUs; `191,300` daily rows).
2. **Translate Forecasts into Replenishment Actions**: Compare 28-day forecasted demand against simulated available supply (`on_hand + inbound`) and a `25%` safety stock buffer:
   - **Replenish or expedite (`45` SKUs)**: `forecast_units > available_units` (hard stockout risk), prioritized by `simulated_sales_value_at_risk`.
   - **Reduce or redistribute (`36` SKUs)**: `available_units > forecast_units + safety_stock_units` (overstock / working-capital tie-up).
   - **Monitor (`19` SKUs)**: Forecasted demand is covered, but available stock dips below the `forecast + safety_stock` target (safety buffer erosion).
3. **Stress-Test Supply Resilience (`-20%` Inbound Shock)**: Quantify how a 20% inbound shipment cut increases financial exposure and pushes borderline `Monitor` SKUs into active stockout risk.

---

## Pipeline Architecture

```mermaid
flowchart LR
    A["Raw M5 Data<br/>(sales, calendar, sell_prices)"] --> B["prepare<br/>Top 100 FOODS SKUs (CA_1)<br/>Leakage-Free Lags >= 28d"]
    B --> C["baseline<br/>Seasonal Lag-28 Benchmark"]
    B --> D["model<br/>3-Fold Expanding CV + Holdout<br/>XGBoost Regressor"]
    D --> E["kpis<br/>Simulated Inventory &<br/>Replenishment Prioritization"]
    E --> F["stress_test.py<br/>-20% Inbound Disruption<br/>Incremental Value at Risk"]
    D --> G["visualize.py<br/>Executive Charts"]
    E --> G
    F --> G
```

---

## Visual Insights

### 1. Model Accuracy Benchmark (CV Folds & 28-Day Holdout)
XGBoost consistently outperforms the `lag_28` naive seasonal baseline across all three expanding-window validation folds (`-24.7%`, `-11.4%`, `-18.5%`) and on the unseen 28-day holdout (`-16.10%` MAE), while reducing aggregate forecast bias to `-0.04%`.

![Model Benchmark](./images/01_model_benchmark.png)

### 2. Daily Holdout Tracking & Sub-Department Performance
At the aggregate portfolio level, XGBoost tracks weekly shopping cycles smoothly without echoing one-off lag-28 spikes, lowering MAE across all three Foods sub-departments (`FOODS_1`: `-4.1%`, `FOODS_2`: `-28.1%`, `FOODS_3`: `-15.8%`).

![Holdout Tracking & Sub-Department Performance](./images/02_holdout_forecast_and_departments.png)

### 3. Replenishment Decision Matrix & Priority SKUs
Out of 100 SKUs, `45` require replenishment/expediting (`$4,496.38` simulated sales value at risk), led by `FOODS_3_120` (`$570`), `FOODS_3_785` (`$385`), and `FOODS_3_324` (`$359`).

![Replenishment Decision Matrix](./images/03_replenishment_risk_matrix.png)

### 4. Inbound Disruption Stress Test (-20% Inbound Supply)
Under a 20% inbound supply cut, total simulated sales value at risk rises by `+$386.52` (`+8.6%`) to `$4,882.90`, and `4` previously covered SKUs (`FOODS_3_295`, `FOODS_1_161`, `FOODS_3_318`, `FOODS_3_377`) cross into stockout risk.

![Supply Disruption Stress Test](./images/04_supply_disruption_stress_test.png)

---

## Modeling & Leakage-Free Validation Design

- **Horizon Alignment (`HORIZON = 28`)**: Every autoregressive feature in [`src/pipeline.py`](./src/pipeline.py) uses a minimum 28-day lag (`lag_28`, `lag_35`, `lag_42`, `rolling_mean_28` & `rolling_std_28` shifted by `28` days, and `price_change_28`) so no post-cutoff sales information leaks into multi-step 28-day predictions.
- **Known-in-Advance Context Assumption**: Calendar attributes (`wday`, `month`, `year`, `is_event`, `snap_CA`) and scheduled retail price (`sell_price`) are treated as known ahead of the 28-day planning window, reflecting standard FMCG promo/pricing calendars.
- **Intermittent / Zero-Sales Edge Case**: Five SKUs recorded `0` sales in the 28 days prior to holdout. For rebounding items (`FOODS_3_785`, `FOODS_3_324`), XGBoost captured demand recovery (`128.4` vs `108` actual; `119.8` vs `74` actual) where the `lag_28` baseline predicted `0`. Conversely, two items that remained at `0` through holdout (`FOODS_1_004`, `FOODS_1_043`, last sold on day `1834`) received non-zero global-model forecasts — highlighting why production deployment should pair ML forecasts with an active/delisted SKU status flag.

---

## Project Structure

```text
fmcg-forecast-core/
├── images/
│   ├── 01_model_benchmark.png
│   ├── 02_holdout_forecast_and_departments.png
│   ├── 03_replenishment_risk_matrix.png
│   └── 04_supply_disruption_stress_test.png
├── outputs/
│   ├── baseline_metrics.csv
│   ├── baseline_predictions.csv
│   ├── business_kpis.csv
│   ├── cv_metrics.csv
│   ├── executive_summary.md
│   ├── holdout_predictions.csv
│   ├── model_metrics.csv
│   ├── selected_scope.json
│   └── stress_test_kpis.csv
├── src/
│   ├── pipeline.py       # Data prep, lag-28 baseline, expanding CV + XGBoost, KPIs
│   ├── stress_test.py    # -20% inbound supply shock simulation
│   └── visualize.py      # Generates the 4 executive charts in images/
├── .gitignore
└── requirements.txt
```

*(Raw M5 CSVs under `data/raw/`, processed tables under `data/processed/`, and trained binaries under `models/` are excluded via `.gitignore`.)*

---

## How to Run

### Option 1: Regenerate Charts from Included Outputs
All pipeline output CSVs are tracked in `outputs/`, so you can reproduce the charts immediately without downloading the raw Kaggle dataset:

```bash
pip install -r requirements.txt
python src/stress_test.py
python src/visualize.py
```

### Option 2: Run the Full Pipeline from Raw M5 Data
1. Download the [M5 Forecasting - Accuracy](https://www.kaggle.com/competitions/m5-forecasting-accuracy/data) files (`sales_train_validation.csv`, `calendar.csv`, `sell_prices.csv`) into `data/raw/` (e.g., via Kaggle CLI: `kaggle competitions download -c m5-forecasting-accuracy -p data/raw`).
2. Execute the end-to-end pipeline:

```bash
python src/pipeline.py all
python src/stress_test.py
python src/visualize.py
```

Individual stages can also be run separately: `prepare`, `baseline`, `model`, and `kpis`.
