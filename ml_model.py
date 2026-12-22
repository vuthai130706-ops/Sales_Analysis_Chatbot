
import os
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# ==================================================
# 1. LOAD DATASET
# ==================================================

print("=" * 65)
print("SALES PREDICTION - MODEL COMPARISON")
print("=" * 65)

df = pd.read_csv("data/monthly_sales.csv")

# Sort data by month
df["Month"] = pd.to_datetime(df["Month"])

df = df.sort_values("Month").reset_index(drop=True)

# Check dataset
if len(df) < 24:
    raise ValueError("Not enough monthly data for model training.")

if df["Sales"].isnull().any():
    raise ValueError("Sales column contains missing values.")

print("\nDATASET INFORMATION")
print("-" * 65)

print("Total months:", len(df))
print("First month:", df["Month"].min().strftime("%Y-%m"))
print("Last month:", df["Month"].max().strftime("%Y-%m"))


# ==================================================
# 2. FEATURE ENGINEERING
# ==================================================

# Create numerical time feature
df["Month_Number"] = np.arange(1, len(df) + 1)

# Extract month of the year
month_of_year = df["Month"].dt.month

# Create seasonal features
df["Month_Sin"] = np.sin(
    2 * np.pi * month_of_year / 12
)

df["Month_Cos"] = np.cos(
    2 * np.pi * month_of_year / 12
)

# Model 1: Time trend only
X_model1 = df[["Month_Number"]]

# Model 2: Time trend + seasonality
X_model2 = df[
    ["Month_Number", "Month_Sin", "Month_Cos"]
]

# Target variable
y = df["Sales"]

print("\nFEATURE ENGINEERING COMPLETED")
print("-" * 65)

print("Model 1 features:", X_model1.columns.tolist())
print("Model 2 features:", X_model2.columns.tolist())


# ==================================================
# 3. SPLIT TRAINING AND TESTING DATA
# ==================================================

# Keep chronological order
split_index = int(len(df) * 0.8)

X1_train = X_model1.iloc[:split_index]
X1_test = X_model1.iloc[split_index:]

X2_train = X_model2.iloc[:split_index]
X2_test = X_model2.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

print("\nDATA SPLITTING")
print("-" * 65)

print("Training samples:", len(y_train))
print("Testing samples:", len(y_test))

print(
    "Training period:",
    df["Month"].iloc[0].strftime("%Y-%m"),
    "to",
    df["Month"].iloc[split_index - 1].strftime("%Y-%m")
)

print(
    "Testing period:",
    df["Month"].iloc[split_index].strftime("%Y-%m"),
    "to",
    df["Month"].iloc[-1].strftime("%Y-%m")
)


# ==================================================
# 4. TRAIN MODEL 1
# ==================================================

model1 = LinearRegression()

model1.fit(X1_train, y_train)

pred1 = model1.predict(X1_test)

print("\nMODEL 1 TRAINING COMPLETED")


# ==================================================
# 5. TRAIN MODEL 2
# ==================================================

model2 = LinearRegression()

model2.fit(X2_train, y_train)

pred2 = model2.predict(X2_test)

print("MODEL 2 TRAINING COMPLETED")


# ==================================================
# 6. EVALUATE MODELS
# ==================================================

def evaluate_model(actual, predicted):

    mae = mean_absolute_error(actual, predicted)

    mse = mean_squared_error(actual, predicted)

    rmse = np.sqrt(mse)

    r2 = r2_score(actual, predicted)

    return {
        "MAE": mae,
        "MSE": mse,
        "RMSE": rmse,
        "R2": r2
    }


results1 = evaluate_model(y_test, pred1)

results2 = evaluate_model(y_test, pred2)


# ==================================================
# 7. DISPLAY MODEL COMPARISON
# ==================================================

comparison = pd.DataFrame(
    [results1, results2],
    index=["Model 1 - Basic", "Model 2 - Seasonal"]
)

print("\nMODEL COMPARISON")
print("-" * 65)

print(comparison.round(4).to_string())


# ==================================================
# 8. SELECT BEST MODEL
# ==================================================

# Select the model with lower MAE.
# RMSE is used as a tie-breaker.

if results2["MAE"] < results1["MAE"]:
    best_model = model2
    best_model_name = "Model 2 - Seasonal"
    best_features = X_model2.columns.tolist()

elif results1["MAE"] < results2["MAE"]:
    best_model = model1
    best_model_name = "Model 1 - Basic"
    best_features = X_model1.columns.tolist()

else:
    if results2["RMSE"] < results1["RMSE"]:
        best_model = model2
        best_model_name = "Model 2 - Seasonal"
        best_features = X_model2.columns.tolist()
    else:
        best_model = model1
        best_model_name = "Model 1 - Basic"
        best_features = X_model1.columns.tolist()


print("\nBEST MODEL")
print("-" * 65)

print("Selected model:", best_model_name)

print("Selected features:", best_features)


# ==================================================
# 9. PREDICT DECEMBER 2026
# ==================================================

next_month_number = len(df) + 1

next_month_date = df["Month"].max() + pd.DateOffset(months=1)

next_month_value = next_month_date.month

next_month_sin = np.sin(
    2 * np.pi * next_month_value / 12
)

next_month_cos = np.cos(
    2 * np.pi * next_month_value / 12
)

# Prepare prediction input
next_month_data = pd.DataFrame({
    "Month_Number": [next_month_number],
    "Month_Sin": [next_month_sin],
    "Month_Cos": [next_month_cos]
})

# Use selected model features
prediction_input = next_month_data[best_features]

predicted_sales = best_model.predict(
    prediction_input
)[0]

print("\nNEXT MONTH SALES PREDICTION")
print("-" * 65)

print("Prediction month:", next_month_date.strftime("%Y-%m"))

print(f"Predicted Sales: {predicted_sales:.2f}")


# ==================================================
# 10. SAVE MODEL
# ==================================================

os.makedirs("models", exist_ok=True)

joblib.dump(
    {
        "model": best_model,
        "model_name": best_model_name,
        "features": best_features
    },
    "models/sales_model.pkl"
)

print("\nMODEL SAVED SUCCESSFULLY")
print("File: models/sales_model.pkl")


# ==================================================
# 11. SAVE MODEL COMPARISON
# ==================================================

os.makedirs("data", exist_ok=True)

comparison.to_csv(
    "data/model_comparison.csv"
)

print("Model comparison saved:")
print("data/model_comparison.csv")


# ==================================================
# 12. SAVE PREDICTION RESULT
# ==================================================

forecast_result = pd.DataFrame({
    "Month": [next_month_date.strftime("%Y-%m")],
    "Predicted_Sales": [predicted_sales],
    "Selected_Model": [best_model_name]
})

forecast_result.to_csv(
    "data/sales_forecast.csv",
    index=False
)

print("Forecast saved:")
print("data/sales_forecast.csv")


# ==================================================
# 13. VISUALIZE ACTUAL VS PREDICTED SALES
# ==================================================

test_months = df["Month"].iloc[split_index:]

plt.figure(figsize=(13, 6))

plt.plot(
    test_months,
    y_test.values,
    marker="o",
    label="Actual Sales"
)

plt.plot(
    test_months,
    pred1,
    marker="x",
    linestyle="--",
    label="Model 1 - Basic"
)

plt.plot(
    test_months,
    pred2,
    marker="s",
    linestyle=":",
    label="Model 2 - Seasonal"
)

plt.title(
    "Actual vs Predicted Monthly Sales",
    fontsize=15
)

plt.xlabel("Month")

plt.ylabel("Sales")

plt.xticks(rotation=45)

plt.legend()

plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    "data/model_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ==================================================
# 14. FINAL SUMMARY
# ==================================================

print("\n" + "=" * 65)
print("MACHINE LEARNING PROCESS COMPLETED")
print("=" * 65)

print("Best model:", best_model_name)

print(f"Predicted sales: {predicted_sales:.2f}")

print("All results have been saved successfully.")
