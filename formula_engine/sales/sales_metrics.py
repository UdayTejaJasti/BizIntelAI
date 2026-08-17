from __future__ import annotations

from typing import Dict

import pandas as pd


def calculate_sales_metrics(df: pd.DataFrame) -> Dict[str, float]:
    """
    Calculate core sales and customer metrics.

    Expected columns:
        Transaction_ID
        Customer_ID
        Quantity
        Net_Revenue
        Returns
    """

    required_columns = {
        "Transaction_ID",
        "Customer_ID",
        "Quantity",
        "Net_Revenue",
        "Returns",
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing required sales columns: {sorted(missing)}"
        )

    orders = int(df["Transaction_ID"].nunique())
    customers = int(df["Customer_ID"].nunique())

    units_sold = float(df["Quantity"].sum())
    revenue = float(df["Net_Revenue"].sum())
    returns = float(df["Returns"].sum())

    average_order_value = (
        revenue / orders
        if orders > 0
        else 0.0
    )

    revenue_per_customer = (
        revenue / customers
        if customers > 0
        else 0.0
    )

    units_per_order = (
        units_sold / orders
        if orders > 0
        else 0.0
    )

    return_rate = (
        returns / units_sold * 100
        if units_sold > 0
        else 0.0
    )

    return {
        "orders": orders,
        "customers": customers,
        "units_sold": units_sold,
        "revenue": revenue,
        "returns": returns,
        "average_order_value": average_order_value,
        "revenue_per_customer": revenue_per_customer,
        "units_per_order": units_per_order,
        "return_rate_percent": return_rate,
    }