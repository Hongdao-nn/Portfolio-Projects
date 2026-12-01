from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
import xgboost as xgb

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "outputs"
MODEL_DIR = ROOT / "models"

PROCESSED_FILE = PROCESSED_DIR / "m5_foods_store_subset.csv"
SCOPE_FILE = OUTPUT_DIR / "selected_scope.json"
BASELINE_PREDICTIONS_FILE = OUTPUT_DIR / "baseline_predictions.csv"
BASELINE_METRICS_FILE = OUTPUT_DIR / "baseline_metrics.csv"
CV_METRICS_FILE = OUTPUT_DIR / "cv_metrics.csv"
HOLDOUT_PREDICTIONS_FILE = OUTPUT_DIR / "holdout_predictions.csv"
MODEL_METRICS_FILE = OUTPUT_DIR / "model_metrics.csv"
BUSINESS_KPIS_FILE = OUTPUT_DIR / "business_kpis.csv"
EXECUTIVE_SUMMARY_FILE = OUTPUT_DIR / "executive_summary.md"
MODEL_FILE = MODEL_DIR / "xgboost_m5.json"

TOP_N_ITEMS = 100
HORIZON = 28
N_SPLITS = 3
RANDOM_STATE = 42

ID_COLUMNS = ["id", "item_id", "dept_id", "cat_id", "store_id", "state_id"]
CALENDAR_COLUMNS = [
    "date",
    "wm_yr_wk",
    "wday",
    "month",
    "year",
    "d",
    "event_name_1",
    "event_name_2",
    "snap_CA",
]
PRICE_COLUMNS = ["store_id", "item_id", "wm_yr_wk", "sell_price"]
MODEL_FEATURES = [
    "lag_28",
    "lag_35",
    "lag_42",
    "rolling_mean_28",
    "rolling_std_28",
    "sell_price",
    "price_change_28",
    "wday",
    "month",
    "year",
    "snap_CA",
    "is_event",
    "day_num",
    "item_id",
    "dept_id",
]


def ensure_directories() -> None:
    for directory in [RAW_DIR, PROCESSED_DIR, OUTPUT_DIR, MODEL_DIR, ROOT / "src"]:
        directory.mkdir(parents=True, exist_ok=True)


def locate_raw_file(file_name: str) -> Path:
    matches = list(RAW_DIR.rglob(file_name))
    if not matches:
        raise FileNotFoundError(
            f"Could not find {file_name} under {RAW_DIR}. Run the Kaggle download command first."
        )
    return matches[0]


def require_file(path: Path, producing_command: str) -> None:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run `python src/pipeline.py {producing_command}` first."
        )


def metric_values(actual: pd.Series, prediction: pd.Series) -> dict[str, float]:
    actual = actual.astype(float)
    prediction = prediction.astype(float)
    absolute_error = (actual - prediction).abs()
    total_demand = float(actual.sum())
    denominator = total_demand if total_demand != 0 else 1.0
    return {
        "mae": float(absolute_error.mean()),
        "aggregate_absolute_error_rate": float(absolute_error.sum() / denominator),
        "bias_rate": float((prediction - actual).sum() / denominator),
    }


def prepare_data() -> None:
    ensure_directories()
    sales_path = locate_raw_file("sales_train_validation.csv")
    calendar_path = locate_raw_file("calendar.csv")
    prices_path = locate_raw_file("sell_prices.csv")

    print("Loading the wide sales table...")
    sales = pd.read_csv(sales_path)

    category_lookup = {
        str(value).casefold(): value for value in sales["cat_id"].dropna().unique()
    }
    if "foods" not in category_lookup:
        raise ValueError(
            f"Could not match a Foods category. Available values: {sorted(category_lookup)}"
        )
    foods_value = category_lookup["foods"]

    california_rows = sales[
        sales["state_id"].astype(str).str.casefold().eq("ca")
    ].copy()
    available_stores = sorted(
        california_rows["store_id"].dropna().astype(str).unique().tolist()
    )
    if not available_stores:
        raise ValueError("No California stores were found in the sales table.")
    selected_store = available_stores[0]

    subset = california_rows[
        california_rows["store_id"].astype(str).eq(selected_store)
        & california_rows["cat_id"].eq(foods_value)
    ].copy()

    day_columns = sorted(
        [
            column
            for column in sales.columns
            if column.startswith("d_") and column[2:].isdigit()
        ],
        key=lambda column: int(column[2:]),
    )
    if len(day_columns) < HORIZON:
        raise ValueError("The sales table does not contain enough daily columns.")

    item_volume = (
        subset.set_index("item_id")[day_columns]
        .sum(axis=1)
        .sort_values(ascending=False)
    )
    selected_items = item_volume.head(min(TOP_N_ITEMS, len(item_volume))).index.tolist()
    subset = subset[subset["item_id"].isin(selected_items)].copy()

    calendar = pd.read_csv(
        calendar_path,
        usecols=CALENDAR_COLUMNS,
        parse_dates=["date"],
    )
    prices = pd.read_csv(prices_path, usecols=PRICE_COLUMNS)
    prices = prices[
        prices["store_id"].astype(str).eq(selected_store)
        & prices["item_id"].isin(selected_items)
    ].copy()

    long_data = subset.melt(
        id_vars=ID_COLUMNS,
        value_vars=day_columns,
        var_name="d",
        value_name="sales",
    )
    long_data = long_data.merge(
        calendar,
        how="left",
        on="d",
        validate="many_to_one",
    )
    long_data = long_data.merge(
        prices,
        how="left",
        on=["store_id", "item_id", "wm_yr_wk"],
        validate="many_to_one",
    )

    long_data["day_num"] = long_data["d"].str.replace("d_", "", regex=False).astype(int)
    long_data["is_event"] = (
        long_data["event_name_1"].notna() | long_data["event_name_2"].notna()
    ).astype("int8")
    long_data = long_data.sort_values(["item_id", "day_num"]).reset_index(drop=True)

    sales_groups = long_data.groupby("item_id", sort=False)["sales"]
    long_data["lag_28"] = sales_groups.shift(28)
    long_data["lag_35"] = sales_groups.shift(35)
    long_data["lag_42"] = sales_groups.shift(42)
    long_data["rolling_mean_28"] = sales_groups.transform(
        lambda values: values.shift(28).rolling(window=28, min_periods=7).mean()
    )
    long_data["rolling_std_28"] = sales_groups.transform(
        lambda values: values.shift(28).rolling(window=28, min_periods=7).std()
    )

    long_data["price_lag_28"] = long_data.groupby("item_id", sort=False)[
        "sell_price"
    ].shift(28)
    price_denominator = long_data["price_lag_28"].where(
        long_data["price_lag_28"] != 0
    )
    long_data["price_change_28"] = (
        (long_data["sell_price"] - long_data["price_lag_28"])
        / price_denominator
    ).fillna(0.0)

    long_data.to_csv(PROCESSED_FILE, index=False)
    scope = {
        "state": "CA",
        "selected_store": selected_store,
        "matched_category": str(foods_value),
        "item_count": int(long_data["item_id"].nunique()),
        "row_count": int(len(long_data)),
        "forecast_horizon_days": HORIZON,
        "source": "Public Walmart M5 competition data. Not Nestle data.",
    }
    SCOPE_FILE.write_text(json.dumps(scope, indent=2), encoding="utf-8")

    print(f"Selected store: {selected_store}")
    print(f"Matched category: {foods_value}")
    print(f"Selected items: {scope['item_count']}")
    print(f"Processed rows: {scope['row_count']:,}")
    print(f"Saved: {PROCESSED_FILE}")


def load_processed_data() -> pd.DataFrame:
    require_file(PROCESSED_FILE, "prepare")
    return pd.read_csv(PROCESSED_FILE, parse_dates=["date"])


def baseline() -> None:
    ensure_directories()
    data = load_processed_data().dropna(subset=["lag_28"]).copy()
    max_day = int(data["day_num"].max())
    holdout_start = max_day - HORIZON + 1
    holdout = data[data["day_num"] >= holdout_start].copy()
    holdout["baseline_forecast"] = holdout["lag_28"].clip(lower=0.0)

    metrics = metric_values(holdout["sales"], holdout["baseline_forecast"])
    metrics_row = {
        "model": "lag_28_baseline",
        "holdout_start_day": holdout_start,
        "holdout_end_day": max_day,
        **metrics,
    }
    pd.DataFrame([metrics_row]).to_csv(BASELINE_METRICS_FILE, index=False)
    holdout[
        [
            "date",
            "day_num",
            "item_id",
            "dept_id",
            "sales",
            "lag_28",
            "baseline_forecast",
            "sell_price",
            "is_event",
            "snap_CA",
        ]
    ].rename(columns={"sales": "actual_sales"}).to_csv(
        BASELINE_PREDICTIONS_FILE, index=False
    )

    print("Baseline feature count: 1 demand feature (lag_28)")
    print(f"Holdout MAE: {metrics['mae']:.4f}")
    print(
        "Aggregate absolute error rate: "
        f"{metrics['aggregate_absolute_error_rate']:.4f}"
    )
    print(f"Bias rate: {metrics['bias_rate']:.4f}")
    print(f"Saved: {BASELINE_PREDICTIONS_FILE}")


def make_model() -> xgb.XGBRegressor:
    return xgb.XGBRegressor(
        n_estimators=150,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="reg:squarederror",
        eval_metric="mae",
        tree_method="hist",
        device="cpu",
        n_jobs=4,
        random_state=RANDOM_STATE,
        verbosity=0,
    )


def build_model_data(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    model_data = data.dropna(subset=MODEL_FEATURES + ["sales"]).copy()
    model_data = model_data.reset_index(drop=True)
    model_matrix = pd.get_dummies(
        model_data[MODEL_FEATURES],
        columns=["item_id", "dept_id"],
        dtype="int8",
    ).astype("float32")
    return model_data, model_matrix


def train_model() -> None:
    ensure_directories()
    prepared = load_processed_data()
    data, matrix = build_model_data(prepared)

    max_day = int(data["day_num"].max())
    holdout_start = max_day - HORIZON + 1
    cv_end = holdout_start - 1
    fold_rows: list[dict[str, float | int]] = []

    for fold_index in range(N_SPLITS):
        validation_end = cv_end - HORIZON * (N_SPLITS - 1 - fold_index)
        validation_start = validation_end - HORIZON + 1
        train_mask = data["day_num"] < validation_start
        validation_mask = data["day_num"].between(validation_start, validation_end)

        model = make_model()
        model.fit(
            matrix.loc[train_mask],
            data.loc[train_mask, "sales"],
        )
        model_prediction = pd.Series(
            model.predict(matrix.loc[validation_mask]),
            index=data.index[validation_mask],
        ).clip(lower=0.0)
        baseline_prediction = data.loc[validation_mask, "lag_28"].clip(lower=0.0)
        actual = data.loc[validation_mask, "sales"]

        model_metrics = metric_values(actual, model_prediction)
        baseline_metrics = metric_values(actual, baseline_prediction)
        row: dict[str, float | int] = {
            "fold": fold_index + 1,
            "validation_start_day": validation_start,
            "validation_end_day": validation_end,
            "train_rows": int(train_mask.sum()),
            "validation_rows": int(validation_mask.sum()),
        }
        for name, value in baseline_metrics.items():
            row[f"baseline_{name}"] = value
        for name, value in model_metrics.items():
            row[f"model_{name}"] = value
        fold_rows.append(row)
        print(
            f"Fold {fold_index + 1}: days {validation_start}-{validation_end}, "
            f"baseline MAE {baseline_metrics['mae']:.4f}, "
            f"model MAE {model_metrics['mae']:.4f}"
        )

    pd.DataFrame(fold_rows).to_csv(CV_METRICS_FILE, index=False)

    train_mask = data["day_num"] < holdout_start
    holdout_mask = data["day_num"] >= holdout_start
    final_model = make_model()
    final_model.fit(matrix.loc[train_mask], data.loc[train_mask, "sales"])
    final_prediction = pd.Series(
        final_model.predict(matrix.loc[holdout_mask]),
        index=data.index[holdout_mask],
    ).clip(lower=0.0)
    baseline_prediction = data.loc[holdout_mask, "lag_28"].clip(lower=0.0)
    actual = data.loc[holdout_mask, "sales"]

    baseline_metrics = metric_values(actual, baseline_prediction)
    model_metrics = metric_values(actual, final_prediction)
    improvement_pct = (
        (baseline_metrics["mae"] - model_metrics["mae"])
        / baseline_metrics["mae"]
        * 100.0
        if baseline_metrics["mae"] != 0
        else 0.0
    )

    comparison = [
        {
            "model": "lag_28_baseline",
            **baseline_metrics,
            "mae_improvement_pct_vs_baseline": 0.0,
        },
        {
            "model": "xgboost",
            **model_metrics,
            "mae_improvement_pct_vs_baseline": improvement_pct,
        },
    ]
    pd.DataFrame(comparison).to_csv(MODEL_METRICS_FILE, index=False)

    predictions = data.loc[
        holdout_mask,
        [
            "date",
            "day_num",
            "item_id",
            "dept_id",
            "store_id",
            "sales",
            "lag_28",
            "sell_price",
            "price_change_28",
            "is_event",
            "snap_CA",
        ],
    ].copy()
    predictions = predictions.rename(columns={"sales": "actual_sales"})
    predictions["baseline_forecast"] = baseline_prediction.to_numpy()
    predictions["model_forecast"] = final_prediction.to_numpy()
    predictions.to_csv(HOLDOUT_PREDICTIONS_FILE, index=False)

    final_model.save_model(MODEL_FILE)
    print(
        f"Holdout: baseline MAE {baseline_metrics['mae']:.4f}, "
        f"model MAE {model_metrics['mae']:.4f}, "
        f"change {improvement_pct:.2f}%"
    )
    print(f"Saved: {MODEL_FILE}")


def scenario_factor(item_id: str) -> float:
    factors = [0.65, 0.85, 1.00, 1.25, 1.50]
    stable_index = sum(ord(character) for character in str(item_id)) % len(factors)
    return factors[stable_index]


def build_business_kpis() -> None:
    ensure_directories()
    require_file(HOLDOUT_PREDICTIONS_FILE, "model")
    require_file(MODEL_METRICS_FILE, "model")
    predictions = pd.read_csv(HOLDOUT_PREDICTIONS_FILE, parse_dates=["date"])
    prepared = load_processed_data()

    summary = predictions.groupby(["item_id", "dept_id"], as_index=False).agg(
        forecast_units=("model_forecast", "sum"),
        baseline_units=("baseline_forecast", "sum"),
        actual_units=("actual_sales", "sum"),
        avg_sell_price=("sell_price", "mean"),
    )

    holdout_start = int(predictions["day_num"].min())
    recent_history = prepared[
        prepared["day_num"].between(holdout_start - HORIZON, holdout_start - 1)
    ]
    recent_summary = recent_history.groupby("item_id", as_index=False).agg(
        recent_28_units=("sales", "sum")
    )
    summary = summary.merge(
        recent_summary,
        how="left",
        on="item_id",
        validate="one_to_one",
    )
    summary["recent_28_units"] = summary["recent_28_units"].fillna(0.0)
    summary["avg_sell_price"] = summary["avg_sell_price"].fillna(0.0)

    summary["scenario_coverage_factor"] = summary["item_id"].map(scenario_factor)
    summary["on_hand_units"] = (
        summary["recent_28_units"] * summary["scenario_coverage_factor"]
    ).round()
    summary["inbound_units"] = (summary["recent_28_units"] * 0.10).round()
    summary["available_units"] = summary["on_hand_units"] + summary["inbound_units"]
    summary["safety_stock_units"] = (summary["forecast_units"] * 0.25).round()

    summary["projected_shortage_units"] = (
        summary["forecast_units"] - summary["available_units"]
    ).clip(lower=0.0)
    summary["projected_excess_units"] = (
        summary["available_units"]
        - summary["forecast_units"]
        - summary["safety_stock_units"]
    ).clip(lower=0.0)
    forecast_denominator = summary["forecast_units"].where(
        summary["forecast_units"] > 0,
        1.0,
    )
    summary["stockout_risk_ratio"] = (
        summary["projected_shortage_units"] / forecast_denominator
    )
    summary["stockout_risk_flag"] = (
        summary["projected_shortage_units"] > 0
    ).astype("int8")
    summary["excess_inventory_flag"] = (
        summary["projected_excess_units"] > 0
    ).astype("int8")
    summary["simulated_sales_value_at_risk"] = (
        summary["projected_shortage_units"] * summary["avg_sell_price"]
    )

    summary["recommended_action"] = "Monitor"
    summary.loc[
        summary["projected_excess_units"] > 0,
        "recommended_action",
    ] = "Reduce or redistribute"
    summary.loc[
        summary["projected_shortage_units"] > 0,
        "recommended_action",
    ] = "Replenish or expedite"
    summary["priority_rank"] = summary[
        "simulated_sales_value_at_risk"
    ].rank(method="dense", ascending=False).astype(int)
    summary["scenario_disclosure"] = (
        "Inventory, inbound, and safety stock are simulated portfolio assumptions."
    )
    summary = summary.sort_values(
        ["simulated_sales_value_at_risk", "projected_shortage_units"],
        ascending=False,
    )
    summary.to_csv(BUSINESS_KPIS_FILE, index=False)

    model_metrics = pd.read_csv(MODEL_METRICS_FILE)
    baseline_mae = float(
        model_metrics.loc[model_metrics["model"] == "lag_28_baseline", "mae"].iloc[0]
    )
    model_mae = float(
        model_metrics.loc[model_metrics["model"] == "xgboost", "mae"].iloc[0]
    )
    mae_change_pct = (
        (baseline_mae - model_mae) / baseline_mae * 100.0
        if baseline_mae != 0
        else 0.0
    )
    risk_items = int(summary["stockout_risk_flag"].sum())
    excess_items = int(summary["excess_inventory_flag"].sum())
    value_at_risk = float(summary["simulated_sales_value_at_risk"].sum())

    if mae_change_pct >= 0:
        performance_sentence = (
            f"XGBoost reduced holdout MAE by {mae_change_pct:.2f}% versus the lag-28 baseline."
        )
    else:
        performance_sentence = (
            f"XGBoost holdout MAE was {abs(mae_change_pct):.2f}% higher than the lag-28 baseline; "
            "the baseline remains the stronger holdout model."
        )

    executive_summary = f"""# Executive Summary

Scope: {len(summary)} high-volume Foods items from one California M5 store, forecast over 28 days.

Forecast evidence: {performance_sentence}

Decision scenario: {risk_items} items are flagged for simulated stockout risk, {excess_items} items are flagged for simulated excess, and total simulated sales value at risk is {value_at_risk:.2f} price-value units.

Disclosure: The source is public Walmart M5 competition data, not Nestle data. Inventory, inbound supply, safety stock, shortages, excess, and sales value at risk are simulated portfolio assumptions. They are not observed operational outcomes.

Portfolio bullet: Built a 28-day demand-forecasting pipeline for {len(summary)} high-volume FMCG items using expanding-window validation, benchmarked XGBoost against a lag-28 baseline, and translated forecasts into scenario-based replenishment priorities covering {risk_items} stockout-risk items.
"""
    EXECUTIVE_SUMMARY_FILE.write_text(executive_summary, encoding="utf-8")

    print(f"Stockout-risk items: {risk_items}")
    print(f"Excess-inventory items: {excess_items}")
    print(f"Simulated sales value at risk: {value_at_risk:.2f}")
    print(f"Saved: {BUSINESS_KPIS_FILE}")
    print(f"Saved: {EXECUTIVE_SUMMARY_FILE}")


def run_all() -> None:
    prepare_data()
    baseline()
    train_model()
    build_business_kpis()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="M5 forecasting and business-impact pipeline."
    )
    parser.add_argument(
        "command",
        choices=["prepare", "baseline", "model", "kpis", "all"],
    )
    args = parser.parse_args()

    if args.command == "prepare":
        prepare_data()
    elif args.command == "baseline":
        baseline()
    elif args.command == "model":
        train_model()
    elif args.command == "kpis":
        build_business_kpis()
    else:
        run_all()


if __name__ == "__main__":
    main()