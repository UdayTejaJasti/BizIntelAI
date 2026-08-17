from __future__ import annotations

from typing import Dict

import pandas as pd


def calculate_financial_metrics(df: pd.DataFrame) -> Dict[str, float]:
    """
    Calculate core financial/business metrics from transaction data.

    Required columns:
        Net_Revenue
        COGS
        Gross_Profit
        Operating_Profit
        Marketing_Cost
        Operating_Cost
        Logistics_Cost
    """

    required_columns = {
        "Net_Revenue",
        "COGS",
        "Gross_Profit",
        "Operating_Profit",
        "Marketing_Cost",
        "Operating_Cost",
        "Logistics_Cost",
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing required financial columns: {sorted(missing)}"
        )

    revenue = float(df["Net_Revenue"].sum())
    cogs = float(df["COGS"].sum())
    gross_profit = float(df["Gross_Profit"].sum())
    operating_profit = float(df["Operating_Profit"].sum())

    marketing_cost = float(df["Marketing_Cost"].sum())
    operating_cost = float(df["Operating_Cost"].sum())
    logistics_cost = float(df["Logistics_Cost"].sum())

    gross_margin = (
        (gross_profit / revenue) * 100
        if revenue != 0
        else 0.0
    )

    operating_margin = (
        (operating_profit / revenue) * 100
        if revenue != 0
        else 0.0
    )

    total_operating_cost = (
        marketing_cost
        + operating_cost
        + logistics_cost
    )

    cost_ratio = (
        (total_operating_cost / revenue) * 100
        if revenue != 0
        else 0.0
    )

    return {
        "revenue": revenue,
        "cogs": cogs,
        "gross_profit": gross_profit,
        "operating_profit": operating_profit,
        "gross_margin_percent": gross_margin,
        "operating_margin_percent": operating_margin,
        "marketing_cost": marketing_cost,
        "operating_cost": operating_cost,
        "logistics_cost": logistics_cost,
        "total_operating_cost": total_operating_cost,
        "operating_cost_ratio_percent": cost_ratio,
    }