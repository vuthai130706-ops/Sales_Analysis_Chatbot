# Sales Intelligence Platform

An interactive business intelligence application that combines sales analytics, machine learning forecasting, and an AI-powered chatbot. Developed using Python and Streamlit, the platform enables users to explore historical Superstore data, monitor business performance, and obtain data-driven insights through natural-language questions.

---

## 1. Project Overview

The Sales Intelligence Platform is designed to support business performance analysis through an interactive dashboard and an AI-powered conversational interface.

Users can select a reporting period, examine sales and profit indicators, analyse product and category performance, explore monthly trends, and generate future sales forecasts.

The platform integrates:

- Data preprocessing and validation.
- Exploratory data analysis.
- Business performance analysis.
- Machine learning-based sales forecasting.
- AI chatbot with function calling.
- Interactive dashboard development.

### Project Objectives

- Analyse historical sales and profitability.
- Identify monthly sales and profit trends.
- Evaluate product and category performance.
- Develop and evaluate machine learning models for sales forecasting.
- Integrate an AI chatbot to retrieve and explain business data.
- Present analytical results through an interactive dashboard.

---

## 2. Main Features

### 2.1 Business Performance Dashboard

The dashboard presents key performance indicators, including:

- Total Sales Revenue.
- Total Profit.
- Total Orders.
- Total Quantity Sold.
- Profit Margin.

Users can select a reporting year or view all available records.

### 2.2 Sales and Profit Analysis

The platform provides visualisations of:

- Monthly sales revenue.
- Monthly profit.
- Historical business performance.
- Changes in sales and profitability over time.

### 2.3 Product and Category Analysis

The system provides product and category performance analysis based on:

- Sales revenue.
- Total profit.
- Quantity sold.
- Profit margin.

The dashboard also displays the top-selling products ranked by sales revenue.

### 2.4 Monthly Sales Analysis

Users can examine monthly sales and profit performance and distinguish completed reporting months from incomplete periods.

December 2026 is identified as Month-to-Date (MTD), based on the analysis cut-off date of 20 December 2026.

### 2.5 AI-Powered Chatbot

The chatbot uses **Qwen2.5:7b through Ollama** to interpret business questions and generate responses using actual results retrieved from Python business functions.

Its capabilities include:

- Natural-language question interpretation.
- Function calling to retrieve business data.
- Sales and profit analysis.
- Product ranking.
- Category analysis.
- Monthly sales analysis.
- Year-over-year comparison.
- Monthly sales forecasting.

The chatbot uses a local language model and does not require a paid OpenAI API key.

### 2.6 Function Calling and Input Validation

The chatbot integrates an allowlisted set of Python business functions.

The function-calling layer includes:

- Seven predefined business functions.
- Function schema definitions.
- Argument validation.
- Reporting-year validation.
- Product-limit validation.
- Rejection of unsupported functions and unexpected arguments.
- Error handling for invalid requests.

This approach ensures that business results are retrieved from the application's data-processing functions rather than being generated as unsupported numerical claims by the language model.

### 2.7 Question Scope and Forecast Comparison

The chatbot checks whether a question relates to the supported business-analysis domain.

It also validates explicitly requested reporting years and handles forecast questions separately from historical reporting questions.

For forecast comparisons, the chatbot is instructed to compare equivalent reporting periods. For example, a January 2027 forecast should be compared with January 2026 actual sales rather than the full-year 2026 sales total.

### 2.8 Monthly Sales Forecasting

The platform uses a trained seasonal regression model to estimate sales revenue for the next month.

Forecast results are available through both the dashboard and chatbot.

---

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive dashboard development |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| Matplotlib | Data visualisation |
| Altair | Interactive data visualisation |
| scikit-learn | Machine learning model development |
| Joblib | Saving and loading trained models |
| Python-Calamine | Reading Excel datasets |
| Ollama | Local language model runtime |
| Qwen2.5:7b | Natural-language interpretation and function calling |

---

## 4. Project Structure

The main repository structure is:

```text
Sales_Analysis_Chatbot/
│
├── data/
│   ├── model_comparison.csv
│   ├── model_comparison.png
│   ├── model_evaluation.png
│   ├── monthly_sales.csv
│   ├── monthly_sales.png
│   └── sales_forecast.csv
│
├── models/
│   └── sales_model.pkl
│
├── notebooks/
│
├── app.py
├── business_functions.py
├── chatbot.py
├── function_tools.py
├── test_function_calling.py
├── data_pipeline.py
├── ml_model.py
├── monthly_analysis.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

### Main Python Files

| File | Description |
|---|---|
| `app.py` | Main Streamlit dashboard application |
| `business_functions.py` | Business analysis and data retrieval functions |
| `chatbot.py` | AI chatbot processing, model interaction and response generation |
| `function_tools.py` | Function schemas, argument validation and allowlisted tool execution |
| `test_function_calling.py` | Demonstration script for testing Ollama function calling |
| `data_pipeline.py` | Data preparation and preprocessing |
| `monthly_analysis.py` | Monthly sales aggregation and analysis |
| `ml_model.py` | Machine learning model training and evaluation |

### Data and Model Files

| File | Description |
|---|---|
| `monthly_sales.csv` | Aggregated monthly sales data |
| `sales_forecast.csv` | Forecast output |
| `model_comparison.csv` | Model performance comparison |
| `model_comparison.png` | Model comparison visualisation |
| `model_evaluation.png` | Model evaluation visualisation |
| `monthly_sales.png` | Monthly sales visualisation |
| `sales_model.pkl` | Saved trained seasonal regression model |

The original source dataset is not included in the public repository. See Section 6 for dataset setup instructions.

---

## 5. System Requirements

The project requires:

- Python 3.10 or later.
- pip package manager.
- Git.
- Ollama.
- Qwen2.5:7b model.

The project was developed and tested using Python 3.13.7.

---

## 6. Installation and Setup

### 6.1 Clone the Repository

```bash
git clone https://github.com/vuthai130706-ops/Sales_Analysis_Chatbot.git
cd Sales_Analysis_Chatbot
```

### 6.2 Create a Virtual Environment

For Windows PowerShell:

```powershell
py -m venv .venv
```

Activate the environment:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 6.3 Install Python Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the required packages:

```bash
pip install -r requirements.txt
```

### 6.4 Install and Configure Ollama

Download and install Ollama from:

https://ollama.com/download

After installation, open a terminal and download the required model:

```bash
ollama pull qwen2.5:7b
```

Verify that the model is available:

```bash
ollama list
```

The chatbot uses the model identifier:

```text
qwen2.5:7b
```

Make sure Ollama is running before using the chatbot.

### 6.5 Download the Source Dataset

The project uses the Sample Superstore dataset from Tableau Public.

The original dataset file (`superstore.xls`) is not included in this repository.

To obtain it:

1. Visit the [Tableau Sample Data page](https://www.tableau.com/learn/sample-data).
2. Download the Sample Superstore dataset.
3. Place the Excel file inside the project's `data/` directory.
4. Rename the file to `superstore.xls` if necessary.

Expected location:

```text
Sales_Analysis_Chatbot/
└── data/
    └── superstore.xls
```

**Important:** The application expects the source dataset at `data/superstore.xls`.

The original dataset is excluded from GitHub to avoid redistributing the source file without confirming its applicable redistribution permissions.

---

## 7. Running the Application

After installing dependencies, configuring Ollama, and placing the source dataset in the correct directory, run:

```bash
streamlit run app.py
```

Streamlit will display a local URL in the terminal.

Open the URL in a web browser to access the Sales Intelligence Dashboard.

Make sure Ollama is running and the `qwen2.5:7b` model is available before testing chatbot functionality.

To stop the application, press:

```text
Ctrl + C
```

in the terminal.

---

## 8. Available Chatbot Functions

The chatbot provides seven predefined business functions:

| Function | Description |
|---|---|
| `get_sales_summary` | Retrieves sales revenue, orders, quantity and average sales per record |
| `get_profit_summary` | Retrieves profit, sales, profit margin and profit-record classifications |
| `get_top_products` | Retrieves top-selling products |
| `get_category_analysis` | Analyses sales and profitability by category |
| `get_monthly_sales` | Retrieves monthly sales and profit |
| `predict_next_month_sales` | Predicts sales for the next month |
| `compare_sales_years` | Compares business performance across two reporting years |

### Example Questions

```text
What was the total sales in 2025?

What was the total profit in 2026?

Show me the top 5 best-selling products.

Which category generates the highest profit?

What were the monthly sales in 2026?

Compare sales and profit between 2024 and 2025.

What is the sales forecast for January 2027?

Forecast sales for January 2027 and compare the
predicted sales with January 2026 actual sales.
```

### Reporting-Year Selection Logic

The chatbot follows these rules:

- An explicitly requested reporting year takes priority.
- If no year is specified, the dashboard reporting-period selection is used.
- Unsupported reporting years are rejected.
- Requests outside the supported business-analysis scope receive an appropriate response.
- Forecast target years are handled separately from historical reporting-year validation.

### Function Calling Workflow

The chatbot follows this general process:

1. Receive a user's natural-language question.
2. Check whether the question is within the supported business-analysis scope.
3. Send the question and available tool definitions to Qwen2.5.
4. Interpret the model's requested function and arguments.
5. Validate the requested function and its arguments.
6. Execute the corresponding Python business function.
7. Return the function result to the language model.
8. Generate the final response using the retrieved business data.

---

## 9. Machine Learning Forecasting

### 9.1 Model Development

Two regression models were developed and evaluated for monthly sales forecasting.

**Model 1: Linear Regression**

Uses the following feature:

- `Month_Number`

**Model 2: Seasonal Regression Model**

Uses the following features:

- `Month_Number`
- `Month_Sin`
- `Month_Cos`

The seasonal features represent recurring monthly patterns and help the model capture potential seasonality in sales data.

### 9.2 Dataset Preparation

The monthly sales dataset contained 47 complete monthly observations from January 2023 to November 2026.

A chronological train-test split was applied:

| Dataset | Period | Observations |
|---|---|---:|
| Training | January 2023 – January 2026 | 37 |
| Testing | February 2026 – November 2026 | 10 |
| Total | January 2023 – November 2026 | 47 |

December 2026 was excluded from model training because it was incomplete at the analysis cut-off date of 20 December 2026.

### 9.3 Model Evaluation

The models were evaluated using:

- Mean Absolute Error (MAE).
- Root Mean Squared Error (RMSE).
- Coefficient of Determination (R²).

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Linear Regression | 20,130.96 | 25,086.31 | 0.1411 |
| Seasonal Model | 13,731.69 | 19,078.34 | 0.5032 |

### 9.4 Selected Model

The Seasonal Model was selected because it achieved:

- Lower MAE.
- Lower RMSE.
- Higher R².

Compared with the baseline Linear Regression model, the Seasonal Model reduced MAE by approximately 31.8% and RMSE by approximately 24.0%.

These results indicate better performance on the held-out test period.

### 9.5 Forecast Result

The recorded forecast for January 2027 is:

**$65,238.36**

Forecast details:

| Item | Value |
|---|---|
| Prediction month | January 2027 |
| Predicted sales | $65,238.36 |
| Selected model | Model 2 – Seasonal |
| Training observations | 47 months |
| Last training month | November 2026 |
| Analysis cut-off date | 20 December 2026 |
| Excluded partial month | December 2026 |

This value is a model-generated estimate, not actual recorded sales.

Forecast accuracy may vary depending on future business conditions and sales patterns.

---

## 10. Data Processing and Analysis Considerations

The project applies the following data processing steps:

- Converts order dates into datetime format.
- Excludes records after the analysis cut-off date.
- Aggregates sales data by month.
- Uses complete monthly observations for model training.
- Separates training and testing data chronologically.
- Identifies incomplete reporting periods.

The analysis cut-off date is 20 December 2026.

Records dated after this date are excluded from the analysis.

December 2026 is treated as Month-to-Date (MTD) because the month was incomplete at the cut-off date.

**Metric interpretation:** The displayed Average Sales per Record is calculated using average sales per data record. It should not be interpreted as Average Order Value (AOV), which requires aggregating sales by unique order first.

---

## 11. Testing and Validation

The project includes validation and functional testing for the business functions and chatbot integration.

### 11.1 Function Tool Validation

The function-calling layer checks:

- Supported function names.
- Required arguments.
- Unexpected arguments.
- Valid reporting years.
- Integer product limits.
- Different years for year-over-year comparisons.

Negative test cases include:

- Unsupported reporting year.
- Decimal reporting year.
- Boolean reporting year.
- Invalid product limit.
- Identical comparison years.
- Missing required comparison year.
- Unexpected function arguments.
- Unknown function name.

### 11.2 Chatbot Scope Validation

The chatbot was tested with an unrelated question:

```text
Who won the FIFA World Cup in 2022?
```

The chatbot correctly identified that the question was outside the supported business-analysis scope and did not execute a business function.

### 11.3 Forecast Comparison Validation

The chatbot was also tested with:

```text
Forecast sales for January 2027 and compare the
predicted sales with January 2026 actual sales.
```

The system retrieved:

- January 2027 forecast: $65,238.36.
- January 2026 actual sales: $44,259.21.

The comparison was calculated using equivalent monthly periods, avoiding an invalid comparison between a monthly forecast and a full-year actual sales total.

---

## 12. Limitations and Future Improvements

### Current Limitations

- The chatbot is limited to predefined business-analysis functions.
- Language model responses depend on the quality of the retrieved business data and function execution.
- Forecasting is based on historical monthly sales patterns and may not capture unexpected market changes.
- The source dataset must be obtained separately.
- December 2026 is incomplete and is excluded from model training.
- Ollama and the required local model must be installed to use the AI chatbot.

### Future Improvements

Potential future developments include:

- Expanding supported business questions and function definitions.
- Improving chatbot handling of complex analytical requests.
- Evaluating additional forecasting algorithms.
- Incorporating more business-related forecasting features.
- Adding further dashboard filters and visualisations.
- Updating the dataset and retraining the model as new complete sales data becomes available.

---

## 13. Source Code Availability

The complete project source code is available on GitHub.

**GitHub Repository:**

https://github.com/vuthai130706-ops/Sales_Analysis_Chatbot

The repository contains the Python source code, trained model, generated analysis files, dependency list, and project documentation.

---

**Project Title:** Sales Intelligence Platform  
**Main Application:** Streamlit Dashboard  
**AI Model:** Qwen2.5:7b  
**Forecasting Model:** Seasonal Regression Model  
**Programming Language:** Python