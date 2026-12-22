# Sales Analysis Chatbot

An interactive sales analytics dashboard and rule-based chatbot developed using Python and Streamlit. The system analyses historical Superstore sales data, visualises business performance, and generates monthly sales forecasts using machine learning.

---

## 1. Project Overview

The Sales Analysis Chatbot is designed to help users explore and understand business performance through an interactive dashboard and a conversational interface.

Instead of manually calculating business metrics using spreadsheets, users can select a reporting period, view sales and profit visualisations, analyse product and category performance, and ask the chatbot questions about the available sales data.

The project combines data preprocessing, exploratory data analysis, machine learning, business analysis functions, and interactive dashboard development into one application.

### Project Objectives

- Analyse historical sales and profit performance.
- Identify trends in monthly sales and profitability.
- Evaluate product and category performance.
- Develop a machine learning model to forecast monthly sales.
- Build a rule-based chatbot to answer supported business questions.
- Present analytical results through an interactive dashboard.

---

## 2. Main Features

### 2.1 Business Performance Overview

The dashboard presents key business performance indicators, including:

- Total Sales Revenue
- Total Profit
- Total Orders
- Total Quantity Sold
- Profit Margin

Users can select a reporting period to explore the corresponding business performance.

### 2.2 Sales and Profit Analysis

The application provides visualisations of:

- Monthly sales revenue trends.
- Monthly profit trends.
- Historical business performance.

These visualisations help users identify changes in sales and profitability over time.

### 2.3 Product Category Analysis

The system analyses business performance across product categories, including:

- Sales revenue.
- Total profit.
- Quantity sold.
- Profit margin.

This allows users to compare category performance and identify differences in profitability.

### 2.4 Product Performance Analysis

The dashboard displays the top-selling products ranked by sales revenue.

Users can also ask the chatbot to retrieve product rankings, including the top 5 and top 10 products.

### 2.5 Rule-Based Chatbot

The chatbot uses predefined rules, keyword matching, and intent recognition to answer supported questions about:

- Sales performance.
- Profit analysis.
- Product rankings.
- Category performance.
- Monthly sales.
- Sales comparisons across years.
- Monthly sales forecasting.

The chatbot does not require a paid OpenAI API key or external generative AI service.

### 2.6 Multi-Year Sales Comparison

Users can request sales revenue comparisons between explicitly mentioned years.

The chatbot calculates the difference and percentage change between the selected years.

### 2.7 Monthly Sales Forecasting

The application uses a trained seasonal regression model to estimate sales revenue for the next forecast month.

The forecast is displayed on the dashboard and can also be retrieved through the chatbot.

---

## 3. Technology Stack

The project was developed using the following technologies:

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive dashboard development |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| Matplotlib | Data visualisation |
| scikit-learn | Machine learning model development |
| Joblib | Saving and loading the trained model |
| Python-Calamine | Reading Excel datasets |
| Altair | Interactive data visualisation |

The chatbot is implemented using Python-based rules and keyword matching rather than a paid external AI API.

---

## 4. Project Structure

The repository is organised as follows:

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
| `business_functions.py` | Reusable functions for business analysis |
| `chatbot.py` | Rule-based chatbot processing and response generation |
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

The original source dataset is not included in the public repository. Instructions for obtaining it are provided in Section 6.

---

## 5. Requirements

To run the project locally, the following software is required:

- Python 3.10 or later.
- pip package manager.
- Git, if cloning the repository.

The project was developed and tested using Python 3.13.7.

---

## 6. Installation and Dataset Setup

### 6.1 Clone the Repository

Open a terminal and execute:

```bash
git clone https://github.com/vuthai130706-ops/Sales_Analysis_Chatbot.git
cd Sales_Analysis_Chatbot
```

### 6.2 Create a Virtual Environment

For Windows PowerShell:

```powershell
py -m venv .venv
```

Activate the virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 6.3 Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the required packages:

```bash
pip install -r requirements.txt
```

### 6.4 Download the Source Dataset

The project uses the Sample Superstore dataset from Tableau Public.

The original dataset file (`superstore.xls`) is not included in this public repository.

To obtain the dataset:

1. Visit the [Tableau Sample Data page](https://www.tableau.com/learn/sample-data).
2. Download the Sample Superstore dataset.
3. Place the downloaded Excel file inside the project's `data/` directory.
4. Rename the file to `superstore.xls` if necessary.

The expected file location is:

```text
Sales_Analysis_Chatbot/
└── data/
    └── superstore.xls
```

**Important:** The application expects the source dataset at `data/superstore.xls`. The file must be placed in this location before running the data loading and business analysis functions.

The original dataset is excluded from GitHub to avoid redistributing the source file without confirming its applicable redistribution permissions.

---

## 7. Running the Application

After installing the dependencies and placing the source dataset in the correct directory, run the following command from the project root:

```bash
streamlit run app.py
```

Streamlit will start the application and display a local URL in the terminal.

Open the displayed URL in a web browser to access the Sales Analysis Chatbot dashboard.

To stop the application, press:

```text
Ctrl + C
```

in the terminal.

---

## 8. Example Chatbot Questions

The chatbot supports questions such as:

```text
Hello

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

### Chatbot Year Selection Logic

The chatbot follows these rules:

- If a question explicitly mentions a year, that year is used for the analysis.
- If no year is mentioned, the chatbot uses the reporting year selected on the dashboard.
- If the requested year has no available records, the chatbot returns a no-data message rather than reporting zero sales as actual results.

The chatbot only supports predefined business-analysis intents and may not understand every possible natural-language question.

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

The models were evaluated using three performance metrics:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Coefficient of Determination (R²)

The evaluation results are presented below:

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

These results indicate that the seasonal model performed better on the held-out test period.

### 9.5 Forecast Result

The recorded forecast for January 2027 is:

**65,238.36**

This value is an estimate generated by the trained Seasonal Model, not actual recorded sales.

Forecast accuracy may vary depending on future business conditions and sales patterns.

---

## 10. Data Processing and Analysis Considerations

The project applies several data processing and validation steps:

- Converts order dates into datetime format.
- Excludes records after the analysis cut-off date.
- Aggregates sales data by month for forecasting.
- Uses complete monthly observations for model training.
- Separates training and testing data chronologically to preserve time order.

The analysis cut-off date is 20 December 2026.

Records dated after this date are excluded from the analysis.

December 2026 is treated as Month-to-Date (MTD) because the month was incomplete at the cut-off date.

The current implementation also calculates the displayed `Average Sales per Transaction` value using average sales per data record. It should not be interpreted as average order value (AOV), which requires aggregating sales by unique order first.

---

## 11. Limitations and Future Improvements

### Current Limitations

- The chatbot relies on predefined keywords and rules, so it cannot understand every possible natural-language question.
- Forecasting is based on historical monthly sales patterns and may not capture unexpected market changes.
- The source dataset must be obtained separately because it is not included in the public repository.
- December 2026 is incomplete and is therefore excluded from model training.

### Future Improvements

Potential future developments include:

- Expanding chatbot intent recognition and supported question types.
- Improving the forecasting model using additional business features.
- Evaluating more machine learning algorithms.
- Adding more interactive dashboard filters.
- Improving chatbot response handling for unsupported questions.
- Updating the dataset and retraining the model when new complete sales data becomes available.

---

## 12. Source Code Availability

The complete project source code is publicly available on GitHub.

**GitHub Repository:**

https://github.com/vuthai130706-ops/Sales_Analysis_Chatbot

The repository includes the Python source files, trained model, generated analysis files, dependency list, and project documentation.

---

**Project Title:** Sales Analysis Chatbot