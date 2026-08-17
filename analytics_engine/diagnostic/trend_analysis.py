from __future__ import annotations

from typing import Dict, List, Any


def calculate_growth(previous: float, current: float) -> float:
    """
    Calculate percentage growth between two values.
    """

    if previous == 0:
        return 0.0

    return ((current - previous) / abs(previous)) * 100


def classify_trend(growth: float) -> str:
    """
    Classify a percentage change into a business trend.
    """

    if growth >= 10:
        return "Strong Growth"

    if growth >= 3:
        return "Growth"

    if growth > -3:
        return "Stable"

    if growth > -10:
        return "Decline"

    return "Strong Decline"


def analyze_monthly_trends(monthly_summary) -> Dict[str, Any]:
    """
    Analyze business trends using the Monthly_Summary dataset.

    The dataset is expected to contain monthly business metrics
    such as Revenue, Gross_Profit, Operating_Profit, Orders,
    Customers, Units_Sold and Inventory_Value.
    """

    if monthly_summary is None or monthly_summary.empty:
        return {
            "status": "No Data",
            "message": "Monthly summary contains no data.",
            "metrics": {},
            "warnings": [],
            "positive_signals": [],
        }

    df = monthly_summary.copy()

    # ---------------------------------------------------------
    # Sort by Month if possible
    # ---------------------------------------------------------

    if "Month" in df.columns:

        try:
            converted_month = __import__("pandas").to_datetime(
                df["Month"],
                errors="coerce"
            )

            if converted_month.notna().sum() >= 2:
                df["_sort_month"] = converted_month
                df = df.sort_values("_sort_month")
                df = df.drop(columns=["_sort_month"])

        except Exception:
            pass

    # ---------------------------------------------------------
    # Need at least two periods
    # ---------------------------------------------------------

    if len(df) < 2:
        return {
            "status": "Insufficient Data",
            "message": "At least two monthly periods are required.",
            "metrics": {},
            "warnings": [],
            "positive_signals": [],
        }

    previous = df.iloc[-2]
    current = df.iloc[-1]

    metrics_to_analyze = {
        "revenue": "Revenue",
        "net_revenue": "Net_Revenue",
        "gross_profit": "Gross_Profit",
        "operating_profit": "Operating_Profit",
        "units_sold": "Units_Sold",
        "orders": "Orders",
        "customers": "Customers",
        "inventory_value": "Inventory_Value",
        "inventory_units": "Inventory_Units",
        "demand_units": "Demand_Units",
        "stockouts": "Stockouts",
    }

    results: Dict[str, Dict[str, Any]] = {}

    warnings: List[str] = []
    positive_signals: List[str] = []

    # ---------------------------------------------------------
    # Compare previous month vs current month
    # ---------------------------------------------------------

    for metric_name, column_name in metrics_to_analyze.items():

        if column_name not in df.columns:
            continue

        try:
            previous_value = float(previous[column_name])
            current_value = float(current[column_name])
        except (TypeError, ValueError):
            continue

        growth = calculate_growth(
            previous_value,
            current_value
        )

        trend = classify_trend(growth)

        results[metric_name] = {
            "previous": previous_value,
            "current": current_value,
            "growth_percent": round(growth, 2),
            "trend": trend,
        }

        display_name = metric_name.replace("_", " ").title()

        if growth <= -10:
            warnings.append(
                f"{display_name} declined strongly "
                f"by {abs(growth):.2f}%."
            )

        elif growth < -3:
            warnings.append(
                f"{display_name} declined "
                f"by {abs(growth):.2f}%."
            )

        elif growth >= 10:
            positive_signals.append(
                f"{display_name} grew strongly "
                f"by {growth:.2f}%."
            )

        elif growth >= 3:
            positive_signals.append(
                f"{display_name} grew "
                f"by {growth:.2f}%."
            )

    # ---------------------------------------------------------
    # Margin analysis
    # ---------------------------------------------------------

    margin_changes = {}

    for column_name in [
        "Gross_Margin",
        "Operating_Margin",
    ]:

        if column_name not in df.columns:
            continue

        try:
            previous_margin = float(previous[column_name])
            current_margin = float(current[column_name])
        except (TypeError, ValueError):
            continue

        change = current_margin - previous_margin

        margin_changes[column_name] = {
            "previous": round(previous_margin, 2),
            "current": round(current_margin, 2),
            "change_percentage_points": round(change, 2),
        }

        if change <= -3:
            warnings.append(
                f"{column_name.replace('_', ' ')} "
                f"fell by {abs(change):.2f} percentage points."
            )

        elif change >= 3:
            positive_signals.append(
                f"{column_name.replace('_', ' ')} "
                f"improved by {change:.2f} percentage points."
            )

    # ---------------------------------------------------------
    # Overall business trend
    # ---------------------------------------------------------

    growth_values = [
        item["growth_percent"]
        for item in results.values()
    ]

    average_growth = (
        sum(growth_values) / len(growth_values)
        if growth_values
        else 0.0
    )

    overall_trend = classify_trend(
        average_growth
    )

    # ---------------------------------------------------------
    # Detect revenue + profit divergence
    # ---------------------------------------------------------

    revenue_growth = results.get(
        "revenue",
        {}
    ).get("growth_percent", 0)

    profit_growth = results.get(
        "operating_profit",
        {}
    ).get("growth_percent", 0)

    if revenue_growth > 0 and profit_growth < 0:

        warnings.append(
            "Revenue is growing while operating profit "
            "is declining. Possible margin pressure detected."
        )

    if revenue_growth < 0 and profit_growth < 0:

        warnings.append(
            "Both revenue and operating profit are declining."
        )

    # ---------------------------------------------------------
    # Final result
    # ---------------------------------------------------------

    previous_period = (
        str(previous["Month"])
        if "Month" in df.columns
        else "Previous Period"
    )

    current_period = (
        str(current["Month"])
        if "Month" in df.columns
        else "Current Period"
    )

    return {
        "status": "Success",
        "previous_period": previous_period,
        "current_period": current_period,
        "metrics": results,
        "margin_changes": margin_changes,
        "average_growth_percent": round(
            average_growth,
            2
        ),
        "overall_trend": overall_trend,
        "warnings": warnings,
        "positive_signals": positive_signals,
    }