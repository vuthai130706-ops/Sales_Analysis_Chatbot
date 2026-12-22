
import os
import joblib
import numpy as np
import pandas as pd


# ==================================================
# 1. CONFIGURATION
# ==================================================

DATA_FILE = "data/superstore.xls"
MONTHLY_FILE = "data/monthly_sales.csv"
MODEL_FILE = "models/sales_model.pkl"

AS_OF_DATE = pd.Timestamp("2026-12-20")
FIRST_DATA_MONTH = pd.Timestamp("2023-01-01")


# ==================================================
# 2. LOAD SALES DATA
# ==================================================

def load_sales_data():

    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_excel(
        DATA_FILE,
        engine="calamine"
    )

    required_columns = [
        "Order ID",
        "Order Date",
        "Sales",
        "Profit",
        "Quantity",
        "Product Name",
        "Category"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["Order Date"]
    )

    df = df[
        df["Order Date"] <= AS_OF_DATE
    ].copy()

    return df


# ==================================================
# 3. FILTER DATA BY YEAR
# ==================================================

def filter_by_year(df, year=None):

    if year is None or year == "All Years":
        return df.copy()

    return df[
        df["Order Date"].dt.year == int(year)
    ].copy()


# ==================================================
# 4. SALES SUMMARY
# ==================================================

def get_sales_summary(year=None):

    df = load_sales_data()
    df = filter_by_year(df, year)

    total_sales = df["Sales"].sum()

    total_orders = df["Order ID"].nunique()

    total_quantity = df["Quantity"].sum()

    average_sales = (
        df["Sales"].mean()
        if not df.empty else 0
    )

    return {
        "year": year,
        "total_sales": round(float(total_sales), 2),
        "total_orders": int(total_orders),
        "total_quantity": int(total_quantity),
        "average_sales_per_record": round(
            float(average_sales), 2
        )
    }


# ==================================================
# 5. PROFIT SUMMARY
# ==================================================

def get_profit_summary(year=None):

    df = load_sales_data()
    df = filter_by_year(df, year)

    total_profit = df["Profit"].sum()
    total_sales = df["Sales"].sum()

    profit_margin = (
        total_profit / total_sales * 100
        if total_sales != 0 else 0
    )

    profitable_records = len(
        df[df["Profit"] > 0]
    )

    loss_records = len(
        df[df["Profit"] < 0]
    )

    return {
        "year": year,
        "total_profit": round(float(total_profit), 2),
        "total_sales": round(float(total_sales), 2),
        "profit_margin_percent": round(
            float(profit_margin), 2
        ),
        "profitable_records": int(profitable_records),
        "loss_records": int(loss_records)
    }


# ==================================================
# 6. TOP PRODUCTS
# ==================================================

def get_top_products(limit=5, year=None):

    df = load_sales_data()
    df = filter_by_year(df, year)

    limit = max(1, min(int(limit), 20))

    products = df.groupby(
        "Product Name"
    ).agg({
        "Sales": "sum",
        "Profit": "sum",
        "Quantity": "sum"
    }).reset_index()

    products = products.sort_values(
        by="Sales",
        ascending=False
    ).head(limit)

    return products.round(2).to_dict(
        orient="records"
    )


# ==================================================
# 7. CATEGORY ANALYSIS
# ==================================================

def get_category_analysis(year=None):

    df = load_sales_data()
    df = filter_by_year(df, year)

    categories = df.groupby(
        "Category"
    ).agg({
        "Sales": "sum",
        "Profit": "sum",
        "Quantity": "sum"
    }).reset_index()

    categories["Profit_Margin"] = np.where(
        categories["Sales"] != 0,
        categories["Profit"]
        / categories["Sales"] * 100,
        0
    )

    categories = categories.sort_values(
        by="Sales",
        ascending=False
    )

    return categories.round(2).to_dict(
        orient="records"
    )


# ==================================================
# 8. MONTHLY SALES
# ==================================================

def get_monthly_sales(year=None):

    df = load_sales_data()
    df = filter_by_year(df, year)

    if df.empty:
        return []

    df = df.copy()

    df["Month"] = (
        df["Order Date"].dt.to_period("M")
    )

    monthly = df.groupby(
        "Month"
    ).agg({
        "Sales": "sum",
        "Profit": "sum"
    }).reset_index()

    current_month = AS_OF_DATE.to_period("M")

    monthly["Month"] = (
        monthly["Month"].astype(str)
    )

    monthly["Period_Status"] = monthly[
        "Month"
    ].apply(
        lambda month: (
            "Month-to-Date"
            if pd.Period(month, freq="M") == current_month
            else "Completed"
        )
    )

    return monthly.round(2).to_dict(
        orient="records"
    )


# ==================================================
# 9. PREDICT NEXT COMPLETE MONTH SALES
# ==================================================

def predict_next_month_sales():

    if not os.path.exists(MONTHLY_FILE):
        raise FileNotFoundError(
            f"Monthly dataset not found: {MONTHLY_FILE}"
        )

    if not os.path.exists(MODEL_FILE):
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_FILE}"
        )

    monthly_df = pd.read_csv(MONTHLY_FILE)

    if monthly_df.empty:
        raise ValueError(
            "Monthly dataset is empty."
        )

    required_columns = [
        "Month",
        "Sales"
    ]

    for column in required_columns:

        if column not in monthly_df.columns:
            raise ValueError(
                f"Missing column: {column}"
            )

    monthly_df["Month"] = pd.to_datetime(
        monthly_df["Month"],
        errors="coerce"
    )

    monthly_df = monthly_df.dropna(
        subset=["Month"]
    )

    monthly_df["Month"] = (
        monthly_df["Month"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly_df = monthly_df.sort_values(
        "Month"
    ).reset_index(drop=True)

    # Exclude incomplete current month

    current_month_start = (
        AS_OF_DATE.to_period("M").to_timestamp()
    )

    monthly_df = monthly_df[
        monthly_df["Month"] < current_month_start
    ].copy()

    monthly_df = monthly_df.dropna(
        subset=["Sales"]
    )

    if monthly_df.empty:
        raise ValueError(
            "No completed monthly data available."
        )

    # Load trained model

    saved_data = joblib.load(MODEL_FILE)

    if not isinstance(saved_data, dict):
        raise ValueError(
            "Invalid model file format."
        )

    model = saved_data["model"]
    model_name = saved_data["model_name"]
    features = saved_data["features"]

    # Determine next month

    next_month = (
        current_month_start
        + pd.DateOffset(months=1)
    )

    first_month = monthly_df["Month"].min()

    month_number = (
        (next_month.year - first_month.year) * 12
        + (next_month.month - first_month.month)
        + 1
    )

    month_value = next_month.month

    month_sin = np.sin(
        2 * np.pi * month_value / 12
    )

    month_cos = np.cos(
        2 * np.pi * month_value / 12
    )

    # Prepare prediction features

    prediction_data = pd.DataFrame({
        "Month_Number": [month_number],
        "Month_Sin": [month_sin],
        "Month_Cos": [month_cos]
    })

    missing_features = [
        feature for feature in features
        if feature not in prediction_data.columns
    ]

    if missing_features:
        raise ValueError(
            f"Unsupported model features: {missing_features}"
        )

    prediction_input = prediction_data[
        features
    ]

    # Generate forecast

    predicted_sales = model.predict(
        prediction_input
    )[0]

    predicted_sales = max(
        0,
        float(predicted_sales)
    )

    return {
        "prediction_month": next_month.strftime("%Y-%m"),
        "predicted_sales": round(predicted_sales, 2),
        "model_name": model_name,
        "training_months": len(monthly_df),
        "last_training_month": (
            monthly_df["Month"].max().strftime("%Y-%m")
        ),
        "analysis_cutoff_date": (
            AS_OF_DATE.strftime("%Y-%m-%d")
        ),
        "excluded_partial_month": (
            current_month_start.strftime("%Y-%m")
        ),
        "forecast_type": "Future monthly sales forecast"
    }


# ==================================================
# 10. TEST ALL BUSINESS FUNCTIONS
# ==================================================

if __name__ == "__main__":

    print("=" * 60)
    print("BUSINESS FUNCTIONS TEST")
    print("=" * 60)

    print("\n1. SALES SUMMARY")
    print(get_sales_summary())

    print("\n2. PROFIT SUMMARY")
    print(get_profit_summary())

    print("\n3. TOP 5 PRODUCTS")
    for product in get_top_products(5):
        print(product)

    print("\n4. CATEGORY ANALYSIS")
    for category in get_category_analysis():
        print(category)

    print("\n5. MONTHLY SALES")
    for month in get_monthly_sales():
        print(month)

    print("\n6. NEXT MONTH SALES FORECAST")
    print(predict_next_month_sales())

    print("\n7. YEAR FILTER TEST")
    print(get_sales_summary(2026))
    print(get_profit_summary(2026))
    print(get_top_products(5, 2026))
    print(get_category_analysis(2026))

    print("\n" + "=" * 60)
    print("ALL BUSINESS FUNCTIONS TESTED!")
    print("=" * 60)
