from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = ROOT / "outputs" / "business_kpis.csv"
OUTPUT_FILE = ROOT / "outputs" / "stress_test_kpis.csv"


def run_stress_test(inbound_multiplier: float = 0.80) -> pd.DataFrame:
    """Simulate an inbound supply disruption and measure incremental stockout risk."""
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "Run `python src/pipeline.py kpis` before the stress test."
        )

    stress = pd.read_csv(INPUT_FILE)
    stress["base_stockout_risk_flag"] = stress["stockout_risk_flag"]
    stress["base_sales_value_at_risk"] = stress["simulated_sales_value_at_risk"]
    stress["stress_inbound_units"] = (
        stress["inbound_units"] * inbound_multiplier
    ).round()
    stress["stress_available_units"] = (
        stress["on_hand_units"] + stress["stress_inbound_units"]
    )
    stress["stress_shortage_units"] = (
        stress["forecast_units"] - stress["stress_available_units"]
    ).clip(lower=0.0)
    stress["stress_stockout_risk_flag"] = (
        stress["stress_shortage_units"] > 0
    ).astype("int8")
    stress["stress_sales_value_at_risk"] = (
        stress["stress_shortage_units"] * stress["avg_sell_price"]
    )

    stress["incremental_sales_value_at_risk"] = (
        stress["stress_sales_value_at_risk"] - stress["base_sales_value_at_risk"]
    )
    stress["newly_exposed_item"] = (
        (stress["base_stockout_risk_flag"] == 0)
        & (stress["stress_stockout_risk_flag"] == 1)
    ).astype("int8")
    stress = stress.sort_values(
        ["incremental_sales_value_at_risk", "stress_shortage_units"],
        ascending=False,
    )
    stress.to_csv(OUTPUT_FILE, index=False)

    base_value = float(stress["base_sales_value_at_risk"].sum())
    stress_value = float(stress["stress_sales_value_at_risk"].sum())
    newly_exposed = int(stress["newly_exposed_item"].sum())

    print(f"Base simulated sales value at risk: {base_value:.2f}")
    print(f"Stress simulated sales value at risk: {stress_value:.2f}")
    print(f"Newly exposed items: {newly_exposed}")
    print(f"Saved: {OUTPUT_FILE}")
    return stress


def main() -> None:
    run_stress_test()


if __name__ == "__main__":
    main()
