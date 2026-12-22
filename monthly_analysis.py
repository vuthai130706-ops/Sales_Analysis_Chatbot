
import pandas as pd
import matplotlib.pyplot as plt

# ==================================================
# 1. LOAD DATASET
# ==================================================

file_path = "data/superstore.xls"

df = pd.read_excel(file_path, engine="calamine")

print("=" * 60)
print("MONTHLY SALES ANALYSIS")
print("=" * 60)

print("\nDATASET LOADED SUCCESSFULLY")
print("Total records:", len(df))


# ==================================================
# 2. CHECK FUTURE DATA
# ==================================================

current_date = pd.Timestamp("2026-12-20")

future_data = df[
    df["Order Date"] > current_date
]

print("\nFUTURE DATA CHECK")
print("-" * 60)

print("Current date:", current_date.date())
print("Future records:", len(future_data))

if not future_data.empty:

    print("First future date:",
          future_data["Order Date"].min().date())

    print("Last future date:",
          future_data["Order Date"].max().date())

    print("Total future sales:",
          round(future_data["Sales"].sum(), 2))

else:
    print("No future records found.")


# ==================================================
# 3. FILTER VALID DATA
# ==================================================

# Remove records after the current date

analysis_df = df[
    df["Order Date"] <= current_date
].copy()

print("\nDATA VALIDATION")
print("-" * 60)

print("Original records:", len(df))
print("Records after date filtering:", len(analysis_df))
print("Excluded future records:", len(future_data))


# ==================================================
# 4. REMOVE INCOMPLETE CURRENT MONTH
# ==================================================

# December 2026 is incomplete.
# Only use complete months for monthly analysis.

start_of_current_month = pd.Timestamp("2026-12-01")

analysis_df = analysis_df[
    analysis_df["Order Date"] < start_of_current_month
].copy()

print("\nCOMPLETE MONTH FILTERING")
print("-" * 60)

print("Records used:", len(analysis_df))
print("First order date:",
      analysis_df["Order Date"].min().date())

print("Last order date:",
      analysis_df["Order Date"].max().date())


# ==================================================
# 5. GROUP SALES AND PROFIT BY MONTH
# ==================================================

analysis_df["Month"] = (
    analysis_df["Order Date"].dt.to_period("M")
)

monthly_sales = analysis_df.groupby("Month").agg({
    "Sales": "sum",
    "Profit": "sum"
}).reset_index()

monthly_sales["Month"] = (
    monthly_sales["Month"].astype(str)
)

print("\nMONTHLY SALES RESULTS")
print("-" * 60)

print(monthly_sales.to_string(index=False))


# ==================================================
# 6. CALCULATE MONTHLY STATISTICS
# ==================================================

average_sales = monthly_sales["Sales"].mean()

highest_sales = monthly_sales["Sales"].max()

lowest_sales = monthly_sales["Sales"].min()

highest_month = monthly_sales.loc[
    monthly_sales["Sales"].idxmax(), "Month"
]

lowest_month = monthly_sales.loc[
    monthly_sales["Sales"].idxmin(), "Month"
]

total_sales = monthly_sales["Sales"].sum()

total_profit = monthly_sales["Profit"].sum()

print("\nMONTHLY BUSINESS SUMMARY")
print("-" * 60)

print("Number of months:", len(monthly_sales))

print(f"Total Sales: {total_sales:.2f}")

print(f"Total Profit: {total_profit:.2f}")

print(f"Average Monthly Sales: {average_sales:.2f}")

print(f"Highest Monthly Sales: {highest_sales:.2f}")
print("Highest Sales Month:", highest_month)

print(f"Lowest Monthly Sales: {lowest_sales:.2f}")
print("Lowest Sales Month:", lowest_month)


# ==================================================
# 7. SAVE MONTHLY DATASET
# ==================================================

output_file = "data/monthly_sales.csv"

monthly_sales.to_csv(
    output_file,
    index=False
)

print("\nMONTHLY DATASET SAVED")
print("File:", output_file)


# ==================================================
# 8. VISUALIZE MONTHLY SALES
# ==================================================

plt.figure(figsize=(14, 6))

plt.plot(
    monthly_sales["Month"],
    monthly_sales["Sales"],
    marker="o",
    linewidth=2,
    label="Monthly Sales"
)

plt.title(
    "Monthly Sales Analysis (2023-2026)",
    fontsize=16
)

plt.xlabel("Month", fontsize=12)

plt.ylabel("Total Sales", fontsize=12)

plt.xticks(rotation=90)

plt.grid(True, alpha=0.3)

plt.legend()

plt.tight_layout()

# Save chart

plt.savefig(
    "data/monthly_sales.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ==================================================
# 9. FINAL VALIDATION
# ==================================================

print("\nFINAL VALIDATION")
print("-" * 60)

print("Number of monthly records:", len(monthly_sales))

print("First month:", monthly_sales["Month"].iloc[0])

print("Last month:", monthly_sales["Month"].iloc[-1])

if len(monthly_sales) == 47:
    print("Monthly data validation: PASSED")
else:
    print("Monthly data validation: CHECK REQUIRED")


# ==================================================
# 10. END PROGRAM
# ==================================================

print("\n" + "=" * 60)
print("MONTHLY SALES ANALYSIS COMPLETED!")
print("=" * 60)
