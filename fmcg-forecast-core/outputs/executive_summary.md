# Executive Summary

Scope: 100 high-volume Foods items from one California M5 store, forecast over 28 days.

Forecast evidence: XGBoost reduced holdout MAE by 16.10% versus the lag-28 baseline.

Decision scenario: 45 items are flagged for simulated stockout risk, 36 items are flagged for simulated excess, and total simulated sales value at risk is 4496.38 price-value units.

Disclosure: The source is public Walmart M5 competition data, not Nestle data. Inventory, inbound supply, safety stock, shortages, excess, and sales value at risk are simulated portfolio assumptions. They are not observed operational outcomes.

Portfolio bullet: Built a 28-day demand-forecasting pipeline for 100 high-volume FMCG items using expanding-window validation, benchmarked XGBoost against a lag-28 baseline, and translated forecasts into scenario-based replenishment priorities covering 45 stockout-risk items.
