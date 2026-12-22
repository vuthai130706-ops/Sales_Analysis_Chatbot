
import os
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

DATA_FILE = "data/superstore.xls"
MONTHLY_FILE = "data/monthly_sales.csv"
MODEL_FILE = "models/sales_model.pkl"

AS_OF_DATE = pd.Timestamp("2026-12-20")
FIRST_DATA_MONTH = pd.Timestamp("2023-01-01")

SUPPORTED_YEARS = (2023, 2024, 2025, 2026)


# ============================================================
# DATA LOADING AND VALIDATION
# ============================================================

def _validate_reporting_year(year):
    """
    Validate reporting year.

    Accepted values:
    - None: All available years
    - 'All Years': All available years
    - 2023, 2024, 2025, 2026
    - Corresponding integer strings
    """

    if year is None:
        return None

    if isinstance(year, str) and year.strip().lower() == "all years":
        return None

    if isinstance(year, bool):
        raise ValueError("Invalid year. Please select a year from 2023 to 2026.")

    try:
        numeric_year = int(year)
    except (TypeError, ValueError):
        raise ValueError(
            "Invalid year. Please select a year from 2023 to 2026."
        )

    # Prevent silently converting decimal values such as 2024.9 to 2024.
    try:
        if float(year) != numeric_year:
            raise ValueError(
                "Invalid year. Please select a whole year from 2023 to 2026."
            )
    except (TypeError, ValueError):
        raise ValueError(
            "Invalid year. Please select a year from 2023 to 2026."
        )

    if numeric_year not in SUPPORTED_YEARS:
        raise ValueError(
            f"Unsupported year: {numeric_year}. "
            f"Available years: {SUPPORTED_YEARS}."
        )

    return numeric_year


@lru_cache(maxsize=1)
def _load_sales_data_cached():
    """
    Load and clean the sales dataset.

    The internal cached DataFrame is not returned directly
    to other business functions.
    """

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
        column
        for column in required_columns
        if column not in df.columns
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

    # Exclude records after the analysis cutoff date.
    df = df[
        df["Order Date"] <= AS_OF_DATE
    ].copy()

    return df


def load_sales_data():
    """
    Return a copy of the cached sales dataset.

    This prevents external functions from modifying
    the internal cached DataFrame.
    """

    return _load_sales_data_cached().copy()


def clear_sales_data_cache():
    """
    Clear cached sales data.

    Useful when the Excel dataset has been updated
    during the current Python session.
    """

    _load_sales_data_cached.cache_clear()


def filter_by_year(df, year=None):
    """
    Filter sales records by reporting year.
    """

    validated_year = _validate_reporting_year(year)

    if validated_year is None:
        return df.copy()

    return df[
        df["Order Date"].dt.year == validated_year
    ].copy()


# ============================================================
# SALES SUMMARY
# ============================================================

def get_sales_summary(year=None):
    """
    Calculate sales performance indicators.
    """

    df = load_sales_data()
    df = filter_by_year(df, year)

    total_sales = df["Sales"].sum()
    total_orders = df["Order ID"].nunique()
    total_quantity = df["Quantity"].sum()

    average_sales = (
        df["Sales"].mean()
        if not df.empty
        else 0
    )

    return {
        "year": _validate_reporting_year(year),
        "total_sales": round(float(total_sales), 2),
        "total_orders": int(total_orders),
        "total_quantity": int(total_quantity),
        "average_sales_per_record": round(
            float(average_sales), 2
        )
    }


# ============================================================
# PROFIT SUMMARY
# ============================================================

def get_profit_summary(year=None):
    """
    Calculate profit performance indicators.

    Profit records are classified into:
    - Profitable records
    - Loss-making records
    - Zero-profit records
    """

    df = load_sales_data()
    df = filter_by_year(df, year)

    total_profit = df["Profit"].sum()
    total_sales = df["Sales"].sum()

    profit_margin = (
        total_profit / total_sales * 100
        if total_sales != 0
        else 0
    )

    profitable_records = len(
        df[df["Profit"] > 0]
    )

    loss_records = len(
        df[df["Profit"] < 0]
    )

    zero_profit_records = len(
        df[df["Profit"] == 0]
    )

    return {
        "year": _validate_reporting_year(year),
        "total_profit": round(float(total_profit), 2),
        "total_sales": round(float(total_sales), 2),
        "profit_margin_percent": round(
            float(profit_margin), 2
        ),
        "profitable_records": int(profitable_records),
        "loss_records": int(loss_records),
        "zero_profit_records": int(zero_profit_records)
    }


# ============================================================
# TOP PRODUCTS ANALYSIS
# ============================================================

def get_top_products(limit=5, year=None):
    """
    Retrieve top-performing products ranked by sales.
    """

    df = load_sales_data()
    df = filter_by_year(df, year)

    limit = max(
        1,
        min(int(limit), 20)
    )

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


# ============================================================
# CATEGORY ANALYSIS
# ============================================================

def get_category_analysis(year=None):
    """
    Analyse sales and profitability by product category.
    """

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
        categories["Profit"] /
        categories["Sales"] * 100,
        0
    )

    categories = categories.sort_values(
        by="Sales",
        ascending=False
    )

    return categories.round(2).to_dict(
        orient="records"
    )


# ============================================================
# MONTHLY SALES ANALYSIS
# ============================================================

def get_monthly_sales(year=None):
    """
    Calculate monthly sales and profit.

    The current month is classified as Month-to-Date.
    Previous months are classified as Completed.
    """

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

    monthly["Period_Status"] = monthly["Month"].apply(
        lambda month: (
            "Month-to-Date"
            if pd.Period(month, freq="M") == current_month
            else "Completed"
        )
    )

    return monthly.round(2).to_dict(
        orient="records"
    )


# ============================================================
# SALES FORECAST
# ============================================================

def predict_next_month_sales():
    """
    Predict next month's sales using the trained model.

    Only completed monthly observations are used.
    The current partial month is excluded.
    """

    if not os.path.exists(MONTHLY_FILE):
        raise FileNotFoundError(
            f"Monthly dataset not found: {MONTHLY_FILE}"
        )

    if not os.path.exists(MODEL_FILE):
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_FILE}"
        )

    monthly_df = pd.read_csv(
        MONTHLY_FILE
    )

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

    current_month_start = (
        AS_OF_DATE.to_period("M").to_timestamp()
    )

    # Exclude the current incomplete month.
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

    saved_data = joblib.load(
        MODEL_FILE
    )

    if not isinstance(saved_data, dict):
        raise ValueError(
            "Invalid model file format."
        )

    required_model_keys = [
        "model",
        "model_name",
        "features"
    ]

    missing_model_keys = [
        key
        for key in required_model_keys
        if key not in saved_data
    ]

    if missing_model_keys:
        raise ValueError(
            f"Missing model information: {missing_model_keys}"
        )

    model = saved_data["model"]
    model_name = saved_data["model_name"]
    features = saved_data["features"]

    next_month = (
        current_month_start +
        pd.DateOffset(months=1)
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

    prediction_data = pd.DataFrame({
        "Month_Number": [month_number],
        "Month_Sin": [month_sin],
        "Month_Cos": [month_cos]
    })

    missing_features = [
        feature
        for feature in features
        if feature not in prediction_data.columns
    ]

    if missing_features:
        raise ValueError(
            f"Unsupported model features: {missing_features}"
        )

    prediction_input = prediction_data[
        features
    ]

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
            monthly_df["Month"]
            .max()
            .strftime("%Y-%m")
        ),
        "analysis_cutoff_date": (
            AS_OF_DATE.strftime("%Y-%m-%d")
        ),
        "excluded_partial_month": (
            current_month_start.strftime("%Y-%m")
        ),
        "forecast_type": "Future monthly sales forecast"
    }


# ============================================================
# YEAR-OVER-YEAR COMPARISON
# ============================================================

def compare_sales_years(year_1, year_2):
    """
    Compare sales and profitability between two years.

    Includes:
    - Sales difference and growth rate
    - Profit difference and growth rate
    - Profit margin difference
    - Order difference
    - Quantity difference
    """

    year_1 = _validate_reporting_year(year_1)
    year_2 = _validate_reporting_year(year_2)

    if year_1 is None or year_2 is None:
        raise ValueError(
            "Please provide two valid reporting years."
        )

    if year_1 == year_2:
        raise ValueError(
            "Please select two different years."
        )

    sales_data_1 = get_sales_summary(
        year=year_1
    )

    sales_data_2 = get_sales_summary(
        year=year_2
    )

    profit_data_1 = get_profit_summary(
        year=year_1
    )

    profit_data_2 = get_profit_summary(
        year=year_2
    )

    sales_1 = float(
        sales_data_1["total_sales"]
    )

    sales_2 = float(
        sales_data_2["total_sales"]
    )

    sales_difference = (
        sales_2 - sales_1
    )

    sales_growth_rate = (
        sales_difference / sales_1 * 100
        if sales_1 != 0
        else None
    )

    profit_1 = float(
        profit_data_1["total_profit"]
    )

    profit_2 = float(
        profit_data_2["total_profit"]
    )

    profit_difference = (
        profit_2 - profit_1
    )

    profit_growth_rate = (
        profit_difference / profit_1 * 100
        if profit_1 != 0
        else None
    )

    margin_1 = float(
        profit_data_1["profit_margin_percent"]
    )

    margin_2 = float(
        profit_data_2["profit_margin_percent"]
    )

    margin_difference = (
        margin_2 - margin_1
    )

    return {
        "year_1": year_1,
        "year_2": year_2,

        "sales_year_1": round(sales_1, 2),
        "sales_year_2": round(sales_2, 2),
        "sales_difference": round(
            sales_difference, 2
        ),
        "sales_growth_rate_percent": (
            round(sales_growth_rate, 2)
            if sales_growth_rate is not None
            else None
        ),

        "profit_year_1": round(profit_1, 2),
        "profit_year_2": round(profit_2, 2),
        "profit_difference": round(
            profit_difference, 2
        ),
        "profit_growth_rate_percent": (
            round(profit_growth_rate, 2)
            if profit_growth_rate is not None
            else None
        ),

        "profit_margin_year_1": round(
            margin_1, 2
        ),
        "profit_margin_year_2": round(
            margin_2, 2
        ),
        "profit_margin_difference": round(
            margin_difference, 2
        ),

        "orders_difference": (
            int(sales_data_2["total_orders"])
            - int(sales_data_1["total_orders"])
        ),

        "quantity_difference": (
            int(sales_data_2["total_quantity"])
            - int(sales_data_1["total_quantity"])
        )
    }


# ============================================================
# BUSINESS FUNCTIONS TEST
# ============================================================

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

    print("\n8. YEAR COMPARISON: 2024 VS 2025")
    print(compare_sales_years(2024, 2025))

    print("\n" + "=" * 60)
    print("ALL BUSINESS FUNCTIONS TESTED!")
    print("=" * 60)
