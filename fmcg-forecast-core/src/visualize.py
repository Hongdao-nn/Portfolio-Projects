from __future__ import annotations

from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "outputs"
IMAGE_DIR = ROOT / "images"

NAVY = "#1B365D"
TEAL = "#0F766E"
SLATE = "#94A3B8"
DARK_SLATE = "#334155"
CORAL = "#C2410C"
RED = "#B91C1C"
AMBER = "#D97706"
BG_LIGHT = "#F8FAFC"
GRID_COLOR = "#E2E8F0"


def configure_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Segoe UI"],
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.8,
            "axes.facecolor": "white",
            "figure.facecolor": "white",
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.fontsize": 9,
        }
    )


def require_outputs() -> None:
    required = [
        "cv_metrics.csv",
        "model_metrics.csv",
        "holdout_predictions.csv",
        "business_kpis.csv",
        "stress_test_kpis.csv",
    ]
    missing = [name for name in required if not (OUTPUT_DIR / name).exists()]
    if missing:
        raise FileNotFoundError(
            f"Missing output files: {missing}. Run pipeline.py and stress_test.py first."
        )


def plot_model_benchmark(cv: pd.DataFrame, model_metrics: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.45, 1.0]}
    )

    labels = [f"CV Fold {int(f)}" for f in cv["fold"]] + ["Holdout\n(28d)"]
    base_mae = cv["baseline_mae"].tolist() + [
        float(model_metrics.loc[model_metrics["model"] == "lag_28_baseline", "mae"].iloc[0])
    ]
    xgb_mae = cv["model_mae"].tolist() + [
        float(model_metrics.loc[model_metrics["model"] == "xgboost", "mae"].iloc[0])
    ]

    x = np.arange(len(labels))
    width = 0.35

    bars1 = ax1.bar(
        x - width / 2, base_mae, width, label="Lag-28 Baseline", color=SLATE, edgecolor="none"
    )
    bars2 = ax1.bar(
        x + width / 2, xgb_mae, width, label="XGBoost", color=NAVY, edgecolor="none"
    )

    for bar in bars1:
        h = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.12,
            f"{h:.2f}",
            ha="center",
            va="bottom",
            fontsize=8.5,
            color=DARK_SLATE,
        )
    for idx, bar in enumerate(bars2):
        h = bar.get_height()
        pct = (xgb_mae[idx] - base_mae[idx]) / base_mae[idx] * 100
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.12,
            f"{h:.2f}\n({pct:+.1f}%)",
            ha="center",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
            color=NAVY,
        )

    ax1.set_title("Mean Absolute Error (MAE) Across CV Folds & Holdout", pad=12, color=NAVY)
    ax1.set_ylabel("MAE (Units / SKU / Day)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylim(0, max(base_mae) * 1.24)
    ax1.yaxis.grid(True, linestyle="--", alpha=0.7, color=GRID_COLOR)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper right")

    # Right panel: Holdout WAPE & Bias comparison
    base_row = model_metrics.loc[model_metrics["model"] == "lag_28_baseline"].iloc[0]
    xgb_row = model_metrics.loc[model_metrics["model"] == "xgboost"].iloc[0]

    metric_labels = ["Aggregate Abs.\nError Rate (WAPE)", "Forecast Bias Rate\n(Signed)"]
    base_vals = [
        float(base_row["aggregate_absolute_error_rate"]) * 100,
        float(base_row["bias_rate"]) * 100,
    ]
    xgb_vals = [
        float(xgb_row["aggregate_absolute_error_rate"]) * 100,
        float(xgb_row["bias_rate"]) * 100,
    ]

    x2 = np.arange(len(metric_labels))
    b1 = ax2.bar(x2 - width / 2, base_vals, width, label="Lag-28 Baseline", color=SLATE)
    b2 = ax2.bar(x2 + width / 2, xgb_vals, width, label="XGBoost", color=TEAL)

    for bar in b1:
        h = bar.get_height()
        offset = 1.4 if h >= 0 else -3.2
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            h + offset,
            f"{h:+.2f}%" if "Bias" in metric_labels[b1.index(bar)] else f"{h:.2f}%",
            ha="center",
            va="bottom",
            fontsize=8.5,
            color=DARK_SLATE,
        )
    for idx, bar in enumerate(b2):
        h = bar.get_height()
        offset = 1.4 if h >= 0 else -4.0
        txt = f"{h:+.2f}%" if idx == 1 else f"{h:.2f}%"
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            h + offset,
            txt,
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color=TEAL,
        )

    ax2.axhline(0, color="#64748B", linewidth=0.9)
    ax2.set_title("Holdout Error Rate & Bias (Days 1886-1913)", pad=12, color=NAVY)
    ax2.set_ylabel("Percentage (%)")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(metric_labels)
    ax2.set_ylim(-6, max(base_vals) * 1.22)
    ax2.yaxis.grid(True, linestyle="--", alpha=0.7, color=GRID_COLOR)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper right")

    fig.suptitle(
        "Model Benchmark: XGBoost Reduces Holdout MAE by 16.10% vs. Lag-28 Baseline",
        fontsize=13.5,
        fontweight="bold",
        color=NAVY,
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Scope: Top 100 high-volume Foods SKUs, CA_1 store (Walmart M5 public dataset) | Expanding-window 3-fold CV + 28-day holdout.",
        ha="center",
        fontsize=8.5,
        color="#64748B",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(IMAGE_DIR / "01_model_benchmark.png", dpi=180)
    plt.close(fig)


def plot_holdout_forecast_and_departments(preds: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.5, 5.2), gridspec_kw={"width_ratios": [1.55, 1.0]}
    )

    daily = (
        preds.groupby("date", as_index=False)[
            ["actual_sales", "baseline_forecast", "model_forecast"]
        ]
        .sum()
        .sort_values("date")
    )

    ax1.plot(
        daily["date"],
        daily["actual_sales"],
        label="Actual Sales",
        color=DARK_SLATE,
        linewidth=2.2,
        marker="o",
        markersize=4,
    )
    ax1.plot(
        daily["date"],
        daily["model_forecast"],
        label="XGBoost Forecast",
        color=TEAL,
        linewidth=2.2,
        linestyle="-",
    )
    ax1.plot(
        daily["date"],
        daily["baseline_forecast"],
        label="Lag-28 Baseline",
        color=SLATE,
        linewidth=1.7,
        linestyle="--",
    )

    ax1.set_title("Daily Aggregate Demand Across 100 SKUs (28-Day Holdout)", pad=12, color=NAVY)
    ax1.set_ylabel("Total Daily Units Sold / Forecast")
    ax1.xaxis.set_major_locator(mdates.DayLocator(interval=5))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax1.yaxis.grid(True, linestyle="--", alpha=0.7, color=GRID_COLOR)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper left")

    # Right panel: Department-level MAE improvement
    preds = preds.copy()
    preds["base_ae"] = (preds["actual_sales"] - preds["baseline_forecast"]).abs()
    preds["xgb_ae"] = (preds["actual_sales"] - preds["model_forecast"]).abs()
    dept = (
        preds.groupby("dept_id", as_index=False)
        .agg(
            sku_count=("item_id", "nunique"),
            base_mae=("base_ae", "mean"),
            xgb_mae=("xgb_ae", "mean"),
        )
        .sort_values("dept_id")
    )

    y = np.arange(len(dept))
    h = 0.34
    ax2.barh(y + h / 2, dept["base_mae"], h, label="Lag-28 Baseline", color=SLATE)
    ax2.barh(y - h / 2, dept["xgb_mae"], h, label="XGBoost", color=NAVY)

    for idx, row in dept.reset_index(drop=True).iterrows():
        pct = (row["xgb_mae"] - row["base_mae"]) / row["base_mae"] * 100
        ax2.text(
            row["base_mae"] + 0.1,
            idx + h / 2,
            f"{row['base_mae']:.2f}",
            va="center",
            fontsize=8.5,
            color=DARK_SLATE,
        )
        ax2.text(
            row["xgb_mae"] + 0.1,
            idx - h / 2,
            f"{row['xgb_mae']:.2f} ({pct:+.1f}%)",
            va="center",
            fontsize=8.5,
            fontweight="bold",
            color=NAVY,
        )

    dept_labels = [
        f"{row['dept_id']}\n({int(row['sku_count'])} SKUs)"
        for _, row in dept.iterrows()
    ]
    ax2.set_yticks(y)
    ax2.set_yticklabels(dept_labels)
    ax2.invert_yaxis()
    ax2.set_xlim(0, dept["base_mae"].max() * 1.42)
    ax2.set_xlabel("Holdout MAE (Units / SKU / Day)")
    ax2.set_title("Holdout MAE by Food Sub-Department", pad=22, color=NAVY)
    ax2.xaxis.grid(True, linestyle="--", alpha=0.7, color=GRID_COLOR)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(
        frameon=False,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.09),
        ncol=2,
    )

    fig.suptitle(
        "Holdout Tracking & Sub-Department Performance (2016-03-28 to 2016-04-24)",
        fontsize=13.5,
        fontweight="bold",
        color=NAVY,
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "XGBoost captures weekly seasonality and smooths lag-28 spikes across all three Foods sub-departments.",
        ha="center",
        fontsize=8.5,
        color="#64748B",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(IMAGE_DIR / "02_holdout_forecast_and_departments.png", dpi=180)
    plt.close(fig)


def plot_replenishment_prioritization(kpis: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.5, 5.6), gridspec_kw={"width_ratios": [1.0, 1.45]}
    )

    action_order = [
        "Replenish or expedite",
        "Reduce or redistribute",
        "Monitor",
    ]
    action_colors = {
        "Replenish or expedite": CORAL,
        "Reduce or redistribute": NAVY,
        "Monitor": TEAL,
    }
    action_notes = {
        "Replenish or expedite": "Forecast > Available\n(Hard stockout risk)",
        "Reduce or redistribute": "Available > Forecast + SS\n(Excess above safety stock)",
        "Monitor": "Covered but < Forecast + SS\n(Safety stock buffer erosion)",
    }
    counts = kpis["recommended_action"].value_counts().reindex(action_order, fill_value=0)

    bars = ax1.bar(
        range(len(counts)),
        counts.values,
        color=[action_colors[a] for a in counts.index],
        width=0.55,
    )
    for idx, (action, count) in enumerate(counts.items()):
        ax1.text(
            idx,
            count + 1.2,
            f"{int(count)} SKUs\n({count:.0f}%)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color=action_colors[action],
        )

    ax1.set_xticks(range(len(counts)))
    ax1.set_xticklabels(
        [
            "Replenish /\nExpedite\n(Forecast > Avail.)",
            "Reduce /\nRedistribute\n(Excess > Safety)",
            "Monitor\n(Low Safety\nBuffer)",
        ],
        fontsize=8.5,
    )
    ax1.set_ylim(0, counts.max() * 1.25)
    ax1.set_ylabel("Number of SKUs (Total = 100)")
    ax1.set_title("SKU Classification by Recommended Action", pad=12, color=NAVY)
    ax1.yaxis.grid(True, linestyle="--", alpha=0.7, color=GRID_COLOR)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right panel: Top 12 SKUs by simulated sales value at risk
    top12 = (
        kpis.sort_values("simulated_sales_value_at_risk", ascending=False)
        .head(12)
        .iloc[::-1]
    )
    bars2 = ax2.barh(
        top12["item_id"],
        top12["simulated_sales_value_at_risk"],
        color=CORAL,
        height=0.68,
    )
    for bar, (_, row) in zip(bars2, top12.iterrows()):
        val = row["simulated_sales_value_at_risk"]
        risk_pct = row["stockout_risk_ratio"] * 100
        ax2.text(
            val + 8,
            bar.get_y() + bar.get_height() / 2,
            f"${val:,.0f}  ({risk_pct:.0f}% short)",
            va="center",
            fontsize=8.5,
            color=DARK_SLATE,
            fontweight="bold",
        )

    ax2.set_xlim(0, top12["simulated_sales_value_at_risk"].max() * 1.30)
    ax2.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax2.set_xlabel("Simulated Sales Value at Risk (USD Retail Equivalent)")
    ax2.set_title("Top 12 Priority SKUs by Sales Value at Risk", pad=12, color=NAVY)
    ax2.xaxis.grid(True, linestyle="--", alpha=0.7, color=GRID_COLOR)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    total_var = kpis["simulated_sales_value_at_risk"].sum()
    fig.suptitle(
        f"Replenishment Decision Matrix: 45 SKUs Flagged for Stockout Risk (${total_var:,.2f} Total Value at Risk)",
        fontsize=13.2,
        fontweight="bold",
        color=NAVY,
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Disclosure: On-hand inventory, inbound supply (10% of recent 28d sales), and safety stock (25% of forecast) are simulated portfolio assumptions.",
        ha="center",
        fontsize=8.3,
        color="#64748B",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(IMAGE_DIR / "03_replenishment_risk_matrix.png", dpi=180)
    plt.close(fig)


def plot_stress_test(stress: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.5, 5.4), gridspec_kw={"width_ratios": [1.0, 1.45]}
    )

    base_total = float(stress["base_sales_value_at_risk"].sum())
    stress_total = float(stress["stress_sales_value_at_risk"].sum())
    delta = stress_total - base_total
    base_count = int(stress["base_stockout_risk_flag"].sum())
    stress_count = int(stress["stress_stockout_risk_flag"].sum())
    newly_exposed = int(stress["newly_exposed_item"].sum())

    scenarios = ["Base Scenario\n(100% Inbound)", "Stress Scenario\n(-20% Inbound)"]
    totals = [base_total, stress_total]
    bar_colors = [NAVY, RED]
    bars = ax1.bar(scenarios, totals, color=bar_colors, width=0.48)

    ax1.text(
        0,
        base_total + 90,
        f"${base_total:,.2f}\n({base_count} SKUs at risk)",
        ha="center",
        va="bottom",
        fontsize=9.5,
        fontweight="bold",
        color=NAVY,
    )
    ax1.text(
        1,
        stress_total + 90,
        f"${stress_total:,.2f}\n({stress_count} SKUs at risk | +{newly_exposed} new)",
        ha="center",
        va="bottom",
        fontsize=9.5,
        fontweight="bold",
        color=RED,
    )

    # Annotate delta badge cleanly between bars (well below bar top labels)
    ax1.annotate(
        f"+${delta:,.2f} (+{delta / base_total * 100:.1f}%)",
        xy=(0.76, stress_total * 0.60),
        xytext=(0.50, stress_total * 0.42),
        ha="center",
        fontsize=9.2,
        fontweight="bold",
        color=RED,
        arrowprops={"arrowstyle": "->", "color": RED, "lw": 1.4},
        bbox={"boxstyle": "round,pad=0.3", "fc": "#FEF2F2", "ec": RED, "lw": 0.9},
    )

    ax1.set_ylim(0, stress_total * 1.24)
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.set_ylabel("Total Simulated Sales Value at Risk (USD)")
    ax1.set_title("Portfolio Exposure Under -20% Inbound Shock", pad=12, color=NAVY)
    ax1.yaxis.grid(True, linestyle="--", alpha=0.7, color=GRID_COLOR)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right panel: Top 14 SKUs by incremental risk (includes top newly exposed SKU)
    top_n = (
        stress.sort_values(
            ["incremental_sales_value_at_risk", "stress_shortage_units"],
            ascending=False,
        )
        .head(14)
        .iloc[::-1]
    )
    colors2 = [
        AMBER if new_flag == 1 else CORAL
        for new_flag in top_n["newly_exposed_item"]
    ]
    bars2 = ax2.barh(
        top_n["item_id"], top_n["incremental_sales_value_at_risk"], color=colors2, height=0.68
    )

    for bar, (_, row) in zip(bars2, top_n.iterrows()):
        inc = row["incremental_sales_value_at_risk"]
        tag = "  [NEWLY EXPOSED]" if row["newly_exposed_item"] == 1 else ""
        ax2.text(
            inc + 1.0,
            bar.get_y() + bar.get_height() / 2,
            f"+${inc:.2f}{tag}",
            va="center",
            fontsize=8.3,
            fontweight="bold",
            color=AMBER if row["newly_exposed_item"] == 1 else DARK_SLATE,
        )

    ax2.set_xlim(0, top_n["incremental_sales_value_at_risk"].max() * 1.38)
    ax2.xaxis.set_major_formatter(mtick.StrMethodFormatter("+${x:,.0f}"))
    ax2.set_xlabel("Incremental Sales Value at Risk (USD)")
    ax2.set_title("Top 14 SKUs Hit Hardest by Inbound Disruption", pad=12, color=NAVY)
    ax2.xaxis.grid(True, linestyle="--", alpha=0.7, color=GRID_COLOR)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    # Custom legend for newly exposed vs existing risk
    from matplotlib.patches import Patch

    legend_handles = [
        Patch(facecolor=CORAL, label="Existing Risk Amplified"),
        Patch(facecolor=AMBER, label="Newly Exposed SKU (Monitor -> Risk)"),
    ]
    ax2.legend(handles=legend_handles, frameon=False, loc="lower right")

    fig.suptitle(
        "Supply Disruption Stress Test: 20% Inbound Cut Exposes 4 New SKUs & Adds $386.52 Risk",
        fontsize=13.2,
        fontweight="bold",
        color=NAVY,
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Simulated scenario testing resilience of replenishment plan when inbound supply drops by 20% across all 100 Foods SKUs.",
        ha="center",
        fontsize=8.3,
        color="#64748B",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(IMAGE_DIR / "04_supply_disruption_stress_test.png", dpi=180)
    plt.close(fig)


def main() -> None:
    configure_style()
    require_outputs()
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    cv = pd.read_csv(OUTPUT_DIR / "cv_metrics.csv")
    model_metrics = pd.read_csv(OUTPUT_DIR / "model_metrics.csv")
    preds = pd.read_csv(OUTPUT_DIR / "holdout_predictions.csv", parse_dates=["date"])
    kpis = pd.read_csv(OUTPUT_DIR / "business_kpis.csv")
    stress = pd.read_csv(OUTPUT_DIR / "stress_test_kpis.csv")

    plot_model_benchmark(cv, model_metrics)
    plot_holdout_forecast_and_departments(preds)
    plot_replenishment_prioritization(kpis)
    plot_stress_test(stress)

    print(f"Saved 4 charts to: {IMAGE_DIR}")


if __name__ == "__main__":
    main()
