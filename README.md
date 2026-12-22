# Sales Analysis Chatbot

An interactive sales analytics dashboard and rule-based chatbot built with Python and Streamlit. The application analyses historical Superstore sales data, presents business performance indicators, and generates a monthly sales forecast using a trained seasonal regression model.

## Project Overview

The Sales Analysis Chatbot helps users explore business performance without manually calculating metrics in spreadsheets. Users can select a reporting year, review dashboard visualisations, and ask supported questions in English.

### Main Features

- **Business overview:** total sales revenue, total profit, unique orders, quantity sold, and profit margin.
- **Sales and profit trends:** monthly sales revenue and monthly profit visualisations.
- **Category performance:** sales, profit, quantity, and profit margin by product category.
- **Product analysis:** ranking of the top-selling products by sales revenue.
- **Year-based analysis:** filter historical results by 2023, 2024, 2025, 2026, or All Years.
- **Rule-based chatbot:** answer supported questions about sales, profit, products, categories, monthly performance, and forecasts.
- **Multi-year sales comparison:** compare sales revenue for explicitly requested years.
- **Monthly sales forecasting:** use the selected Seasonal Model to estimate sales for the next complete month.

## Technology Stack

- Python
- Streamlit
- Pandas
- NumPy
- Matplotlib
- scikit-learn
- Joblib
- Python-Calamine
- Altair

The chatbot uses predefined rules and keyword-based intent routing. It does not require a paid OpenAI API key.

## Project Structure

```text
Sales_Analysis_Chatbot/
│
├── data/
│   ├── model_comparison.csv
│   ├── monthly_sales.csv
│   ├── sales_forecast.csv
│   └── superstore.xls              # Required source dataset, if permitted to share
│
├── models/
│   └── sales_model.pkl             # Saved trained forecasting model
│
├── notebooks/
│
├── app.py                          # Streamlit dashboard
├── business_functions.py           # Reusable business analysis functions
├── chatbot.py                      # Rule-based chatbot logic
├── data_pipeline.py                # Data preparation pipeline
├── ml_model.py                     # Model training and evaluation
├── monthly_analysis.py             # Monthly sales aggregation
├── requirements.txt                # Python dependencies
├── .gitignore
└── README.md
```

Generated chart images may also be stored in the `data/` folder. The exact files in that folder may vary depending on which analysis scripts have been run.

## Requirements

- Python 3.10 or later is recommended. The project was developed and tested with Python 3.13.7.
- pip
- Git (only required if cloning the repository)

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Sales_Analysis_Chatbot
```

Replace `<YOUR_GITHUB_REPOSITORY_URL>` with the actual GitHub repository URL.

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Data and Model Files

The application expects the source dataset and saved model at these paths:

```text
data/superstore.xls
models/sales_model.pkl
```

The monthly analysis and forecast functions also use generated files in the `data/` directory, including `monthly_sales.csv`.

If the source dataset or trained model cannot be distributed publicly, obtain them from the project owner or generate them using the project pipeline before launching the application. Do not rename the files or change their expected locations unless the corresponding file paths in the Python code are updated.

The dataset should only be redistributed if its licence and source terms permit public sharing.

## Run the Application

From the project root directory, with the virtual environment activated, run:

```bash
streamlit run app.py
```

Streamlit will display a local URL in the terminal. Open that URL in a web browser to use the dashboard.

To stop the application, press `Ctrl + C` in the terminal.

## Example Chatbot Questions

The chatbot supports questions such as:

```text
What was the total sales in 2025?
What was the total profit?
Show me the top 5 best-selling products.
Show me the top 10 best-selling products.
Compare sales and profit across categories.
What were the monthly sales in 2026?
What was the total sales in 2024 and 2025?
Predict next month's sales.
Help
```

When a reporting year is selected in the dashboard, questions without an explicit year use that selected year. If a question explicitly mentions a year, the explicit year takes priority.

## Machine Learning Forecasting

Two regression models were evaluated:

1. **Linear Regression:** uses `Month_Number`.
2. **Seasonal Model:** uses `Month_Number`, `Month_Sin`, and `Month_Cos` to represent recurring monthly seasonality.

The monthly dataset used 47 complete observations from January 2023 to November 2026. The chronological split contained 37 training observations (January 2023 to January 2026) and 10 testing observations (February 2026 to November 2026). December 2026 was excluded from training because it was incomplete at the analysis cut-off date of 20 December 2026.

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Linear Regression | 20,130.96 | 25,086.31 | 0.1411 |
| Seasonal Model | 13,731.69 | 19,078.34 | 0.5032 |

The Seasonal Model was selected because it achieved lower MAE and RMSE and a higher R² on the held-out test period.

The recorded forecast for January 2027 is **65,238.36**. This is an estimate generated by the model, not actual recorded sales.

## Important Notes and Limitations

- The historical analysis applies an analysis cut-off date of 20 December 2026.
- Records dated after the cut-off are excluded from the analysis.
- December 2026 is treated as Month-to-Date and is excluded from model training because it is incomplete.
- Forecast values are estimates and may differ from actual future sales.
- The chatbot uses predefined keyword and rule matching. It may not understand every possible wording or question outside its supported business-analysis functions.
- The reported `Average Sales per Transaction` value in the current business function is calculated as average sales per data record. It should not be interpreted as average order value unless the calculation is changed to aggregate sales by unique order first.

## Source Code

The repository contains the Python source files for data preparation, monthly analysis, model training, business functions, chatbot processing, and the Streamlit dashboard.

**GitHub Repository:** `<ADD_GITHUB_REPOSITORY_URL>`

## Author

**Student:** `<YOUR NAME>`  
**Course / Module:** `<YOUR COURSE OR MODULE>`  
**Project:** Sales Analysis Chatbot
