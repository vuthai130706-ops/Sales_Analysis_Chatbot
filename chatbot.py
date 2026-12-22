import re
import unicodedata

from business_functions import (
    get_sales_summary,
    get_profit_summary,
    get_top_products,
    get_category_analysis,
    get_monthly_sales,
    predict_next_month_sales
)


# =====================================================
# 1. TEXT NORMALIZATION
# =====================================================

def normalize_text(text):
    """Normalize user input for rule-based intent matching."""

    text = text.lower().strip()
    text = unicodedata.normalize("NFD", text)
    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Mn"
    )
    return text.replace("đ", "d")


# =====================================================
# 2. FORMATTING HELPERS
# =====================================================

def format_number(value):
    return f"{value:,.2f}"


def get_period_label(year=None):
    if year is None:
        return "across all available data"
    return f"for the year {year}"


def get_no_data_message(year):
    return (
        f"No sales data is available for {year}. "
        "Please select a year between 2023 and 2026 "
        "or choose All Years."
    )


def has_data(year):
    """Return False when the selected year contains no sales records."""

    if year is None:
        return True

    summary = get_sales_summary(year)
    return summary["total_orders"] > 0


# =====================================================
# 3. GREETING AND HELP
# =====================================================

def greeting_response():
    return """
👋 Hello! Welcome to Sales Analysis Chatbot.

I can help you analyze sales, profit, products,
categories, monthly performance, and sales forecasts.

What would you like to analyze today?

Type "help" to see the available functions.
"""


def help_response():
    return """
👋 WELCOME TO SALES ANALYSIS CHATBOT!

I can help you analyze business performance
and explore historical sales data.

AVAILABLE FUNCTIONS:

1. SALES ANALYSIS
   - What is the total sales revenue?
   - How many orders were recorded?
   - What were the sales in 2026?
   - Compare sales in 2024 and 2025.

2. PROFIT ANALYSIS
   - What is the total profit?
   - What is the profit margin in 2026?

3. PRODUCT ANALYSIS
   - What are the top 5 best-selling products?
   - Show me the top 10 products.

4. CATEGORY ANALYSIS
   - Which category has the highest sales?
   - Which category generates the highest profit?

5. MONTHLY ANALYSIS
   - What are the monthly sales in 2026?
   - Show monthly sales for 2025.

6. SALES FORECAST
   - Predict next month's sales.
   - What is the next month's sales forecast?

Type your question in English to get started!
"""


def unknown_response():
    return """
Sorry, I could not understand your question.

Please ask about:

- Total sales revenue
- Total profit
- Top-selling products
- Product category performance
- Monthly sales
- Sales forecasting

Type "help" to see all available functions.
"""


# =====================================================
# 4. SALES ANALYSIS
# =====================================================

def sales_response(year=None):
    result = get_sales_summary(year)

    return f"""
📊 SALES SUMMARY

Analysis Period: {get_period_label(year)}

Total Sales Revenue: {format_number(result['total_sales'])}

Total Orders: {result['total_orders']:,}

Total Quantity Sold: {result['total_quantity']:,}

Average Sales per Transaction:
{format_number(result['average_sales_per_record'])}
"""


def sales_comparison_response(years):
    """Compare total sales for two or more explicitly requested years."""

    results = []

    for year in years:
        if not has_data(year):
            results.append((year, None))
        else:
            results.append((year, get_sales_summary(year)["total_sales"]))

    available = [(year, sales) for year, sales in results if sales is not None]

    if not available:
        return "No sales data is available for the requested years."

    response = "📊 SALES REVENUE COMPARISON\n\n"

    for year, sales in results:
        if sales is None:
            response += f"{year}: No sales data available.\n\n"
        else:
            response += f"{year}: {format_number(sales)}\n\n"

    if len(available) == 2:
        (year_a, sales_a), (year_b, sales_b) = available
        difference = sales_b - sales_a

        if sales_a != 0:
            percentage = (difference / sales_a) * 100
            response += (
                f"Difference ({year_b} compared with {year_a}): "
                f"{format_number(difference)}\n"
                f"Percentage change: {percentage:+.2f}%\n"
            )
        else:
            response += (
                f"Difference ({year_b} compared with {year_a}): "
                f"{format_number(difference)}\n"
            )

    response += (
        "\nNote: The comparison uses recorded sales data "
        "for each requested year."
    )
    return response


# =====================================================
# 5. PROFIT ANALYSIS
# =====================================================

def profit_response(year=None):
    result = get_profit_summary(year)

    return f"""
💰 PROFIT ANALYSIS

Analysis Period: {get_period_label(year)}

Total Sales Revenue:
{format_number(result['total_sales'])}

Total Profit:
{format_number(result['total_profit'])}

Profit Margin:
{result['profit_margin_percent']:.2f}%

Profitable Transactions:
{result['profitable_records']:,}

Loss-making Transactions:
{result['loss_records']:,}
"""


# =====================================================
# 6. TOP PRODUCTS
# =====================================================

def products_response(limit=5, year=None):
    products = get_top_products(limit=limit, year=year)

    if not products:
        return "No product data is currently available for this period."

    response = (
        f"🏆 TOP {len(products)} PRODUCTS BY SALES\n\n"
        f"Analysis Period: {get_period_label(year)}\n"
    )

    for index, product in enumerate(products, 1):
        response += f"""
{index}. {product['Product Name']}

Sales Revenue: {format_number(product['Sales'])}

Profit: {format_number(product['Profit'])}

Quantity Sold: {product['Quantity']:,}

----------------------------------------
"""
    return response


# =====================================================
# 7. CATEGORY ANALYSIS
# =====================================================

def category_response(year=None):
    categories = get_category_analysis(year=year)

    if not categories:
        return "No category data is currently available for this period."

    response = (
        "📦 PRODUCT CATEGORY ANALYSIS\n\n"
        f"Analysis Period: {get_period_label(year)}\n"
    )

    for item in categories:
        response += f"""
Category: {item['Category']}

Sales Revenue: {format_number(item['Sales'])}

Total Profit: {format_number(item['Profit'])}

Quantity Sold: {item['Quantity']:,}

Profit Margin: {item['Profit_Margin']:.2f}%

----------------------------------------
"""

    best_sales = max(categories, key=lambda item: item["Sales"])
    best_profit = max(categories, key=lambda item: item["Profit"])

    response += f"""
📈 BUSINESS INSIGHTS

Highest Revenue Category:
{best_sales['Category']}

Highest Profit Category:
{best_profit['Category']}
"""
    return response


# =====================================================
# 8. MONTHLY SALES
# =====================================================

def monthly_response(year=None):
    months = get_monthly_sales(year)

    if not months:
        return "No monthly sales data found."

    period = f"for {year}" if year else "for all available years"
    response = f"📅 MONTHLY SALES ANALYSIS - {period}\n\n"

    for item in months:
        status = item.get("Period_Status", "Completed")
        status_label = (
            "IN PROGRESS - MONTH-TO-DATE"
            if status == "Month-to-Date"
            else "COMPLETED"
        )

        response += f"""
Month: {item['Month']}

Status: {status_label}

Sales Revenue: {format_number(item['Sales'])}

Profit: {format_number(item['Profit'])}

----------------------------------------
"""

    response += """
NOTE:
Month-to-Date figures represent partial monthly results.
They should not be compared directly with completed months
without considering the different reporting periods.
"""
    return response


# =====================================================
# 9. SALES FORECAST
# =====================================================

def prediction_response():
    result = predict_next_month_sales()

    return f"""
🔮 SALES FORECAST

Forecast Month:
{result['prediction_month']}

Predicted Sales Revenue:
{format_number(result['predicted_sales'])}

Selected Machine Learning Model:
{result['model_name']}

Training Months:
{result['training_months']}

Last Training Month:
{result['last_training_month']}

Analysis Cutoff Date:
{result['analysis_cutoff_date']}

Excluded Partial Month:
{result['excluded_partial_month']}

FORECAST INFORMATION:

This is a future monthly sales forecast generated
using historical sales data.

The incomplete current month was excluded from
the training dataset.

The predicted value is an estimate, not actual
recorded sales.
"""


# =====================================================
# 10. MAIN QUESTION PROCESSOR
# =====================================================

def process_question(question, selected_year=None):
    if question is None or not str(question).strip():
        return "Please enter a question."

    text = normalize_text(str(question))

    # Greeting recognition
    greeting_pattern = (
        r"^(hi|hello|hey|good morning|good afternoon|"
        r"good evening|good day)[!.?,\s]*$"
    )
    if re.fullmatch(greeting_pattern, text):
        return greeting_response()

    # Help
    if any(phrase in text for phrase in [
        "help",
        "what can you do",
        "available functions",
        "how to use"
    ]):
        return help_response()

    # Extract all explicitly mentioned years, preserving order.
    year_matches = re.findall(r"\b(2023|2024|2025|2026|2027)\b", text)
    explicit_years = list(dict.fromkeys(int(year) for year in year_matches))

    # Forecast does not depend on the dashboard year filter.
    if any(word in text for word in [
        "predict",
        "prediction",
        "forecast",
        "future sales"
    ]):
        return prediction_response()

    # Compare multiple explicitly requested years for sales questions.
    is_sales_question = any(word in text for word in [
        "sales",
        "revenue",
        "total revenue",
        "total orders",
        "quantity sold",
        "number of orders",
        "transaction"
    ])
    if len(explicit_years) >= 2 and is_sales_question:
        return sales_comparison_response(explicit_years)

    # A single explicit year takes priority over the dashboard selection.
    year = explicit_years[0] if explicit_years else selected_year

    # Reject unavailable years with a clear message instead of showing zero totals.
    if year is not None and not has_data(year):
        return get_no_data_message(year)

    # Top products
    if any(phrase in text for phrase in [
        "top",
        "best selling",
        "best seller",
        "best product",
        "most popular product"
    ]):
        number_match = re.search(r"\btop\s*(\d+)", text)
        limit = int(number_match.group(1)) if number_match else 5
        limit = max(1, min(limit, 20))
        return products_response(limit=limit, year=year)

    # Category analysis
    if any(word in text for word in [
        "category",
        "categories",
        "product category",
        "by category"
    ]):
        return category_response(year=year)

    # Monthly sales
    if any(word in text for word in [
        "monthly",
        "month",
        "months",
        "per month",
        "by month"
    ]):
        return monthly_response(year)

    # Profit analysis
    if any(word in text for word in [
        "profit",
        "profits",
        "profit margin",
        "profitable",
        "loss",
        "losses"
    ]):
        return profit_response(year)

    # Sales analysis
    if is_sales_question:
        return sales_response(year)

    return unknown_response()


# =====================================================
# 11. RUN CHATBOT IN TERMINAL
# =====================================================

if __name__ == "__main__":
    print("=" * 60)
    print("WELCOME TO SALES ANALYSIS CHATBOT")
    print("=" * 60)
    print("Type 'help' to see available questions.")
    print("Type 'exit' to close the chatbot.")

    while True:
        question = input("\nYou: ")

        if question.lower().strip() in ["exit", "quit"]:
            print("\nChatbot: Goodbye!")
            break

        try:
            answer = process_question(question)
            print("\nChatbot:")
            print(answer)
        except Exception as error:
            print("\nAn error occurred:")
            print(error)
