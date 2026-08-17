from __future__ import annotations

from typing import Any, Dict, List
import math

import numpy as np
import pandas as pd


class BusinessIntelligenceEngine:
    """
    Complete BizIntel AI intelligence engine.

    Modules:
        1. Trend Analysis
        2. Anomaly Detection
        3. Root-Cause Analysis
        4. Forecasting
        5. Risk Analysis
        6. Business Lifecycle
        7. What-If Analysis
        8. AI Insights
        9. Recommendations

    The public entry point is:
        engine.analyze()
    """

    # =========================================================
    # INITIALIZATION
    # =========================================================

    def __init__(self, monthly_data: pd.DataFrame):

        if monthly_data is None:
            raise ValueError(
                "Monthly business data is empty."
            )

        if not isinstance(
            monthly_data,
            pd.DataFrame
        ):
            monthly_data = pd.DataFrame(
                monthly_data
            )

        if monthly_data.empty:
            raise ValueError(
                "Monthly business data is empty."
            )

        self.df = monthly_data.copy()

        self._prepare_data()

    # =========================================================
    # DATA PREPARATION
    # =========================================================

    def _prepare_data(self) -> None:

        self.df.columns = [
            str(column).strip()
            for column in self.df.columns
        ]

        numeric_columns = [
            "Revenue",
            "Net_Revenue",
            "Gross_Profit",
            "Operating_Profit",
            "Units_Sold",
            "Orders",
            "Customers",
            "Inventory_Value",
            "Inventory_Units",
            "Demand_Units",
            "Stockouts",
        ]

        for column in numeric_columns:

            if column in self.df.columns:

                self.df[column] = pd.to_numeric(
                    self.df[column],
                    errors="coerce",
                ).fillna(0.0)

        if "Month" in self.df.columns:

            self.df["_period"] = (
                self.df["Month"].astype(str)
            )

            month_values = self.df["Month"]

            numeric_months = pd.to_numeric(
                month_values,
                errors="coerce",
            )

            if numeric_months.notna().all():

                self.df["_sort_order"] = (
                    numeric_months
                )

                self.df = self.df.sort_values(
                    "_sort_order"
                )

            else:

                month_map = {
                    "jan": 1,
                    "january": 1,
                    "feb": 2,
                    "february": 2,
                    "mar": 3,
                    "march": 3,
                    "apr": 4,
                    "april": 4,
                    "may": 5,
                    "jun": 6,
                    "june": 6,
                    "jul": 7,
                    "july": 7,
                    "aug": 8,
                    "august": 8,
                    "sep": 9,
                    "sept": 9,
                    "september": 9,
                    "oct": 10,
                    "october": 10,
                    "nov": 11,
                    "november": 11,
                    "dec": 12,
                    "december": 12,
                }

                normalized_months = (
                    self.df["Month"]
                    .astype(str)
                    .str.strip()
                    .str.lower()
                )

                month_order = normalized_months.map(
                    month_map
                )

                if month_order.notna().all():

                    self.df["_sort_order"] = (
                        month_order
                    )

                    self.df = self.df.sort_values(
                        "_sort_order"
                    )

                else:

                    parsed = pd.to_datetime(
                        self.df["Month"],
                        errors="coerce",
                    )

                    if parsed.notna().all():

                        self.df["_date"] = parsed

                        self.df = self.df.sort_values(
                            "_date"
                        )

        self.df = self.df.reset_index(
            drop=True
        )

    # =========================================================
    # SAFE NUMBER
    # =========================================================

    @staticmethod
    def _number(
        value: Any,
        default: float = 0.0,
    ) -> float:

        try:

            number = float(value)

            if math.isfinite(number):
                return number

        except (
            TypeError,
            ValueError,
        ):

            pass

        return default

    # =========================================================
    # GROWTH
    # =========================================================

    @staticmethod
    def _growth(
        previous: float,
        current: float,
    ) -> float:

        previous = float(previous)
        current = float(current)

        if previous == 0:

            if current > 0:
                return 100.0

            if current < 0:
                return -100.0

            return 0.0

        return (
            (current - previous)
            / abs(previous)
        ) * 100.0

    # =========================================================
    # TREND LABEL
    # =========================================================

    @staticmethod
    def _trend_label(
        growth: float,
    ) -> str:

        if growth >= 10:
            return "Strong Growth"

        if growth >= 3:
            return "Growth"

        if growth > -3:
            return "Stable"

        if growth > -10:
            return "Decline"

        return "Strong Decline"

    # =========================================================
    # PERIOD LABEL
    # =========================================================

    def _period_label(
        self,
        row: pd.Series,
        default: str,
    ) -> str:

        value = row.get(
            "_period",
            row.get(
                "Month",
                default,
            ),
        )

        return str(value)

    # =========================================================
    # TREND ANALYSIS
    # =========================================================

    def analyze_trends(
        self,
    ) -> Dict[str, Any]:

        if len(self.df) < 2:

            return {
                "status": "Insufficient Data",
                "previous_period": "N/A",
                "current_period": "N/A",
                "overall_trend": "Insufficient Data",
                "average_growth_percent": 0.0,
                "metrics": {},
            }

        previous = self.df.iloc[-2]
        current = self.df.iloc[-1]

        metric_columns = {

            "revenue":
                "Revenue",

            "net_revenue":
                "Net_Revenue",

            "gross_profit":
                "Gross_Profit",

            "operating_profit":
                "Operating_Profit",

            "units_sold":
                "Units_Sold",

            "orders":
                "Orders",

            "customers":
                "Customers",

            "inventory_value":
                "Inventory_Value",

            "inventory_units":
                "Inventory_Units",

            "demand_units":
                "Demand_Units",
        }

        results: Dict[str, Any] = {}

        for name, column in (
            metric_columns.items()
        ):

            if column not in self.df.columns:
                continue

            old = self._number(
                previous[column]
            )

            new = self._number(
                current[column]
            )

            growth = self._growth(
                old,
                new,
            )

            results[name] = {

                "previous":
                    round(old, 2),

                "current":
                    round(new, 2),

                "growth_percent":
                    round(
                        growth,
                        2,
                    ),

                "trend":
                    self._trend_label(
                        growth
                    ),
            }

        growth_values = [

            item["growth_percent"]

            for item in results.values()
        ]

        average_growth = (

            sum(growth_values)
            / len(growth_values)

            if growth_values

            else 0.0
        )

        if average_growth >= 5:

            overall = "Growing"

        elif average_growth <= -5:

            overall = "Declining"

        else:

            overall = "Stable"

        return {

            "status":
                "Success",

            "previous_period":
                self._period_label(
                    previous,
                    "Previous",
                ),

            "current_period":
                self._period_label(
                    current,
                    "Current",
                ),

            "overall_trend":
                overall,

            "average_growth_percent":
                round(
                    average_growth,
                    2,
                ),

            "metrics":
                results,
        }
    # =========================================================
    # ANOMALY DETECTION
    # =========================================================

    def detect_anomalies(
        self,
    ) -> Dict[str, Any]:

        anomalies: List[
            Dict[str, Any]
        ] = []

        metrics = (
            self.analyze_trends()
            .get(
                "metrics",
                {},
            )
        )

        revenue_growth = self._number(
            metrics.get(
                "revenue",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        profit_growth = self._number(
            metrics.get(
                "operating_profit",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        gross_growth = self._number(
            metrics.get(
                "gross_profit",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        inventory_growth = self._number(
            metrics.get(
                "inventory_value",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        if (
            revenue_growth > 10
            and profit_growth < -10
        ):

            anomalies.append({

                "type":
                    "Revenue-Profit Divergence",

                "severity":
                    "Critical",

                "evidence": {

                    "revenue_growth":
                        round(
                            revenue_growth,
                            2,
                        ),

                    "operating_profit_growth":
                        round(
                            profit_growth,
                            2,
                        ),
                },

                "message":
                    (
                        "Revenue is growing strongly "
                        "while operating profit is "
                        "declining strongly."
                    ),
            })

        if (
            revenue_growth > 10
            and gross_growth
            < revenue_growth / 2
        ):

            anomalies.append({

                "type":
                    "Gross Profit Pressure",

                "severity":
                    "High",

                "evidence": {

                    "revenue_growth":
                        round(
                            revenue_growth,
                            2,
                        ),

                    "gross_profit_growth":
                        round(
                            gross_growth,
                            2,
                        ),
                },

                "message":
                    (
                        "Revenue is growing much faster "
                        "than gross profit, indicating "
                        "possible margin pressure."
                    ),
            })

        if inventory_growth < -20:

            anomalies.append({

                "type":
                    "Inventory Value Drop",

                "severity":
                    "High",

                "evidence": {

                    "inventory_change":
                        round(
                            inventory_growth,
                            2,
                        ),
                },

                "message":
                    (
                        "Inventory value has fallen "
                        "sharply compared with "
                        "the previous period."
                    ),
            })

        if "Stockouts" in self.df.columns:

            latest_stockouts = self._number(
                self.df.iloc[-1][
                    "Stockouts"
                ]
            )

            if latest_stockouts > 0:

                anomalies.append({

                    "type":
                        "Stockout Risk",

                    "severity":
                        "Medium",

                    "evidence": {

                        "stockouts":
                            round(
                                latest_stockouts,
                                2,
                            ),
                    },

                    "message":
                        (
                            "Stockouts are present "
                            "in the latest period."
                        ),
                })

        severity_rank = {

            "None": 0,
            "Low": 1,
            "Medium": 2,
            "High": 3,
            "Critical": 4,
        }

        overall = "None"

        for anomaly in anomalies:

            severity = anomaly.get(
                "severity",
                "None",
            )

            if (
                severity_rank.get(
                    severity,
                    0,
                )
                >
                severity_rank.get(
                    overall,
                    0,
                )
            ):

                overall = severity

        return {

            "status":
                "Success",

            "count":
                len(anomalies),

            "severity":
                overall,

            "anomalies":
                anomalies,
        }

    # =========================================================
    # ROOT CAUSE ANALYSIS
    # =========================================================

    def root_cause_analysis(
        self,
    ) -> Dict[str, Any]:

        causes: List[
            Dict[str, Any]
        ] = []

        metrics = (
            self.analyze_trends()
            .get(
                "metrics",
                {},
            )
        )

        revenue_growth = self._number(
            metrics.get(
                "revenue",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        profit_growth = self._number(
            metrics.get(
                "operating_profit",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        gross_growth = self._number(
            metrics.get(
                "gross_profit",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        units_growth = self._number(
            metrics.get(
                "units_sold",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        inventory_growth = self._number(
            metrics.get(
                "inventory_value",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        if (
            revenue_growth > 0
            and profit_growth < 0
        ):

            causes.append({

                "cause":
                    "Operating cost or margin pressure",

                "confidence":
                    "High",

                "evidence": {

                    "revenue_growth":
                        round(
                            revenue_growth,
                            2,
                        ),

                    "operating_profit_growth":
                        round(
                            profit_growth,
                            2,
                        ),
                },

                "investigate": [

                    "Operating Cost",
                    "Logistics Cost",
                    "Marketing Cost",
                    "Pricing",
                    "Product Mix",
                ],
            })

        if (
            revenue_growth > 10
            and gross_growth
            < revenue_growth / 2
        ):

            causes.append({

                "cause":
                    "Gross margin pressure",

                "confidence":
                    "High",

                "evidence": {

                    "revenue_growth":
                        round(
                            revenue_growth,
                            2,
                        ),

                    "gross_profit_growth":
                        round(
                            gross_growth,
                            2,
                        ),
                },

                "investigate": [

                    "COGS",
                    "Unit Cost",
                    "Selling Price",
                    "Discount Rate",
                ],
            })

        if inventory_growth < -20:

            causes.append({

                "cause":
                    "Inventory contraction",

                "confidence":
                    "Medium",

                "evidence": {

                    "inventory_growth":
                        round(
                            inventory_growth,
                            2,
                        ),
                },

                "investigate": [

                    "Demand",
                    "Stockouts",
                    "Replenishment",
                    "Product Availability",
                ],
            })

        if (
            revenue_growth > 0
            and units_growth < 0
        ):

            causes.append({

                "cause":
                    "Revenue growth without unit growth",

                "confidence":
                    "Medium",

                "evidence": {

                    "revenue_growth":
                        round(
                            revenue_growth,
                            2,
                        ),

                    "units_sold_growth":
                        round(
                            units_growth,
                            2,
                        ),
                },

                "investigate": [

                    "Selling Price",
                    "Product Mix",
                    "Premium Products",
                    "Discount Strategy",
                ],
            })

        return {

            "status":
                "Success",

            "possible_causes":
                causes,
        }
    # =========================================================
    # FORECASTING
    # =========================================================

    def forecast(
        self,
    ) -> Dict[str, Any]:

        forecast_metrics = [
            "Revenue",
            "Net_Revenue",
            "Gross_Profit",
            "Operating_Profit",
            "Units_Sold",
            "Orders",
            "Customers",
        ]

        forecasts: Dict[str, Any] = {}

        if len(self.df) < 2:

            return {
                "status": "Insufficient Data",
                "method": "Linear Trend Baseline",
                "forecasts": forecasts,
            }

        x = np.arange(
            len(self.df),
            dtype=float,
        )

        for column in forecast_metrics:

            if column not in self.df.columns:
                continue

            y = pd.to_numeric(
                self.df[column],
                errors="coerce",
            ).fillna(0.0).astype(float).to_numpy()

            if len(y) < 2:
                continue

            valid = np.isfinite(y)

            if valid.sum() < 2:
                continue

            x_valid = x[valid]
            y_valid = y[valid]

            try:

                slope, intercept = np.polyfit(
                    x_valid,
                    y_valid,
                    1,
                )

                next_period = (
                    slope * len(self.df)
                    + intercept
                )

                if not math.isfinite(
                    float(next_period)
                ):
                    continue

                if slope > 0.000001:

                    direction = "Increasing"

                elif slope < -0.000001:

                    direction = "Decreasing"

                else:

                    direction = "Stable"

                forecasts[column] = {

                    "next_period_forecast":
                        round(
                            float(next_period),
                            2,
                        ),

                    "direction":
                        direction,

                    "slope":
                        round(
                            float(slope),
                            2,
                        ),
                }

            except (
                TypeError,
                ValueError,
                np.linalg.LinAlgError,
            ):

                continue

        return {

            "status":
                "Success",

            "method":
                "Linear Trend Baseline",

            "forecasts":
                forecasts,
        }

    # =========================================================
    # RISK ANALYSIS
    # =========================================================

    def risk_analysis(
        self,
    ) -> Dict[str, Any]:

        score = 0

        risks: List[
            Dict[str, Any]
        ] = []

        trends = self.analyze_trends()

        anomalies = self.detect_anomalies()

        metrics = trends.get(
            "metrics",
            {},
        )

        revenue_growth = self._number(
            metrics.get(
                "revenue",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        profit_growth = self._number(
            metrics.get(
                "operating_profit",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        inventory_growth = self._number(
            metrics.get(
                "inventory_value",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        # -----------------------------------------------------
        # Current operating profit
        # -----------------------------------------------------

        current_operating_profit = 0.0

        if "Operating_Profit" in self.df.columns:

            current_operating_profit = self._number(
                self.df.iloc[-1][
                    "Operating_Profit"
                ]
            )

        # -----------------------------------------------------
        # Negative operating profit
        # -----------------------------------------------------

        if current_operating_profit < 0:

            score += 40

            risks.append({

                "risk":
                    "Negative Operating Profit",

                "severity":
                    "High",

                "reason":
                    (
                        "Current operating profit is "
                        "negative, meaning operating "
                        "costs exceed operating earnings "
                        "for the latest period."
                    ),
            })

        # -----------------------------------------------------
        # Profitability decline
        # -----------------------------------------------------

        elif profit_growth < -10:

            score += 30

            risks.append({

                "risk":
                    "Profitability Risk",

                "severity":
                    "High",

                "reason":
                    (
                        "Operating profit is declining "
                        "strongly compared with the "
                        "previous period."
                    ),
            })

        # -----------------------------------------------------
        # Inventory risk
        # -----------------------------------------------------

        if inventory_growth < -20:

            score += 25

            risks.append({

                "risk":
                    "Inventory Risk",

                "severity":
                    "High",

                "reason":
                    (
                        "Inventory value is falling "
                        "sharply."
                    ),
            })

        # -----------------------------------------------------
        # Revenue risk
        # -----------------------------------------------------

        if revenue_growth < -10:

            score += 25

            risks.append({

                "risk":
                    "Revenue Risk",

                "severity":
                    "High",

                "reason":
                    (
                        "Revenue is declining "
                        "strongly."
                    ),
            })

        # -----------------------------------------------------
        # Critical anomaly
        # -----------------------------------------------------

        if anomalies.get(
            "severity"
        ) == "Critical":

            score += 15

            risks.append({

                "risk":
                    "Critical Business Anomaly",

                "severity":
                    "Critical",

                "reason":
                    (
                        "A major contradiction exists "
                        "between business indicators."
                    ),
            })

        # -----------------------------------------------------
        # Stockout risk
        # -----------------------------------------------------

        if "Stockouts" in self.df.columns:

            latest_stockouts = self._number(
                self.df.iloc[-1][
                    "Stockouts"
                ]
            )

            if latest_stockouts > 0:

                score += 10

                risks.append({

                    "risk":
                        "Stockout Risk",

                    "severity":
                        "Medium",

                    "reason":
                        (
                            f"{latest_stockouts:.0f} "
                            "stockout events are "
                            "present in the latest "
                            "period."
                        ),
                })

        # -----------------------------------------------------
        # Keep score between 0 and 100
        # -----------------------------------------------------

        score = min(
            max(score, 0),
            100,
        )

        # -----------------------------------------------------
        # Risk level
        # -----------------------------------------------------

        if score >= 70:

            level = "Critical"

        elif score >= 50:

            level = "High"

        elif score >= 25:

            level = "Medium"

        else:

            level = "Low"

        return {

            "status":
                "Success",

            "risk_score":
                int(score),

            "risk_level":
                level,

            "risks":
                risks,
        }
    # =========================================================
    # BUSINESS LIFECYCLE
    # =========================================================

    def lifecycle_analysis(
        self,
    ) -> Dict[str, Any]:

        trends = self.analyze_trends()

        metrics = trends.get(
            "metrics",
            {},
        )

        revenue_growth = self._number(
            metrics.get(
                "revenue",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        profit_growth = self._number(
            metrics.get(
                "operating_profit",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        customers_growth = self._number(
            metrics.get(
                "customers",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        # -----------------------------------------------------
        # Lifecycle classification
        # -----------------------------------------------------

        if (
            revenue_growth > 10
            and profit_growth > 10
        ):

            stage = "Growth"

        elif (
            revenue_growth > 3
            and profit_growth >= 0
        ):

            stage = "Expansion"

        elif (
            abs(revenue_growth) <= 3
            and abs(profit_growth) <= 3
        ):

            stage = "Maturity"

        elif (
            revenue_growth < 0
            and profit_growth < 0
        ):

            stage = "Decline"

        else:

            stage = "Transition / At Risk"

        return {

            "status":
                "Success",

            "stage":
                stage,

            "revenue_growth":
                round(
                    revenue_growth,
                    2,
                ),

            "profit_growth":
                round(
                    profit_growth,
                    2,
                ),

            "customer_growth":
                round(
                    customers_growth,
                    2,
                ),
        }

    # =========================================================
    # WHAT-IF ANALYSIS
    # =========================================================

    def what_if(
        self,
        revenue_change_percent: float = 0.0,
        cost_change_percent: float = 0.0,
    ) -> Dict[str, Any]:

        if self.df.empty:

            return {

                "status":
                    "No Data",
            }

        latest = self.df.iloc[-1]

        revenue = self._number(
            latest.get(
                "Revenue",
                0,
            )
        )

        operating_profit = self._number(
            latest.get(
                "Operating_Profit",
                0,
            )
        )

        # -----------------------------------------------------
        # Estimate operating cost
        # -----------------------------------------------------

        operating_cost = (
            revenue
            - operating_profit
        )

        # Prevent negative estimated cost
        operating_cost = max(
            operating_cost,
            0.0,
        )

        # -----------------------------------------------------
        # Validate inputs
        # -----------------------------------------------------

        revenue_change_percent = self._number(
            revenue_change_percent
        )

        cost_change_percent = self._number(
            cost_change_percent
        )

        # -----------------------------------------------------
        # Projected values
        # -----------------------------------------------------

        new_revenue = (
            revenue
            * (
                1
                + revenue_change_percent / 100.0
            )
        )

        new_cost = (
            operating_cost
            * (
                1
                + cost_change_percent / 100.0
            )
        )

        projected_profit = (
            new_revenue
            - new_cost
        )

        profit_change = (
            projected_profit
            - operating_profit
        )

        if operating_profit != 0:

            profit_change_percent = (
                profit_change
                / abs(operating_profit)
            ) * 100.0

        else:

            profit_change_percent = 0.0

        return {

            "status":
                "Success",

            "assumptions": {

                "revenue_change_percent":
                    round(
                        revenue_change_percent,
                        2,
                    ),

                "cost_change_percent":
                    round(
                        cost_change_percent,
                        2,
                    ),
            },

            "current_revenue":
                round(
                    revenue,
                    2,
                ),

            "projected_revenue":
                round(
                    new_revenue,
                    2,
                ),

            "current_operating_profit":
                round(
                    operating_profit,
                    2,
                ),

            "projected_operating_profit":
                round(
                    projected_profit,
                    2,
                ),

            "profit_change":
                round(
                    profit_change,
                    2,
                ),

            "profit_change_percent":
                round(
                    profit_change_percent,
                    2,
                ),
        }

    # =========================================================
    # AI INSIGHTS
    # =========================================================

    def generate_insights(
        self,
    ) -> List[Dict[str, Any]]:

        insights: List[
            Dict[str, Any]
        ] = []

        trends = self.analyze_trends()

        anomalies = self.detect_anomalies()

        causes = self.root_cause_analysis()

        risks = self.risk_analysis()

        metrics = trends.get(
            "metrics",
            {},
        )

        revenue_growth = self._number(
            metrics.get(
                "revenue",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        profit_growth = self._number(
            metrics.get(
                "operating_profit",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        gross_growth = self._number(
            metrics.get(
                "gross_profit",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        units_growth = self._number(
            metrics.get(
                "units_sold",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        inventory_growth = self._number(
            metrics.get(
                "inventory_value",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        # -----------------------------------------------------
        # Revenue / profit contradiction
        # -----------------------------------------------------

        if (
            revenue_growth > 10
            and profit_growth < -10
        ):

            insights.append({

                "priority":
                    "Critical",

                "title":
                    "Revenue growth is not translating into profit",

                "message":
                    (
                        f"Revenue increased by "
                        f"{revenue_growth:.2f}%, while "
                        f"operating profit decreased by "
                        f"{abs(profit_growth):.2f}%."
                    ),

                "action":
                    (
                        "Investigate operating costs, "
                        "pricing, logistics, marketing "
                        "and product mix."
                    ),
            })

        # -----------------------------------------------------
        # Gross margin pressure
        # -----------------------------------------------------

        if (
            revenue_growth > 10
            and gross_growth
            < revenue_growth / 2
        ):

            insights.append({

                "priority":
                    "High",

                "title":
                    "Gross margin pressure detected",

                "message":
                    (
                        f"Revenue growth is "
                        f"{revenue_growth:.2f}%, while "
                        f"gross profit growth is only "
                        f"{gross_growth:.2f}%."
                    ),

                "action":
                    (
                        "Review COGS, pricing, discounts "
                        "and product-level margins."
                    ),
            })

        # -----------------------------------------------------
        # Inventory decline
        # -----------------------------------------------------

        if inventory_growth < -20:

            insights.append({

                "priority":
                    "High",

                "title":
                    "Inventory contraction detected",

                "message":
                    (
                        f"Inventory value declined by "
                        f"{abs(inventory_growth):.2f}%."
                    ),

                "action":
                    (
                        "Review replenishment levels, "
                        "stockouts and product availability."
                    ),
            })

        # -----------------------------------------------------
        # Revenue and units mismatch
        # -----------------------------------------------------

        if (
            revenue_growth > 0
            and units_growth < 0
        ):

            insights.append({

                "priority":
                    "Medium",

                "title":
                    "Revenue is growing despite lower unit sales",

                "message":
                    (
                        f"Revenue grew by "
                        f"{revenue_growth:.2f}% while "
                        f"units sold declined by "
                        f"{abs(units_growth):.2f}%."
                    ),

                "action":
                    (
                        "Review average selling price, "
                        "premium products and product mix."
                    ),
            })

        # -----------------------------------------------------
        # Risk insight
        # -----------------------------------------------------

        if risks.get(
            "risk_level"
        ) in [
            "High",
            "Critical",
        ]:

            insights.append({

                "priority":
                    risks.get(
                        "risk_level",
                        "High",
                    ),

                "title":
                    "Business risk requires attention",

                "message":
                    (
                        f"Current calculated risk "
                        f"score is "
                        f"{risks.get('risk_score', 0)}/100."
                    ),

                "action":
                    (
                        "Review the detected risk "
                        "factors before making "
                        "major decisions."
                    ),
            })

        # -----------------------------------------------------
        # Anomaly insight
        # -----------------------------------------------------

        if anomalies.get(
            "count",
            0,
        ) > 0:

            for anomaly in anomalies.get(
                "anomalies",
                [],
            ):

                if not isinstance(
                    anomaly,
                    dict,
                ):
                    continue

                insights.append({

                    "priority":
                        anomaly.get(
                            "severity",
                            "Medium",
                        ),

                    "title":
                        anomaly.get(
                            "type",
                            "Business anomaly",
                        ),

                    "message":
                        anomaly.get(
                            "message",
                            "An anomaly was detected.",
                        ),

                    "action":
                        (
                            "Investigate the evidence "
                            "associated with this anomaly."
                        ),
                })

        # -----------------------------------------------------
        # Fallback insight
        # -----------------------------------------------------

        if not insights:

            insights.append({

                "priority":
                    "Normal",

                "title":
                    "No critical business contradiction detected",

                "message":
                    (
                        "Current indicators do not "
                        "show a major contradiction."
                    ),

                "action":
                    (
                        "Continue monitoring trends "
                        "and key business KPIs."
                    ),
            })

        # -----------------------------------------------------
        # Remove duplicate insights
        # -----------------------------------------------------

        unique_insights = []

        seen_titles = set()

        for insight in insights:

            title = str(
                insight.get(
                    "title",
                    "",
                )
            )

            if title in seen_titles:
                continue

            seen_titles.add(title)

            unique_insights.append(
                insight
            )

        return unique_insights
    # =========================================================
    # RECOMMENDATIONS
    # =========================================================

    def generate_recommendations(
        self,
    ) -> List[Dict[str, Any]]:

        recommendations: List[
            Dict[str, Any]
        ] = []

        risk = self.risk_analysis()

        anomalies = self.detect_anomalies()

        trends = self.analyze_trends()

        metrics = trends.get(
            "metrics",
            {},
        )

        revenue_growth = self._number(
            metrics.get(
                "revenue",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        profit_growth = self._number(
            metrics.get(
                "operating_profit",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        inventory_growth = self._number(
            metrics.get(
                "inventory_value",
                {},
            ).get(
                "growth_percent",
                0,
            )
        )

        # -----------------------------------------------------
        # HIGH / CRITICAL RISK
        # -----------------------------------------------------

        if risk.get(
            "risk_level"
        ) in [
            "High",
            "Critical",
        ]:

            recommendations.append({

                "priority":
                    risk.get(
                        "risk_level",
                        "High",
                    ),

                "recommendation":
                    (
                        "Prioritize risk mitigation "
                        "and review the main negative "
                        "KPI drivers."
                    ),
            })

        # -----------------------------------------------------
        # REVENUE / PROFIT PROBLEM
        # -----------------------------------------------------

        if (
            revenue_growth > 10
            and profit_growth < 0
        ):

            recommendations.append({

                "priority":
                    "High",

                "recommendation":
                    (
                        "Investigate why revenue growth "
                        "is not converting into operating "
                        "profit."
                    ),
            })

        # -----------------------------------------------------
        # INVENTORY PROBLEM
        # -----------------------------------------------------

        if inventory_growth < -20:

            recommendations.append({

                "priority":
                    "High",

                "recommendation":
                    (
                        "Review inventory replenishment "
                        "and stock availability before "
                        "demand is lost."
                    ),
            })

        # -----------------------------------------------------
        # ANOMALIES
        # -----------------------------------------------------

        if anomalies.get(
            "count",
            0,
        ) > 0:

            recommendations.append({

                "priority":
                    "Medium",

                "recommendation":
                    (
                        "Investigate detected anomalies "
                        "using their evidence and "
                        "root-cause indicators."
                    ),
            })

        # -----------------------------------------------------
        # FALLBACK
        # -----------------------------------------------------

        if not recommendations:

            recommendations.append({

                "priority":
                    "Normal",

                "recommendation":
                    (
                        "Continue monitoring business "
                        "KPIs and compare future periods "
                        "against the current baseline."
                    ),
            })

        return recommendations

    # =========================================================
    # COMPLETE ANALYSIS PIPELINE
    # =========================================================

    def analyze(
        self,
    ) -> Dict[str, Any]:
        """
        Main entry point used by app.business_engine.

        Executes every intelligence module and returns
        the exact structure expected by the dashboard.
        """

        # -----------------------------------------------------
        # 1. TRENDS
        # -----------------------------------------------------

        trends = self.analyze_trends()

        # -----------------------------------------------------
        # 2. ANOMALIES
        # -----------------------------------------------------

        anomalies = self.detect_anomalies()

        # -----------------------------------------------------
        # 3. ROOT CAUSES
        # -----------------------------------------------------

        root_causes = (
            self.root_cause_analysis()
        )

        # -----------------------------------------------------
        # 4. FORECAST
        # -----------------------------------------------------

        forecast = self.forecast()

        # -----------------------------------------------------
        # 5. RISK
        # -----------------------------------------------------

        risk = self.risk_analysis()

        # -----------------------------------------------------
        # 6. LIFECYCLE
        # -----------------------------------------------------

        lifecycle = (
            self.lifecycle_analysis()
        )

        # -----------------------------------------------------
        # 7. AI INSIGHTS
        # -----------------------------------------------------

        insights = (
            self.generate_insights()
        )

        # -----------------------------------------------------
        # 8. RECOMMENDATIONS
        # -----------------------------------------------------

        recommendations = (
            self.generate_recommendations()
        )

        # -----------------------------------------------------
        # FINAL RESULT
        # -----------------------------------------------------

        return {

            "status":
                "Success",

            "trends":
                trends,

            "anomalies":
                anomalies,

            "root_causes":
                root_causes,

            "forecast":
                forecast,

            "risk":
                risk,

            "lifecycle":
                lifecycle,

            "insights":
                insights,

            "recommendations":
                recommendations,
        }