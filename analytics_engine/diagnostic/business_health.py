from __future__ import annotations

from typing import Dict


def calculate_business_health(
    financial: Dict[str, float],
    sales: Dict[str, float],
    inventory: Dict[str, float],
) -> Dict[str, object]:
    """
    Evaluate the overall health of a business using
    financial, sales, and inventory indicators.
    """

    score = 100.0
    reasons = []
    warnings = []

    # ---------------------------------------------------------
    # 1. OPERATING MARGIN
    # ---------------------------------------------------------

    operating_margin = financial.get(
        "operating_margin_percent", 0.0
    )

    if operating_margin < 5:
        score -= 25
        warnings.append("Very low operating margin.")
    elif operating_margin < 10:
        score -= 12
        warnings.append("Operating margin is below a strong level.")

    # ---------------------------------------------------------
    # 2. GROSS MARGIN
    # ---------------------------------------------------------

    gross_margin = financial.get(
        "gross_margin_percent", 0.0
    )

    if gross_margin < 15:
        score -= 15
        warnings.append("Gross margin is low.")
    elif gross_margin < 25:
        score -= 7

    # ---------------------------------------------------------
    # 3. RETURN RATE
    # ---------------------------------------------------------

    return_rate = sales.get(
        "return_rate_percent", 0.0
    )

    if return_rate > 8:
        score -= 15
        warnings.append("High product return rate.")
    elif return_rate > 5:
        score -= 7

    # ---------------------------------------------------------
    # 4. STOCKOUT RATE
    # ---------------------------------------------------------

    stockout_rate = inventory.get(
        "stockout_rate_percent", 0.0
    )

    if stockout_rate > 15:
        score -= 15
        warnings.append("High stockout risk.")
    elif stockout_rate > 8:
        score -= 7

    # ---------------------------------------------------------
    # 5. INVENTORY COVERAGE
    # ---------------------------------------------------------

    coverage = inventory.get(
        "demand_coverage_percent", 0.0
    )

    if coverage < 70:
        score -= 15
        warnings.append("Inventory may be insufficient for demand.")
    elif coverage > 200:
        score -= 8
        warnings.append("Inventory may be excessive relative to demand.")

    # ---------------------------------------------------------
    # 6. SALES PERFORMANCE
    # ---------------------------------------------------------

    orders = sales.get("orders", 0)

    customers = sales.get("customers", 0)

    revenue_per_customer = sales.get(
        "revenue_per_customer", 0.0
    )

    if orders <= 0:
        score -= 20
        warnings.append("No sales activity detected.")

    if customers <= 0:
        score -= 15
        warnings.append("No active customers detected.")

    if revenue_per_customer > 0:
        reasons.append(
            "Customers are generating measurable revenue."
        )

    # ---------------------------------------------------------
    # 7. SCORE NORMALIZATION
    # ---------------------------------------------------------

    score = max(0.0, min(100.0, score))

    # ---------------------------------------------------------
    # 8. BUSINESS HEALTH CLASSIFICATION
    # ---------------------------------------------------------

    if score >= 80:
        status = "Healthy"
    elif score >= 65:
        status = "Stable"
    elif score >= 45:
        status = "At Risk"
    else:
        status = "Declining"

    # ---------------------------------------------------------
    # 9. POSITIVE SIGNALS
    # ---------------------------------------------------------

    if operating_margin >= 15:
        reasons.append(
            "Operating profitability is strong."
        )

    if gross_margin >= 30:
        reasons.append(
            "Gross margin indicates healthy product economics."
        )

    if return_rate < 3:
        reasons.append(
            "Product return rate is relatively low."
        )

    if stockout_rate < 5:
        reasons.append(
            "Inventory availability is relatively stable."
        )

    return {
        "health_score": round(score, 2),
        "status": status,
        "positive_signals": reasons,
        "warnings": warnings,
    }