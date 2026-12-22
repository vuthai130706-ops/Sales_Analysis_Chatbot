
import pandas as pd

# 1. Load dataset
file_path = "data/superstore.xls"
df = pd.read_excel(file_path, engine="calamine")

print("========== DATASET OVERVIEW ==========")

# 2. Display first 5 rows
print("\nFIRST 5 ROWS:")
print(df.head())

# 3. Dataset information
print("\nDATASET INFORMATION:")
df.info()

# 4. Dataset shape
print("\nDATASET SHAPE:")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

# 5. Check missing values
print("\nMISSING VALUES:")
print(df.isnull().sum())

# 6. Check duplicated rows
print("\nDUPLICATE ROWS:")
print(df.duplicated().sum())

# 7. Check date range
print("\nDATE RANGE:")
print("First order:", df["Order Date"].min())
print("Last order:", df["Order Date"].max())

# 8. Sales and Profit statistics
print("\nSALES AND PROFIT STATISTICS:")
print(df[["Sales", "Profit"]].describe())

# 9. Total sales and profit
print("\nBUSINESS SUMMARY:")
print("Total Sales:", df["Sales"].sum())
print("Total Profit:", df["Profit"].sum())

print("\n========== END OF DATASET ANALYSIS ==========")
