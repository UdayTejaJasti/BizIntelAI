from __future__ import annotations

from pathlib import Path
from pprint import pprint

from app.business_engine import analyze_company


# =========================================================
# CONFIGURATION
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def find_excel_file() -> Path:
    """
    Automatically find the main Excel dataset
    inside the project directory.
    """

    ignored_directories = {
        ".venv",
        "venv",
        "__pycache__",
        ".git",
        "Include",
        "Lib",
        "Scripts",
    }

    excel_files = []

    for path in PROJECT_ROOT.rglob("*.xlsx"):

        if any(
            part in ignored_directories
            for part in path.parts
        ):
            continue

        excel_files.append(path)

    if not excel_files:

        raise FileNotFoundError(
            "No Excel (.xlsx) dataset was found "
            "inside the BizIntelAI project."
        )

    # Select the most recently modified Excel file.
    excel_files.sort(
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )

    return excel_files[0]


# =========================================================
# PRINT HELPERS
# =========================================================

def print_section(title: str):

    print()
    print("=" * 75)
    print(title)
    print("=" * 75)


def print_metric_trends(trends: dict):

    print_section("TREND ANALYSIS")

    print(
        f"Previous Period : "
        f"{trends.get('previous_period', 'N/A')}"
    )

    print(
        f"Current Period  : "
        f"{trends.get('current_period', 'N/A')}"
    )

    print(
        f"Average Growth  : "
        f"{trends.get('average_growth_percent', 0):.2f}%"
    )

    print()
    print("METRIC TRENDS")
    print("-" * 75)

    metrics = trends.get("metrics", {})

    for name, data in metrics.items():

        growth = data.get(
            "growth_percent",
            0
        )

        trend = data.get(
            "trend",
            "Unknown"
        )

        print(
            f"{name.replace('_', ' ').title():25}"
            f"{growth:10.2f}%  ->  {trend}"
        )


def print_anomalies(anomaly_data: dict):

    print_section("ANOMALY DETECTION")

    print(
        f"Anomalies Detected : "
        f"{anomaly_data.get('count', 0)}"
    )

    print(
        f"Overall Severity   : "
        f"{anomaly_data.get('severity', 'None')}"
    )

    anomalies = anomaly_data.get(
        "anomalies",
        []
    )

    if not anomalies:

        print()
        print(
            "No significant anomalies detected."
        )

        return

    for index, anomaly in enumerate(
        anomalies,
        start=1
    ):

        print()

        print(
            f"{index}. "
            f"{anomaly.get('type', 'Unknown')}"
        )

        print(
            f"   Severity : "
            f"{anomaly.get('severity', 'Unknown')}"
        )

        print(
            f"   Message  : "
            f"{anomaly.get('message', '')}"
        )

        evidence = anomaly.get(
            "evidence",
            {}
        )

        if evidence:

            print(
                f"   Evidence : "
                f"{evidence}"
            )


def print_root_causes(root_data: dict):

    print_section("ROOT-CAUSE ANALYSIS")

    causes = root_data.get(
        "possible_causes",
        []
    )

    if not causes:

        print(
            "No major root-cause indicators detected."
        )

        return

    for index, cause in enumerate(
        causes,
        start=1
    ):

        print()

        print(
            f"{index}. "
            f"{cause.get('cause', 'Unknown')}"
        )

        print(
            f"   Confidence : "
            f"{cause.get('confidence', 'Unknown')}"
        )

        evidence = cause.get(
            "evidence",
            {}
        )

        if evidence:

            print(
                f"   Evidence   : "
                f"{evidence}"
            )

        investigate = cause.get(
            "investigate",
            []
        )

        if investigate:

            print(
                "   Investigate : "
                + ", ".join(investigate)
            )


def print_forecast(forecast_data: dict):

    print_section("FORECAST")

    print(
        f"Method : "
        f"{forecast_data.get('method', 'N/A')}"
    )

    forecasts = forecast_data.get(
        "forecasts",
        {}
    )

    if not forecasts:

        print(
            "Forecast could not be generated."
        )

        return

    for name, data in forecasts.items():

        print(
            f"{name.replace('_', ' ').title():25}"
            f" -> "
            f"{data.get('next_period_forecast', 0):,.2f}"
            f"  ({data.get('direction', 'Unknown')})"
        )


def print_risk(risk_data: dict):

    print_section("RISK ANALYSIS")

    print(
        f"Risk Score : "
        f"{risk_data.get('risk_score', 0)}/100"
    )

    print(
        f"Risk Level : "
        f"{risk_data.get('risk_level', 'Unknown')}"
    )

    risks = risk_data.get(
        "risks",
        []
    )

    if not risks:

        print(
            "No major risks detected."
        )

        return

    for index, risk in enumerate(
        risks,
        start=1
    ):

        print()

        print(
            f"{index}. "
            f"{risk.get('risk', 'Unknown')}"
        )

        print(
            f"   Severity : "
            f"{risk.get('severity', 'Unknown')}"
        )

        print(
            f"   Reason   : "
            f"{risk.get('reason', '')}"
        )


def print_lifecycle(lifecycle_data: dict):

    print_section("BUSINESS LIFECYCLE")

    print(
        f"Business Stage : "
        f"{lifecycle_data.get('stage', 'Unknown')}"
    )

    print(
        f"Revenue Growth : "
        f"{lifecycle_data.get('revenue_growth', 0):.2f}%"
    )

    print(
        f"Profit Growth  : "
        f"{lifecycle_data.get('profit_growth', 0):.2f}%"
    )

    print(
        f"Customer Growth: "
        f"{lifecycle_data.get('customer_growth', 0):.2f}%"
    )


def print_insights(insights):

    print_section("AI-READY BUSINESS INSIGHTS")

    if not insights:

        print(
            "No insights generated."
        )

        return

    for index, insight in enumerate(
        insights,
        start=1
    ):

        print()

        print(
            f"{index}. "
            f"[{insight.get('priority', 'Normal')}] "
            f"{insight.get('title', 'Insight')}"
        )

        print(
            f"   {insight.get('message', '')}"
        )

        print(
            f"   ACTION: "
            f"{insight.get('action', '')}"
        )


# =========================================================
# MAIN
# =========================================================

def main():

    print()
    print("=" * 75)
    print("              BIZINTEL AI - BUSINESS ANALYSIS")
    print("=" * 75)

    try:

        # -----------------------------------------------------
        # FIND DATASET
        # -----------------------------------------------------

        file_path = find_excel_file()

        print()
        print(
            f"Dataset : {file_path.name}"
        )

        print(
            f"Path    : {file_path}"
        )

        # -----------------------------------------------------
        # RUN COMPLETE ANALYSIS
        # -----------------------------------------------------

        analysis = analyze_company(
            file_path
        )

        # -----------------------------------------------------
        # BASIC INFORMATION
        # -----------------------------------------------------

        print_section("DATASET INFORMATION")

        print(
            f"Excel File : "
            f"{analysis.get('file', file_path)}"
        )

        print(
            f"Sheets     : "
            f"{', '.join(analysis.get('sheets', []))}"
        )

        # -----------------------------------------------------
        # FINANCIAL
        # -----------------------------------------------------

        print_section("FINANCIAL ANALYSIS")

        financial = analysis.get(
            "financial",
            {}
        )

        pprint(
            financial,
            sort_dicts=False
        )

        # -----------------------------------------------------
        # SALES
        # -----------------------------------------------------

        print_section("SALES ANALYSIS")

        sales = analysis.get(
            "sales",
            {}
        )

        pprint(
            sales,
            sort_dicts=False
        )

        # -----------------------------------------------------
        # INVENTORY
        # -----------------------------------------------------

        print_section("INVENTORY ANALYSIS")

        inventory = analysis.get(
            "inventory",
            {}
        )

        pprint(
            inventory,
            sort_dicts=False
        )

        # -----------------------------------------------------
        # BUSINESS HEALTH
        # -----------------------------------------------------

        print_section("BUSINESS HEALTH")

        business_health = analysis.get(
            "business_health",
            {}
        )

        pprint(
            business_health,
            sort_dicts=False
        )

        # -----------------------------------------------------
        # PHASE-5 INTELLIGENCE
        # -----------------------------------------------------

        intelligence = analysis.get(
            "intelligence",
            {}
        )

        # -----------------------------------------------------
        # TRENDS
        # -----------------------------------------------------

        print_metric_trends(
            intelligence.get(
                "trends",
                {}
            )
        )

        # -----------------------------------------------------
        # ANOMALIES
        # -----------------------------------------------------

        print_anomalies(
            intelligence.get(
                "anomalies",
                {}
            )
        )

        # -----------------------------------------------------
        # ROOT CAUSES
        # -----------------------------------------------------

        print_root_causes(
            intelligence.get(
                "root_causes",
                {}
            )
        )

        # -----------------------------------------------------
        # FORECAST
        # -----------------------------------------------------

        print_forecast(
            intelligence.get(
                "forecast",
                {}
            )
        )

        # -----------------------------------------------------
        # RISK
        # -----------------------------------------------------

        print_risk(
            intelligence.get(
                "risk",
                {}
            )
        )

        # -----------------------------------------------------
        # LIFECYCLE
        # -----------------------------------------------------

        print_lifecycle(
            intelligence.get(
                "lifecycle",
                {}
            )
        )

        # -----------------------------------------------------
        # AI INSIGHTS
        # -----------------------------------------------------

        print_insights(
            intelligence.get(
                "insights",
                []
            )
        )

        # -----------------------------------------------------
        # COMPLETE
        # -----------------------------------------------------

        print()
        print("=" * 75)
        print("                 ANALYSIS COMPLETE")
        print("=" * 75)
        print()

    except Exception as error:

        print()
        print("=" * 75)
        print("ANALYSIS COULD NOT BE COMPLETED")
        print("=" * 75)

        print()
        print(
            f"Reason: {error}"
        )

        print()
        print(
            "Please send this message if a "
            "technical problem appears."
        )

        print()


if __name__ == "__main__":
    main()