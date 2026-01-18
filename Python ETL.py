import json
import pandas as pd
import os

# Create output folder
os.makedirs("output", exist_ok=True)

# =====================
# 1. EXTRACT
# =====================
with open("sales.json", "r") as f:
    sales_raw = json.load(f)

with open("forecast.json", "r") as f:
    forecast_raw = json.load(f)

sales_df = pd.json_normalize(sales_raw)
forecast_df = pd.json_normalize(forecast_raw)

# =====================
# 2. TRANSFORM - SALES
# =====================
sales_df.fillna("Unknown", inplace=True)

sales_df["OrderDate"] = pd.to_datetime(sales_df["OrderDate"])
sales_df["Quantity"] = pd.to_numeric(sales_df["Quantity"])
sales_df["Net Price"] = pd.to_numeric(sales_df["Net Price"])

sales_df["SalesAmount"] = sales_df["Quantity"] * sales_df["Net Price"]

for col in sales_df.select_dtypes(include="object"):
    sales_df[col] = sales_df[col].str.strip()

sales_df.drop_duplicates(inplace=True)

# =====================
# 3. TRANSFORM - FORECAST
# =====================
forecast_df["Forecast"] = pd.to_numeric(forecast_df["Forecast"])
forecast_df["Year"] = forecast_df["Year"].astype(int)

forecast_df.dropna(subset=["CountryRegion", "Brand"], inplace=True)

for col in ["CountryRegion", "Brand"]:
    forecast_df[col] = forecast_df[col].str.strip()

# =====================
# 4. CREATE DIMENSIONS
# =====================
dim_date = sales_df[["OrderDate"]].drop_duplicates()
dim_date["Year"] = dim_date["OrderDate"].dt.year
dim_date["Month"] = sales_df["OrderDate"].dt.month

dim_product = sales_df[[
    "ProductKey",
    "Product Name",
    "Brand",
    "Category",
    "Subcategory"
]].drop_duplicates()

dim_customer = sales_df[[
    "CustomerKey",
    "Customer Code",
    "City",
    "State",
    "CountryRegion",
    "Continent"
]].drop_duplicates()

# =====================
# 5. FACT TABLES
# =====================
fact_sales = sales_df[[
    "OrderDate",
    "ProductKey",
    "CustomerKey",
    "SalesAmount"
]]

fact_forecast = forecast_df[[
    "Year",
    "CountryRegion",
    "Brand",
    "Forecast"
]]

# =====================
# 6. LOAD (CSV OUTPUT)
# =====================
fact_sales.to_csv("output/fact_sales.csv", index=False)
fact_forecast.to_csv("output/fact_forecast.csv", index=False)
dim_date.to_csv("output/dim_date.csv", index=False)
dim_product.to_csv("output/dim_product.csv", index=False)
dim_customer.to_csv("output/dim_customer.csv", index=False)

print("ETL Process Completed Successfully ✅")
