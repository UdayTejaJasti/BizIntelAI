from __future__ import annotations

from typing import Dict

import pandas as pd


def calculate_inventory_metrics(df: pd.DataFrame) -> Dict[str, float]:
    """
    Calculate core inventory and stock-management metrics.

    Expected columns:
        Inventory_Units
        Demand_Units
        Inventory_Value
        Stockout
    """

    required_columns = {
        "Inventory_Units",
        "Demand_Units",
        "Inventory_Value",
        "Stockout",
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing required inventory columns: {sorted(missing)}"
        )

    inventory_units = float(df["Inventory_Units"].sum())
    demand_units = float(df["Demand_Units"].sum())
    inventory_value = float(df["Inventory_Value"].sum())
    stockouts = int(df["Stockout"].sum())

    inventory_turnover = (
        demand_units / inventory_units
        if inventory_units > 0
        else 0.0
    )

    stockout_rate = (
        stockouts / len(df) * 100
        if len(df) > 0
        else 0.0
    )

    average_inventory = (
        inventory_units / len(df)
        if len(df) > 0
        else 0.0
    )

    demand_coverage = (
        inventory_units / demand_units * 100
        if demand_units > 0
        else 0.0
    )

    return {
        "inventory_units": inventory_units,
        "demand_units": demand_units,
        "inventory_value": inventory_value,
        "stockouts": stockouts,
        "inventory_turnover": inventory_turnover,
        "stockout_rate_percent": stockout_rate,
        "average_inventory": average_inventory,
        "demand_coverage_percent": demand_coverage,
    }