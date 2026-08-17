from __future__ import annotations

from pathlib import Path
from typing import Any

import math
import pandas as pd

from data_engine.ingestion.excel_reader import read_excel_file

from formula_engine.finance.financial_metrics import (
    calculate_financial_metrics,
)

from formula_engine.sales.sales_metrics import (
    calculate_sales_metrics,
)

from formula_engine.inventory.inventory_metrics import (
    calculate_inventory_metrics,
)

from analytics_engine.diagnostic.business_health import (
    calculate_business_health,
)

from analytics_engine.business_intelligence import (
    BusinessIntelligenceEngine,
)


# =========================================================
# SAFE VALUE HELPERS
# =========================================================

def _safe_float(value: Any, default: float = 0.0) -> float:
    """
    Convert a value to a finite float safely.
    """

    try:

        number = float(value)

        if math.isfinite(number):
            return number

    except (TypeError, ValueError):

        pass

    return default


def _clean_numbers(data: Any) -> Any:
    """
    Recursively replace NaN / infinity with safe numeric values.
    """

    if isinstance(data, dict):

        return {
            key: _clean_numbers(value)
            for key, value in data.items()
        }

    if isinstance(data, list):

        return [
            _clean_numbers(value)
            for value in data
        ]

    if isinstance(data, float):

        if not math.isfinite(data):
            return 0.0

    return data


# =========================================================
# RETURN RATE CORRECTION
# =========================================================

def _correct_return_rate(
    sales_metrics: dict[str, Any],
    transactions: pd.DataFrame,
) -> dict[str, Any]:
    """
    Correct return-rate calculation when Returns represents
    a monetary return amount instead of a return count.

    Preferred calculation:

        Return Rate =
        total returned value / total revenue * 100

    If a Return_Rate column exists, its mean is also considered.
    """

    result = dict(sales_metrics)

    if transactions is None or transactions.empty:
        return result

    columns = set(
        transactions.columns
    )

    # -----------------------------------------------------
    # CASE 1:
    # Workbook contains an explicit Return_Rate column.
    # -----------------------------------------------------

    if "Return_Rate" in columns:

        rates = pd.to_numeric(
            transactions["Return_Rate"],
            errors="coerce",
        ).dropna()

        if not rates.empty:

            average_rate = float(
                rates.mean()
            )

            # Some datasets store rate as 0.02,
            # others as 2.0.
            if average_rate <= 1:

                average_rate *= 100

            result[
                "return_rate_percent"
            ] = round(
                average_rate,
                2,
            )

            return result

    # -----------------------------------------------------
    # CASE 2:
    # Calculate from returned value / revenue.
    # -----------------------------------------------------

    if (
        "Returns" in columns
        and "Revenue" in columns
    ):

        returns = pd.to_numeric(
            transactions["Returns"],
            errors="coerce",
        ).fillna(0)

        revenue = pd.to_numeric(
            transactions["Revenue"],
            errors="coerce",
        ).fillna(0)

        total_returns = float(
            returns.sum()
        )

        total_revenue = float(
            revenue.sum()
        )

        if total_revenue > 0:

            rate = (
                total_returns
                / total_revenue
                * 100
            )

            # Protect dashboard from impossible values.
            rate = max(
                0.0,
                min(rate, 100.0),
            )

            result[
                "return_rate_percent"
            ] = round(
                rate,
                2,
            )

    return result


# =========================================================
# INVENTORY NORMALIZATION
# =========================================================

def _normalize_inventory(
    inventory_metrics: dict[str, Any],
) -> dict[str, Any]:

    result = dict(
        inventory_metrics
    )

    # Make sure dashboard always receives
    # expected numeric fields.

    numeric_fields = [
        "inventory_value",
        "inventory_units",
        "stockout_rate_percent",
    ]

    for field in numeric_fields:

        if field in result:

            result[field] = _safe_float(
                result[field]
            )

    # Stockout rate cannot logically exceed 100%.

    if "stockout_rate_percent" in result:

        result[
            "stockout_rate_percent"
        ] = round(
            max(
                0.0,
                min(
                    result[
                        "stockout_rate_percent"
                    ],
                    100.0,
                ),
            ),
            2,
        )

    return result


# =========================================================
# FINANCIAL NORMALIZATION
# =========================================================

def _normalize_financial(
    financial_metrics: dict[str, Any],
) -> dict[str, Any]:

    result = dict(
        financial_metrics
    )

    numeric_fields = [
        "revenue",
        "net_revenue",
        "gross_profit",
        "operating_profit",
        "gross_margin_percent",
        "operating_margin_percent",
        "total_operating_cost",
        "cogs",
    ]

    for field in numeric_fields:

        if field in result:

            result[field] = _safe_float(
                result[field]
            )

    # Margins are percentages.

    for field in [
        "gross_margin_percent",
        "operating_margin_percent",
    ]:

        if field in result:

            result[field] = round(
                max(
                    -100.0,
                    min(
                        result[field],
                        100.0,
                    ),
                ),
                2,
            )

    return result


# =========================================================
# SALES NORMALIZATION
# =========================================================

def _normalize_sales(
    sales_metrics: dict[str, Any],
) -> dict[str, Any]:

    result = dict(
        sales_metrics
    )

    numeric_fields = [
        "orders",
        "customers",
        "units_sold",
        "return_rate_percent",
        "average_order_value",
    ]

    for field in numeric_fields:

        if field in result:

            result[field] = _safe_float(
                result[field]
            )

    if "return_rate_percent" in result:

        result[
            "return_rate_percent"
        ] = round(
            max(
                0.0,
                min(
                    result[
                        "return_rate_percent"
                    ],
                    100.0,
                ),
            ),
            2,
        )

    return result


# =========================================================
# RISK SAFETY CORRECTION
# =========================================================

def _validate_risk(
    intelligence: dict[str, Any],
    financial: dict[str, Any],
) -> dict[str, Any]:
    """
    Validate risk output against obvious financial conditions.

    This does not replace the intelligence engine.

    It only prevents a clearly contradictory state such as:

        Operating Profit < 0
        Risk Score = 0
        Risk Level = Low
    """

    result = dict(
        intelligence
    )

    risk = result.get(
        "risk"
    )

    if not isinstance(
        risk,
        dict,
    ):

        return result

    risk = dict(risk)

    operating_profit = _safe_float(
        financial.get(
            "operating_profit",
            0,
        )
    )

    current_score = _safe_float(
        risk.get(
            "risk_score",
            0,
        )
    )

    current_level = str(
        risk.get(
            "risk_level",
            "",
        )
    )

    # -----------------------------------------------------
    # Negative operating profit is a genuine risk signal.
    # -----------------------------------------------------

    if operating_profit < 0:

        # If engine returned no meaningful risk score,
        # establish a conservative minimum score.

        if current_score < 60:

            current_score = 60

        if current_score >= 80:

            current_level = "Critical"

        elif current_score >= 60:

            current_level = "High"

        elif current_score >= 40:

            current_level = "Medium"

        else:

            current_level = "Low"

        existing_risks = risk.get(
            "risks",
            [],
        )

        if not isinstance(
            existing_risks,
            list,
        ):

            existing_risks = []

        # Avoid duplicate message.

        already_present = any(
            isinstance(item, dict)
            and "operating profit" in str(
                item.get(
                    "risk",
                    ""
                )
            ).lower()
            for item in existing_risks
        )

        if not already_present:

            existing_risks.append(
                {
                    "risk": "Negative operating profit",
                    "reason": (
                        "Operating profit is negative, "
                        "indicating that the current cost "
                        "structure is exceeding operating earnings."
                    ),
                }
            )

        risk["risks"] = existing_risks

    risk[
        "risk_score"
    ] = round(
        max(
            0,
            min(
                current_score,
                100,
            ),
        )
    )

    risk[
        "risk_level"
    ] = current_level or "Unknown"

    result[
        "risk"
    ] = risk

    return result


# =========================================================
# MAIN ANALYSIS PIPELINE
# =========================================================

def analyze_company(
    file_path: str | Path,
) -> dict[str, Any]:
    """
    Complete BizIntel AI analysis pipeline.

    Input:
        Excel or compatible workbook.

    Output:
        Financial metrics
        Sales metrics
        Inventory metrics
        Business health
        Trend analysis
        Anomaly detection
        Root-cause analysis
        Forecasting
        Risk analysis
        Business lifecycle
        AI-ready insights
    """

    # =====================================================
    # 1. FILE VALIDATION
    # =====================================================

    file_path = Path(
        file_path
    )

    if not file_path.exists():

        raise FileNotFoundError(
            f"Company data file not found: {file_path}"
        )

    # =====================================================
    # 2. LOAD WORKBOOK
    # =====================================================

    sheets = read_excel_file(
        str(file_path)
    )

    if not sheets:

        raise ValueError(
            "Excel workbook was loaded, "
            "but no sheets were found."
        )

    # =====================================================
    # 3. REQUIRED SHEETS
    # =====================================================

    required_sheets = {
        "Transactions",
        "Inventory",
        "Monthly_Summary",
    }

    available_sheets = set(
        sheets.keys()
    )

    missing_sheets = (
        required_sheets
        - available_sheets
    )

    if missing_sheets:

        raise ValueError(
            "Required sheets are missing: "
            + ", ".join(
                sorted(
                    missing_sheets
                )
            )
            + "\nAvailable sheets: "
            + ", ".join(
                sorted(
                    available_sheets
                )
            )
        )

    # =====================================================
    # 4. DATASETS
    # =====================================================

    transactions = sheets[
        "Transactions"
    ]

    inventory = sheets[
        "Inventory"
    ]

    monthly_summary = sheets[
        "Monthly_Summary"
    ]

    # =====================================================
    # 5. BASIC VALIDATION
    # =====================================================

    if (
        transactions is None
        or transactions.empty
    ):

        raise ValueError(
            "Transactions sheet is empty."
        )

    if (
        inventory is None
        or inventory.empty
    ):

        raise ValueError(
            "Inventory sheet is empty."
        )

    if (
        monthly_summary is None
        or monthly_summary.empty
    ):

        raise ValueError(
            "Monthly_Summary sheet is empty."
        )

    # =====================================================
    # 6. FINANCIAL INTELLIGENCE
    # =====================================================

    financial_metrics = (
        calculate_financial_metrics(
            transactions
        )
    )

    financial_metrics = (
        _normalize_financial(
            financial_metrics
        )
    )

    # =====================================================
    # 7. SALES INTELLIGENCE
    # =====================================================

    sales_metrics = (
        calculate_sales_metrics(
            transactions
        )
    )

    sales_metrics = (
        _normalize_sales(
            sales_metrics
        )
    )

    sales_metrics = (
        _correct_return_rate(
            sales_metrics,
            transactions,
        )
    )

    # =====================================================
    # 8. INVENTORY INTELLIGENCE
    # =====================================================

    inventory_metrics = (
        calculate_inventory_metrics(
            inventory
        )
    )

    inventory_metrics = (
        _normalize_inventory(
            inventory_metrics
        )
    )

    # =====================================================
    # 9. BUSINESS HEALTH
    # =====================================================

    business_health = (
        calculate_business_health(
            financial=financial_metrics,
            sales=sales_metrics,
            inventory=inventory_metrics,
        )
    )

    business_health = _clean_numbers(
        business_health
    )

    # =====================================================
    # 10. INTELLIGENCE ENGINE
    # =====================================================

    intelligence_engine = (
        BusinessIntelligenceEngine(
            monthly_summary
        )
    )

    intelligence = (
        intelligence_engine.analyze()
    )

    # =====================================================
    # 11. RISK VALIDATION
    # =====================================================

    intelligence = _validate_risk(
        intelligence,
        financial_metrics,
    )

    # =====================================================
    # 12. CLEAN FINAL RESULT
    # =====================================================

    analysis_result = {

        "file": str(
            file_path
        ),

        "sheets": list(
            sheets.keys()
        ),

        "financial": financial_metrics,

        "sales": sales_metrics,

        "inventory": inventory_metrics,

        "business_health": business_health,

        "intelligence": intelligence,
    }

    return _clean_numbers(
        analysis_result
    )