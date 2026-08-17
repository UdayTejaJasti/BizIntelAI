import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# BIZINTEL AI
# Synthetic Company Data Generator
# ============================================================

# Reproducibility
np.random.seed(42)

# ------------------------------------------------------------
# 1. COMPANY CONFIGURATION
# ------------------------------------------------------------

COMPANY_NAME = "NovaMart Pvt Ltd"

START_DATE = "2023-01-01"
END_DATE = "2025-12-31"

OUTPUT_DIR = Path("data/sample")
OUTPUT_FILE = OUTPUT_DIR / "novamart_company_data.xlsx"

# Number of synthetic records
NUM_CUSTOMERS = 5000
NUM_TRANSACTIONS = 30000

# ------------------------------------------------------------
# 2. MASTER DATA
# ------------------------------------------------------------

products = pd.DataFrame({
    "Product_ID": [
        "P001", "P002", "P003", "P004", "P005",
        "P006", "P007", "P008", "P009", "P010"
    ],
    "Product_Name": [
        "Alpha Phone",
        "Beta Laptop",
        "Gamma Tablet",
        "Delta Headphones",
        "Epsilon Watch",
        "Zeta Camera",
        "Eta Speaker",
        "Theta Monitor",
        "Iota Keyboard",
        "Kappa Mouse"
    ],
    "Category": [
        "Mobile",
        "Laptop",
        "Tablet",
        "Audio",
        "Wearable",
        "Camera",
        "Audio",
        "Monitor",
        "Accessories",
        "Accessories"
    ],
    "Base_Price": [
        25000,
        65000,
        30000,
        3500,
        7000,
        28000,
        5000,
        18000,
        2500,
        1200
    ],
    "Unit_Cost": [
        19000,
        50000,
        23000,
        2200,
        4300,
        21000,
        3100,
        13500,
        1500,
        700
    ]
})

regions = [
    "North",
    "South",
    "East",
    "West",
    "Central"
]

channels = [
    "Online",
    "Retail",
    "Distributor"
]

# ------------------------------------------------------------
# 3. CUSTOMER DATA
# ------------------------------------------------------------

customer_ids = [
    f"C{i:05d}"
    for i in range(1, NUM_CUSTOMERS + 1)
]

customer_regions = np.random.choice(
    regions,
    size=NUM_CUSTOMERS,
    p=[0.20, 0.25, 0.15, 0.25, 0.15]
)

customer_segments = np.random.choice(
    ["Premium", "Standard", "Budget"],
    size=NUM_CUSTOMERS,
    p=[0.20, 0.55, 0.25]
)

customers = pd.DataFrame({
    "Customer_ID": customer_ids,
    "Region": customer_regions,
    "Customer_Segment": customer_segments
})

# ------------------------------------------------------------
# 4. TRANSACTION DATES
# ------------------------------------------------------------

dates = pd.date_range(
    start=START_DATE,
    end=END_DATE,
    freq="D"
)

transaction_dates = np.random.choice(
    dates,
    size=NUM_TRANSACTIONS
)

# ------------------------------------------------------------
# 5. CREATE TRANSACTIONS
# ------------------------------------------------------------

transaction_customer = np.random.choice(
    customer_ids,
    size=NUM_TRANSACTIONS
)

transaction_product = np.random.choice(
    products["Product_ID"],
    size=NUM_TRANSACTIONS,
    p=[
        0.16,
        0.10,
        0.11,
        0.12,
        0.10,
        0.07,
        0.09,
        0.08,
        0.09,
        0.08
    ]
)

transaction_channel = np.random.choice(
    channels,
    size=NUM_TRANSACTIONS,
    p=[0.50, 0.35, 0.15]
)

transactions = pd.DataFrame({
    "Transaction_ID": [
        f"T{i:07d}"
        for i in range(1, NUM_TRANSACTIONS + 1)
    ],
    "Date": pd.to_datetime(transaction_dates),
    "Customer_ID": transaction_customer,
    "Product_ID": transaction_product,
    "Channel": transaction_channel
})

# ------------------------------------------------------------
# 6. MERGE CUSTOMER INFORMATION
# ------------------------------------------------------------

transactions = transactions.merge(
    customers,
    on="Customer_ID",
    how="left"
)

# ------------------------------------------------------------
# 7. MERGE PRODUCT INFORMATION
# ------------------------------------------------------------

transactions = transactions.merge(
    products,
    on="Product_ID",
    how="left"
)

# ------------------------------------------------------------
# 8. BUSINESS BEHAVIOR
# ------------------------------------------------------------

# Extract time information
transactions["Year"] = transactions["Date"].dt.year
transactions["Month"] = transactions["Date"].dt.month

# Long-term company growth
transactions["Growth_Factor"] = (
    1
    + (transactions["Year"] - 2023) * 0.08
)

# Seasonal demand
seasonality = {
    1: 0.90,
    2: 0.92,
    3: 0.98,
    4: 1.00,
    5: 1.03,
    6: 1.05,
    7: 1.02,
    8: 1.04,
    9: 1.08,
    10: 1.15,
    11: 1.25,
    12: 1.35
}

transactions["Seasonality"] = transactions["Month"].map(
    seasonality
)

# ------------------------------------------------------------
# 9. PRODUCT-SPECIFIC BEHAVIOR
# ------------------------------------------------------------

# Product P003 and P006 gradually weaken.
# Product P002 and P005 become stronger.

transactions["Product_Trend"] = 1.0

transactions.loc[
    (transactions["Product_ID"] == "P003") &
    (transactions["Year"] == 2025),
    "Product_Trend"
] = 0.82

transactions.loc[
    (transactions["Product_ID"] == "P006") &
    (transactions["Year"] == 2025),
    "Product_Trend"
] = 0.78

transactions.loc[
    (transactions["Product_ID"] == "P002") &
    (transactions["Year"] >= 2024),
    "Product_Trend"
] = 1.15

transactions.loc[
    (transactions["Product_ID"] == "P005") &
    (transactions["Year"] >= 2024),
    "Product_Trend"
] = 1.12

# ------------------------------------------------------------
# 10. REGIONAL BEHAVIOR
# ------------------------------------------------------------

regional_factor = {
    "North": 1.05,
    "South": 1.15,
    "East": 0.90,
    "West": 1.20,
    "Central": 0.95
}

transactions["Regional_Factor"] = transactions["Region"].map(
    regional_factor
)

# ------------------------------------------------------------
# 11. QUANTITY
# ------------------------------------------------------------

base_quantity = np.random.poisson(
    lam=3,
    size=NUM_TRANSACTIONS
) + 1

transactions["Quantity"] = (
    base_quantity
    * transactions["Growth_Factor"]
    * transactions["Seasonality"]
    * transactions["Product_Trend"]
    * transactions["Regional_Factor"]
)

transactions["Quantity"] = (
    transactions["Quantity"]
    .round()
    .clip(lower=1)
    .astype(int)
)

# ------------------------------------------------------------
# 12. DISCOUNT
# ------------------------------------------------------------

transactions["Discount_Rate"] = np.random.uniform(
    0.00,
    0.15,
    NUM_TRANSACTIONS
)

# Higher discounts during November/December
transactions.loc[
    transactions["Month"].isin([11, 12]),
    "Discount_Rate"
] += 0.03

transactions["Discount_Rate"] = transactions[
    "Discount_Rate"
].clip(0, 0.25)

# ------------------------------------------------------------
# 13. SELLING PRICE
# ------------------------------------------------------------

transactions["Selling_Price"] = (
    transactions["Base_Price"]
    * (1 - transactions["Discount_Rate"])
)

# ------------------------------------------------------------
# 14. REVENUE
# ------------------------------------------------------------

transactions["Revenue"] = (
    transactions["Quantity"]
    * transactions["Selling_Price"]
)

# ------------------------------------------------------------
# 15. COGS
# ------------------------------------------------------------

# Raw material inflation
cost_inflation = (
    1
    + (transactions["Year"] - 2023) * 0.05
)

transactions["Unit_Cost_Adjusted"] = (
    transactions["Unit_Cost"]
    * cost_inflation
)

transactions["COGS"] = (
    transactions["Quantity"]
    * transactions["Unit_Cost_Adjusted"]
)

# ------------------------------------------------------------
# 16. LOGISTICS COST
# ------------------------------------------------------------

transactions["Logistics_Cost"] = (
    transactions["Revenue"] * np.random.uniform(
        0.025,
        0.055,
        NUM_TRANSACTIONS
    )
)

# ------------------------------------------------------------
# 17. OPERATING COST
# ------------------------------------------------------------

transactions["Operating_Cost"] = (
    transactions["Revenue"]
    * np.random.uniform(
        0.08,
        0.14,
        NUM_TRANSACTIONS
    )
)

# ------------------------------------------------------------
# 18. MARKETING COST
# ------------------------------------------------------------

transactions["Marketing_Cost"] = (
    transactions["Revenue"]
    * np.random.uniform(
        0.04,
        0.10,
        NUM_TRANSACTIONS
    )
)

# ------------------------------------------------------------
# 19. RETURNS
# ------------------------------------------------------------

transactions["Return_Rate"] = np.random.uniform(
    0.00,
    0.06,
    NUM_TRANSACTIONS
)

transactions["Returns"] = (
    transactions["Quantity"]
    * transactions["Return_Rate"]
).round().astype(int)

# ------------------------------------------------------------
# 20. NET SALES
# ------------------------------------------------------------

transactions["Net_Revenue"] = (
    transactions["Revenue"]
    - (
        transactions["Returns"]
        * transactions["Selling_Price"]
    )
)

# ------------------------------------------------------------
# 21. GROSS PROFIT
# ------------------------------------------------------------

transactions["Gross_Profit"] = (
    transactions["Net_Revenue"]
    - transactions["COGS"]
)

# ------------------------------------------------------------
# 22. OPERATING PROFIT
# ------------------------------------------------------------

transactions["Operating_Profit"] = (
    transactions["Gross_Profit"]
    - transactions["Operating_Cost"]
    - transactions["Logistics_Cost"]
    - transactions["Marketing_Cost"]
)

# ------------------------------------------------------------
# 23. CUSTOMER COUNT INDICATOR
# ------------------------------------------------------------

transactions["Customer_Count"] = 1

# ------------------------------------------------------------
# 24. INVENTORY DATA
# ------------------------------------------------------------

monthly_dates = pd.date_range(
    start=START_DATE,
    end=END_DATE,
    freq="MS"
)

inventory_rows = []

for date in monthly_dates:

    for _, product in products.iterrows():

        demand = np.random.randint(
            500,
            2500
        )

        inventory = np.random.randint(
            int(demand * 0.6),
            int(demand * 1.8)
        )

        inventory_rows.append({
            "Month": date,
            "Product_ID": product["Product_ID"],
            "Product_Name": product["Product_Name"],
            "Category": product["Category"],
            "Demand_Units": demand,
            "Inventory_Units": inventory,
            "Unit_Cost": product["Unit_Cost"],
            "Inventory_Value": (
                inventory * product["Unit_Cost"]
            ),
            "Stockout": int(
                inventory < demand * 0.75
            )
        })

inventory = pd.DataFrame(inventory_rows)

# ------------------------------------------------------------
# 25. MONTHLY BUSINESS SUMMARY
# ------------------------------------------------------------

monthly_sales = (
    transactions
    .groupby(
        transactions["Date"].dt.to_period("M")
    )
    .agg(
        Revenue=("Revenue", "sum"),
        Net_Revenue=("Net_Revenue", "sum"),
        COGS=("COGS", "sum"),
        Gross_Profit=("Gross_Profit", "sum"),
        Operating_Cost=("Operating_Cost", "sum"),
        Logistics_Cost=("Logistics_Cost", "sum"),
        Marketing_Cost=("Marketing_Cost", "sum"),
        Operating_Profit=("Operating_Profit", "sum"),
        Units_Sold=("Quantity", "sum"),
        Orders=("Transaction_ID", "count"),
        Customers=("Customer_ID", "nunique"),
        Returns=("Returns", "sum")
    )
    .reset_index()
)

monthly_sales["Month"] = (
    monthly_sales["Date"]
    .dt.to_timestamp()
)

monthly_sales.drop(
    columns=["Date"],
    inplace=True
)

# ------------------------------------------------------------
# 26. MONTHLY INVENTORY SUMMARY
# ------------------------------------------------------------

monthly_inventory = (
    inventory
    .groupby("Month")
    .agg(
        Inventory_Value=("Inventory_Value", "sum"),
        Inventory_Units=("Inventory_Units", "sum"),
        Demand_Units=("Demand_Units", "sum"),
        Stockouts=("Stockout", "sum")
    )
    .reset_index()
)

monthly_summary = monthly_sales.merge(
    monthly_inventory,
    on="Month",
    how="left"
)

# ------------------------------------------------------------
# 27. MONTHLY KPIs
# ------------------------------------------------------------

monthly_summary["Gross_Margin"] = (
    monthly_summary["Gross_Profit"]
    / monthly_summary["Net_Revenue"]
    * 100
)

monthly_summary["Operating_Margin"] = (
    monthly_summary["Operating_Profit"]
    / monthly_summary["Net_Revenue"]
    * 100
)

monthly_summary["Average_Order_Value"] = (
    monthly_summary["Net_Revenue"]
    / monthly_summary["Orders"]
)

monthly_summary["Revenue_Growth"] = (
    monthly_summary["Net_Revenue"]
    .pct_change()
    * 100
)

monthly_summary["Profit_Growth"] = (
    monthly_summary["Operating_Profit"]
    .pct_change()
    * 100
)

# ------------------------------------------------------------
# 28. PRODUCT PERFORMANCE
# ------------------------------------------------------------

product_performance = (
    transactions
    .groupby(
        [
            "Product_ID",
            "Product_Name",
            "Category"
        ]
    )
    .agg(
        Revenue=("Net_Revenue", "sum"),
        COGS=("COGS", "sum"),
        Units_Sold=("Quantity", "sum"),
        Orders=("Transaction_ID", "count"),
        Returns=("Returns", "sum")
    )
    .reset_index()
)

product_performance["Gross_Profit"] = (
    product_performance["Revenue"]
    - product_performance["COGS"]
)

product_performance["Gross_Margin"] = (
    product_performance["Gross_Profit"]
    / product_performance["Revenue"]
    * 100
)

# ------------------------------------------------------------
# 29. REGIONAL PERFORMANCE
# ------------------------------------------------------------

regional_performance = (
    transactions
    .groupby("Region")
    .agg(
        Revenue=("Net_Revenue", "sum"),
        COGS=("COGS", "sum"),
        Units_Sold=("Quantity", "sum"),
        Orders=("Transaction_ID", "count"),
        Customers=("Customer_ID", "nunique")
    )
    .reset_index()
)

regional_performance["Gross_Profit"] = (
    regional_performance["Revenue"]
    - regional_performance["COGS"]
)

regional_performance["Gross_Margin"] = (
    regional_performance["Gross_Profit"]
    / regional_performance["Revenue"]
    * 100
)

# ------------------------------------------------------------
# 30. CUSTOMER PERFORMANCE
# ------------------------------------------------------------

customer_performance = (
    transactions
    .groupby("Customer_ID")
    .agg(
        Revenue=("Net_Revenue", "sum"),
        Orders=("Transaction_ID", "count"),
        Units=("Quantity", "sum"),
        Returns=("Returns", "sum")
    )
    .reset_index()
)

customer_performance["Average_Order_Value"] = (
    customer_performance["Revenue"]
    / customer_performance["Orders"]
)

# Customer segments
customer_performance = customer_performance.merge(
    customers,
    on="Customer_ID",
    how="left"
)

# ------------------------------------------------------------
# 31. COMPANY INFORMATION
# ------------------------------------------------------------

company_info = pd.DataFrame({
    "Company_Name": [COMPANY_NAME],
    "Start_Date": [START_DATE],
    "End_Date": [END_DATE],
    "Customers": [NUM_CUSTOMERS],
    "Transactions": [NUM_TRANSACTIONS],
    "Products": [len(products)],
    "Regions": [len(regions)]
})

# ------------------------------------------------------------
# 32. CREATE OUTPUT DIRECTORY
# ------------------------------------------------------------

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# ------------------------------------------------------------
# 33. WRITE EVERYTHING TO EXCEL
# ------------------------------------------------------------

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    company_info.to_excel(
        writer,
        sheet_name="Company_Info",
        index=False
    )

    transactions.to_excel(
        writer,
        sheet_name="Transactions",
        index=False
    )

    monthly_summary.to_excel(
        writer,
        sheet_name="Monthly_Summary",
        index=False
    )

    products.to_excel(
        writer,
        sheet_name="Products",
        index=False
    )

    customers.to_excel(
        writer,
        sheet_name="Customers",
        index=False
    )

    inventory.to_excel(
        writer,
        sheet_name="Inventory",
        index=False
    )

    product_performance.to_excel(
        writer,
        sheet_name="Product_Performance",
        index=False
    )

    regional_performance.to_excel(
        writer,
        sheet_name="Regional_Performance",
        index=False
    )

    customer_performance.to_excel(
        writer,
        sheet_name="Customer_Performance",
        index=False
    )

# ------------------------------------------------------------
# 34. CONSOLE SUMMARY
# ------------------------------------------------------------

print("=" * 60)
print("BIZINTEL AI - SYNTHETIC COMPANY DATA GENERATED")
print("=" * 60)

print(f"Company       : {COMPANY_NAME}")
print(f"Customers     : {NUM_CUSTOMERS:,}")
print(f"Transactions  : {NUM_TRANSACTIONS:,}")
print(f"Products      : {len(products)}")
print(f"Regions       : {len(regions)}")
print(f"Period        : {START_DATE} → {END_DATE}")
print()
print(f"Excel file    : {OUTPUT_FILE}")
print()
print("Sheets created:")
print("  1. Company_Info")
print("  2. Transactions")
print("  3. Monthly_Summary")
print("  4. Products")
print("  5. Customers")
print("  6. Inventory")
print("  7. Product_Performance")
print("  8. Regional_Performance")
print("  9. Customer_Performance")
print("=" * 60)