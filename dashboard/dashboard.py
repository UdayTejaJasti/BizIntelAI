from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# =========================================================
# PROJECT PATH
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.business_engine import analyze_company


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="BizIntel AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 0;
    }

    .subtitle {
        font-size: 17px;
        opacity: 0.75;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 26px;
        font-weight: 700;
        margin-top: 20px;
    }

    .insight-box {
        padding: 18px;
        border-radius: 12px;
        margin-bottom: 12px;
        border: 1px solid rgba(128,128,128,0.25);
    }

    .small-label {
        font-size: 13px;
        opacity: 0.7;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SAFE HELPERS
# =========================================================

def safe_number(
    value: Any,
    default: float = 0.0,
) -> float:

    try:
        number = float(value)

        if pd.isna(number):
            return default

        return number

    except (TypeError, ValueError):
        return default


def safe_text(
    value: Any,
    default: str = "Unknown",
) -> str:

    if value is None:
        return default

    return str(value)


def safe_dict(value: Any) -> dict:
    if isinstance(value, dict):
        return value

    return {}


def safe_list(value: Any) -> list:
    if isinstance(value, list):
        return value

    return []


# =========================================================
# MONTH NORMALIZATION
# =========================================================

def normalize_month_column(
    monthly: pd.DataFrame,
) -> pd.DataFrame:

    monthly = monthly.copy()

    if "Month" not in monthly.columns:
        return monthly

    month_names = {
        1: "Jan",
        2: "Feb",
        3: "Mar",
        4: "Apr",
        5: "May",
        6: "Jun",
        7: "Jul",
        8: "Aug",
        9: "Sep",
        10: "Oct",
        11: "Nov",
        12: "Dec",
    }

    numeric_months = pd.to_numeric(
        monthly["Month"],
        errors="coerce",
    )

    if numeric_months.notna().sum() > 0:

        converted = (
            numeric_months
            .round()
            .astype("Int64")
            .map(month_names)
        )

        # If mapping produced valid month names,
        # use them.
        if converted.notna().sum() > 0:
            monthly["Month"] = converted
            return monthly

    dates = pd.to_datetime(
        monthly["Month"],
        errors="coerce",
    )

    if dates.notna().sum() > 0:

        monthly["Month"] = dates.dt.strftime("%b")

        return monthly

    monthly["Month"] = (
        monthly["Month"]
        .astype(str)
    )

    return monthly


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="main-title">🧠 BizIntel AI</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">'
    "AI-Augmented Business Intelligence & Decision Support Platform"
    "</div>",
    unsafe_allow_html=True,
)

st.divider()


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.header("📂 Data Center")

    uploaded_file = st.file_uploader(
        "Upload Company Dataset",
        type=["xlsx", "xls"],
        help=(
            "Upload an Excel workbook containing "
            "Transactions, Inventory and Monthly_Summary."
        ),
    )

    st.divider()

    st.markdown("### 🧠 Intelligence Modules")

    st.write("✓ Financial Analysis")
    st.write("✓ Sales Intelligence")
    st.write("✓ Inventory Intelligence")
    st.write("✓ Trend Detection")
    st.write("✓ Anomaly Detection")
    st.write("✓ Root-Cause Analysis")
    st.write("✓ Forecasting")
    st.write("✓ Risk Analysis")
    st.write("✓ Business Lifecycle")
    st.write("✓ AI Insights")
    st.write("✓ Recommendations")

    st.divider()

    st.caption(
        "BizIntel AI — Integrated Business Intelligence Platform"
    )


# =========================================================
# NO DATASET
# =========================================================

if uploaded_file is None:

    st.info(
        "👈 Upload an Excel company dataset "
        "from the sidebar to start analysis."
    )

    st.markdown("## What BizIntel AI does")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("### 📊 Understand")

        st.write(
            "Automatically analyze financial, "
            "sales and inventory performance."
        )

    with col2:

        st.markdown("### 🔍 Diagnose")

        st.write(
            "Detect anomalies, contradictions "
            "and potential business problems."
        )

    with col3:

        st.markdown("### 🎯 Decide")

        st.write(
            "Generate forecasts, risks, "
            "insights and decision-support "
            "recommendations."
        )

    st.stop()


# =========================================================
# SAVE UPLOADED FILE
# =========================================================

upload_directory = (
    PROJECT_ROOT
    / "data"
    / "uploads"
)

upload_directory.mkdir(
    parents=True,
    exist_ok=True,
)

uploaded_path = (
    upload_directory
    / uploaded_file.name
)

with open(
    uploaded_path,
    "wb",
) as file:

    file.write(
        uploaded_file.getbuffer()
    )


# =========================================================
# RUN COMPLETE ANALYSIS
# =========================================================

with st.spinner(
    "🧠 BizIntel AI is analyzing your company..."
):

    try:

        analysis = analyze_company(
            uploaded_path
        )

    except Exception as error:

        st.error(
            "❌ The dataset could not be analyzed."
        )

        st.exception(error)

        st.stop()


# =========================================================
# EXTRACT RESULTS
# =========================================================

financial = safe_dict(
    analysis.get("financial")
)

sales = safe_dict(
    analysis.get("sales")
)

inventory = safe_dict(
    analysis.get("inventory")
)

health = safe_dict(
    analysis.get("business_health")
)

intelligence = safe_dict(
    analysis.get("intelligence")
)


# =========================================================
# INTELLIGENCE RESULTS
# =========================================================

trends = safe_dict(
    intelligence.get("trends")
)

anomalies = safe_dict(
    intelligence.get("anomalies")
)

root_causes = safe_dict(
    intelligence.get("root_causes")
)

forecast = safe_dict(
    intelligence.get("forecast")
)

risk = safe_dict(
    intelligence.get("risk")
)

lifecycle = safe_dict(
    intelligence.get("lifecycle")
)

insights = safe_list(
    intelligence.get("insights")
)

recommendations = safe_list(
    intelligence.get("recommendations")
)


# =========================================================
# LOAD MONTHLY SUMMARY
# =========================================================

monthly_summary = None

try:

    monthly_summary = pd.read_excel(
        uploaded_path,
        sheet_name="Monthly_Summary",
    )

    monthly_summary = normalize_month_column(
        monthly_summary
    )

except Exception:

    monthly_summary = None


# =========================================================
# EXECUTIVE COMMAND CENTER
# =========================================================

st.markdown(
    '<div class="section-title">'
    "🎯 Executive Command Center"
    "</div>",
    unsafe_allow_html=True,
)

st.caption(
    f"Analyzed dataset: **{uploaded_file.name}**"
)


# =========================================================
# KPI VALUES
# =========================================================

revenue = safe_number(
    financial.get("revenue", 0)
)

operating_profit = safe_number(
    financial.get("operating_profit", 0)
)

gross_margin = safe_number(
    financial.get(
        "gross_margin_percent",
        0,
    )
)

health_score = safe_number(
    health.get(
        "health_score",
        0,
    )
)

risk_score = safe_number(
    risk.get(
        "risk_score",
        0,
    )
)

risk_level = safe_text(
    risk.get(
        "risk_level",
        "Unknown",
    )
)


# =========================================================
# KPI CARDS
# =========================================================

k1, k2, k3, k4, k5 = st.columns(5)

with k1:

    st.metric(
        "💰 Revenue",
        f"₹{revenue:,.0f}",
    )

with k2:

    st.metric(
        "📈 Operating Profit",
        f"₹{operating_profit:,.0f}",
    )

with k3:

    st.metric(
        "📊 Gross Margin",
        f"{gross_margin:.2f}%",
    )

with k4:

    st.metric(
        "❤️ Business Health",
        f"{health_score:.0f}/100",
    )

with k5:

    st.metric(
        "⚠️ Risk Score",
        f"{risk_score:.0f}/100",
        delta=risk_level,
    )


# =========================================================
# BUSINESS STATUS
# =========================================================

st.divider()

status_col1, status_col2, status_col3 = st.columns(3)

with status_col1:

    st.info(
        f"**Business Health**\n\n"
        f"{safe_text(health.get('status'))}"
    )

with status_col2:

    st.info(
        f"**Lifecycle Stage**\n\n"
        f"{safe_text(lifecycle.get('stage'))}"
    )

with status_col3:

    st.info(
        f"**Detected Risk**\n\n"
        f"{risk_level}"
    )


# =========================================================
# MAIN TABS
# =========================================================

(
    overview_tab,
    intelligence_tab,
    forecast_tab,
    risk_tab,
    insights_tab,
) = st.tabs(
    [
        "📊 Overview",
        "🧠 Intelligence",
        "🔮 Forecast",
        "⚠️ Risk",
        "💡 AI Insights",
    ]
)


# =========================================================
# OVERVIEW TAB
# =========================================================

with overview_tab:

    st.subheader(
        "📈 Business Performance"
    )

    if (
        monthly_summary is not None
        and not monthly_summary.empty
    ):

        monthly = monthly_summary.copy()

        fig = go.Figure()

        if "Revenue" in monthly.columns:

            fig.add_trace(
                go.Scatter(
                    x=monthly["Month"],
                    y=pd.to_numeric(
                        monthly["Revenue"],
                        errors="coerce",
                    ),
                    mode="lines+markers",
                    name="Revenue",
                )
            )

        if "Gross_Profit" in monthly.columns:

            fig.add_trace(
                go.Scatter(
                    x=monthly["Month"],
                    y=pd.to_numeric(
                        monthly["Gross_Profit"],
                        errors="coerce",
                    ),
                    mode="lines+markers",
                    name="Gross Profit",
                )
            )

        if "Operating_Profit" in monthly.columns:

            fig.add_trace(
                go.Scatter(
                    x=monthly["Month"],
                    y=pd.to_numeric(
                        monthly["Operating_Profit"],
                        errors="coerce",
                    ),
                    mode="lines+markers",
                    name="Operating Profit",
                )
            )

        fig.update_layout(
            title=(
                "Revenue, Gross Profit & "
                "Operating Profit"
            ),
            xaxis_title="Period",
            yaxis_title="Amount",
            hovermode="x unified",
            height=500,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    else:

        st.warning(
            "Monthly_Summary data is not available "
            "for the performance chart."
        )

    # -----------------------------------------------------
    # SALES
    # -----------------------------------------------------

    st.subheader(
        "🛒 Sales Intelligence"
    )

    s1, s2, s3, s4 = st.columns(4)

    with s1:

        st.metric(
            "Orders",
            f"{safe_number(sales.get('orders')):,.0f}",
        )

    with s2:

        st.metric(
            "Customers",
            f"{safe_number(sales.get('customers')):,.0f}",
        )

    with s3:

        st.metric(
            "Units Sold",
            f"{safe_number(sales.get('units_sold')):,.0f}",
        )

    with s4:

        st.metric(
            "Return Rate",
            f"{safe_number(sales.get('return_rate_percent')):.2f}%",
        )

    # -----------------------------------------------------
    # INVENTORY
    # -----------------------------------------------------

    st.subheader(
        "📦 Inventory Intelligence"
    )

    i1, i2, i3 = st.columns(3)

    with i1:

        st.metric(
            "Inventory Value",
            f"₹{safe_number(inventory.get('inventory_value')):,.0f}",
        )

    with i2:

        st.metric(
            "Inventory Units",
            f"{safe_number(inventory.get('inventory_units')):,.0f}",
        )

    with i3:

        st.metric(
            "Stockout Rate",
            f"{safe_number(inventory.get('stockout_rate_percent')):.2f}%",
        )


# =========================================================
# INTELLIGENCE TAB
# =========================================================

with intelligence_tab:

    st.subheader(
        "📈 Trend Intelligence"
    )

    trend_metrics = safe_dict(
        trends.get("metrics")
    )

    if trend_metrics:

        trend_columns = st.columns(3)

        for index, (name, data) in enumerate(
            trend_metrics.items()
        ):

            if not isinstance(data, dict):
                continue

            with trend_columns[index % 3]:

                growth = safe_number(
                    data.get(
                        "growth_percent",
                        0,
                    )
                )

                trend_name = safe_text(
                    data.get(
                        "trend",
                        "Unknown",
                    )
                )

                st.metric(
                    name.replace(
                        "_",
                        " ",
                    ).title(),
                    f"{growth:.2f}%",
                    trend_name,
                )

    else:

        st.info(
            "No trend metrics available."
        )

    # -----------------------------------------------------
    # TREND SUMMARY
    # -----------------------------------------------------

    st.divider()

    trend_col1, trend_col2 = st.columns(2)

    with trend_col1:

        st.metric(
            "Overall Trend",
            safe_text(
                trends.get(
                    "overall_trend",
                    "Unknown",
                )
            ),
        )

    with trend_col2:

        st.metric(
            "Average Growth",
            f"{safe_number(trends.get('average_growth_percent')):.2f}%",
        )

    # -----------------------------------------------------
    # ANOMALIES
    # -----------------------------------------------------

    st.divider()

    st.subheader(
        "🚨 Anomaly Detection"
    )

    anomaly_count = safe_number(
        anomalies.get(
            "count",
            0,
        )
    )

    anomaly_severity = safe_text(
        anomalies.get(
            "severity",
            "None",
        ),
        "None",
    )

    a1, a2 = st.columns(2)

    with a1:

        st.metric(
            "Detected Anomalies",
            f"{anomaly_count:.0f}",
        )

    with a2:

        st.metric(
            "Highest Severity",
            anomaly_severity,
        )

    detected_anomalies = safe_list(
        anomalies.get(
            "anomalies",
            [],
        )
    )

    if not detected_anomalies:

        st.success(
            "✅ No major anomalies detected."
        )

    else:

        for anomaly in detected_anomalies:

            if not isinstance(
                anomaly,
                dict,
            ):
                continue

            severity = safe_text(
                anomaly.get(
                    "severity",
                    "Unknown",
                )
            )

            title = safe_text(
                anomaly.get(
                    "type",
                    "Anomaly",
                )
            )

            message = safe_text(
                anomaly.get(
                    "message",
                    "",
                ),
                "",
            )

            with st.expander(
                f"{severity} — {title}"
            ):

                st.write(message)

                evidence = anomaly.get(
                    "evidence",
                    {},
                )

                if evidence:

                    st.write(
                        "**Evidence:**"
                    )

                    st.json(evidence)

    # -----------------------------------------------------
    # ROOT CAUSE
    # -----------------------------------------------------

    st.divider()

    st.subheader(
        "🔍 Root-Cause Analysis"
    )

    causes = safe_list(
        root_causes.get(
            "possible_causes",
            [],
        )
    )

    if not causes:

        st.success(
            "✅ No major root-cause indicators detected."
        )

    else:

        for cause in causes:

            if not isinstance(
                cause,
                dict,
            ):
                continue

            confidence = safe_text(
                cause.get(
                    "confidence",
                    "Unknown",
                )
            )

            cause_name = safe_text(
                cause.get(
                    "cause",
                    "Unknown",
                )
            )

            with st.expander(
                f"{confidence} confidence — {cause_name}"
            ):

                evidence = cause.get(
                    "evidence",
                    {},
                )

                if evidence:

                    st.write(
                        "**Evidence**"
                    )

                    st.json(evidence)

                investigate = safe_list(
                    cause.get(
                        "investigate",
                        [],
                    )
                )

                if investigate:

                    st.write(
                        "**Investigate:**"
                    )

                    for item in investigate:

                        st.write(
                            f"• {item}"
                        )


# =========================================================
# FORECAST TAB
# =========================================================

with forecast_tab:
    st.subheader(
        "🔮 Business Forecast"
    )

    st.caption(
        "Forecast generated by the BizIntel AI "
        "linear trend baseline."
    )

    forecast_status = safe_text(
        forecast.get(
            "status",
            "Unknown",
        )
    )

    forecast_method = safe_text(
        forecast.get(
            "method",
            "Unknown",
        )
    )

    f1, f2 = st.columns(2)

    with f1:

        st.metric(
            "Forecast Status",
            forecast_status,
        )

    with f2:

        st.metric(
            "Method",
            forecast_method,
        )

    forecast_data = safe_dict(
        forecast.get(
            "forecasts",
            {},
        )
    )

    if not forecast_data:

        st.warning(
            "⚠️ No forecast data is available."
        )

    else:

        st.subheader(
            "Next Period Forecast"
        )

        forecast_columns = st.columns(3)

        for index, (
            column,
            data,
        ) in enumerate(
            forecast_data.items()
        ):

            if not isinstance(
                data,
                dict,
            ):
                continue

            value = safe_number(
                data.get(
                    "next_period_forecast",
                    0,
                )
            )

            direction = safe_text(
                data.get(
                    "direction",
                    "Unknown",
                )
            )

            slope = safe_number(
                data.get(
                    "slope",
                    0,
                )
            )

            with forecast_columns[
                index % 3
            ]:

                st.metric(
                    column.replace(
                        "_",
                        " ",
                    ).title(),
                    f"{value:,.2f}",
                    direction,
                )

                st.caption(
                    f"Slope: {slope:,.2f}"
                )

        # -------------------------------------------------
        # FORECAST TABLE
        # -------------------------------------------------

        rows = []

        for column, data in forecast_data.items():

            if not isinstance(
                data,
                dict,
            ):
                continue

            rows.append(
                {
                    "Metric":
                        column.replace(
                            "_",
                            " ",
                        ).title(),

                    "Next Period Forecast":
                        safe_number(
                            data.get(
                                "next_period_forecast",
                                0,
                            )
                        ),

                    "Direction":
                        safe_text(
                            data.get(
                                "direction",
                                "Unknown",
                            )
                        ),

                    "Slope":
                        safe_number(
                            data.get(
                                "slope",
                                0,
                            )
                        ),
                }
            )

        if rows:

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True,
            )


# =========================================================
# RISK TAB
# =========================================================

with risk_tab:

    st.subheader(
        "⚠️ Business Risk Analysis"
    )

    current_risk_score = safe_number(
        risk.get(
            "risk_score",
            0,
        )
    )

    current_risk_level = safe_text(
        risk.get(
            "risk_level",
            "Unknown",
        )
    )

    risk_status = safe_text(
        risk.get(
            "status",
            "Unknown",
        )
    )

    r1, r2, r3 = st.columns(3)

    with r1:

        st.metric(
            "Risk Score",
            f"{current_risk_score:.0f}/100",
        )

    with r2:

        st.metric(
            "Risk Level",
            current_risk_level,
        )

    with r3:

        st.metric(
            "Status",
            risk_status,
        )

    st.divider()

    risk_items = safe_list(
        risk.get(
            "risks",
            [],
        )
    )

    if not risk_items:

        st.success(
            "✅ No major business risks detected."
        )

    else:

        st.subheader(
            "Detected Risks"
        )

        for risk_item in risk_items:

            if not isinstance(
                risk_item,
                dict,
            ):
                continue

            risk_name = safe_text(
                risk_item.get(
                    "risk",
                    "Risk",
                )
            )

            severity = safe_text(
                risk_item.get(
                    "severity",
                    "Unknown",
                )
            )

            reason = safe_text(
                risk_item.get(
                    "reason",
                    "",
                ),
                "",
            )

            with st.expander(
                f"⚠️ {risk_name} — {severity}"
            ):

                st.write(
                    reason
                )

    # -----------------------------------------------------
    # RISK VISUAL
    # -----------------------------------------------------

    st.divider()

    st.subheader(
        "Risk Score"
    )

    risk_fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=current_risk_score,
            title={
                "text":
                    f"Risk Level: {current_risk_level}"
            },
            gauge={
                "axis": {
                    "range": [0, 100]
                },
            },
        )
    )

    risk_fig.update_layout(
        height=350
    )

    st.plotly_chart(
        risk_fig,
        use_container_width=True,
    )


# =========================================================
# AI INSIGHTS TAB
# =========================================================

with insights_tab:

    st.subheader(
        "💡 AI-Generated Business Insights"
    )

    if not insights:

        st.info(
            "No AI insights are available."
        )

    else:

        for insight in insights:

            if not isinstance(
                insight,
                dict,
            ):
                continue

            priority = safe_text(
                insight.get(
                    "priority",
                    "Normal",
                )
            )

            title = safe_text(
                insight.get(
                    "title",
                    "Business Insight",
                )
            )

            message = safe_text(
                insight.get(
                    "message",
                    "",
                ),
                "",
            )

            action = safe_text(
                insight.get(
                    "action",
                    "",
                ),
                "",
            )

            st.markdown(
                '<div class="insight-box">',
                unsafe_allow_html=True,
            )

            st.markdown(
                f"### 💡 {title}"
            )

            st.write(
                f"**Priority:** {priority}"
            )

            if message:

                st.write(
                    message
                )

            if action:

                st.info(
                    f"🎯 **Recommended Action:** {action}"
                )

            st.markdown(
                "</div>",
                unsafe_allow_html=True,
            )

    # -----------------------------------------------------
    # RECOMMENDATIONS
    # -----------------------------------------------------

    st.divider()

    st.subheader(
        "🎯 Business Recommendations"
    )

    if not recommendations:

        st.info(
            "No recommendations are available."
        )

    else:

        for index, recommendation in enumerate(
            recommendations,
            start=1,
        ):

            if isinstance(
                recommendation,
                dict,
            ):

                title = safe_text(
                    recommendation.get(
                        "title",
                        f"Recommendation {index}",
                    )
                )

                message = safe_text(
                    recommendation.get(
                        "message",
                        recommendation.get(
                            "recommendation",
                            "",
                        ),
                    ),
                    "",
                )

                priority = safe_text(
                    recommendation.get(
                        "priority",
                        "Normal",
                    )
                )

                with st.expander(
                    f"🎯 {index}. {title}"
                ):

                    st.write(
                        f"**Priority:** {priority}"
                    )

                    st.write(
                        message
                    )

                    if recommendation.get(
                        "action"
                    ):

                        st.write(
                            "**Action:** "
                            + safe_text(
                                recommendation.get(
                                    "action"
                                )
                            )
                        )

            else:

                st.write(
                    f"**{index}.** "
                    f"{recommendation}"
                )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "🧠 BizIntel AI | "
    "AI-Augmented Business Intelligence & Decision Support Platform"
)