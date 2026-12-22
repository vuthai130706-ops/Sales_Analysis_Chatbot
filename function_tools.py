
"""
Allowlisted Python tools for Qwen2.5 Function Calling.

This module defines the available business tools, validates their
arguments, and safely executes the corresponding Python functions.
"""

from __future__ import annotations

from typing import Any

from business_functions import (
    get_sales_summary,
    get_profit_summary,
    get_top_products,
    get_category_analysis,
    get_monthly_sales,
    predict_next_month_sales,
    compare_sales_years,
)


# ============================================================
# CONSTANTS
# ============================================================

SUPPORTED_YEARS = {2023, 2024, 2025, 2026}

YEAR_PROPERTY = {
    "type": "integer",
    "description": "Reporting year: 2023, 2024, 2025 or 2026.",
    "enum": [2023, 2024, 2025, 2026],
}


# ============================================================
# INPUT VALIDATION
# ============================================================

def _validate_year(year: Any) -> int:
    """
    Validate a reporting year.

    Reject:
    - None
    - Boolean values
    - Decimal years
    - Unsupported years
    """

    if isinstance(year, bool) or year is None:
        raise ValueError(
            "Year must be an integer between 2023 and 2026."
        )

    try:
        numeric_year = int(year)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "Year must be an integer between 2023 and 2026."
        )

    try:
        if float(year) != numeric_year:
            raise ValueError(
                "Year must be a whole number."
            )
    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "Year must be an integer between 2023 and 2026."
        )

    if numeric_year not in SUPPORTED_YEARS:
        raise ValueError(
            "Unsupported year. "
            "Supported years are 2023, 2024, 2025 and 2026."
        )

    return numeric_year


def _validate_limit(limit: Any) -> int:
    """
    Validate the number of products requested.
    """

    if isinstance(limit, bool):
        raise ValueError(
            "Limit must be an integer between 1 and 20."
        )

    try:
        numeric_limit = int(limit)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "Limit must be an integer between 1 and 20."
        )

    try:
        if float(limit) != numeric_limit:
            raise ValueError(
                "Limit must be a whole number."
            )
    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "Limit must be an integer between 1 and 20."
        )

    if not 1 <= numeric_limit <= 20:
        raise ValueError(
            "Limit must be between 1 and 20."
        )

    return numeric_limit


def _resolve_year(arguments: dict, selected_year=None):
    """
    Resolve the reporting year.

    Priority:
    1. Explicit year supplied by the model.
    2. Dashboard selected year.
    3. All available years.
    """

    requested_year = arguments.get("year")

    if requested_year not in (None, ""):
        return _validate_year(requested_year)

    if selected_year in (None, "", "All Years"):
        return None

    return _validate_year(selected_year)


def _validate_arguments(
    arguments: dict,
    allowed_arguments: set[str],
    required_arguments: set[str] | None = None,
):
    """
    Check whether tool arguments contain only supported keys
    and all required arguments are present.
    """

    required_arguments = required_arguments or set()

    unknown_arguments = (
        set(arguments.keys()) - allowed_arguments
    )

    if unknown_arguments:
        raise ValueError(
            f"Unexpected arguments: {sorted(unknown_arguments)}"
        )

    missing_arguments = (
        required_arguments - set(arguments.keys())
    )

    if missing_arguments:
        raise ValueError(
            f"Missing required arguments: {sorted(missing_arguments)}"
        )


# ============================================================
# TOOL SCHEMA DEFINITION
# ============================================================

def _tool_definition(
    name: str,
    description: str,
    properties: dict,
    required: list[str] | None = None,
) -> dict:
    """
    Build a function-calling schema compatible with Ollama.
    """

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required or [],
            },
        },
    }


# ============================================================
# AVAILABLE FUNCTION TOOLS
# ============================================================

TOOLS = [

    # --------------------------------------------------------
    # 1. SALES SUMMARY
    # --------------------------------------------------------

    _tool_definition(
        "get_sales_summary",
        (
            "Get total sales revenue, unique orders, total quantity "
            "and average sales per record for the selected reporting year. "
            "If no year is provided, use the dashboard reporting period."
        ),
        {
            "year": YEAR_PROPERTY,
        },
    ),

    # --------------------------------------------------------
    # 2. PROFIT SUMMARY
    # --------------------------------------------------------

    _tool_definition(
        "get_profit_summary",
        (
            "Get total profit, sales revenue, profit margin, "
            "profitable records, loss-making records and zero-profit "
            "records for the selected reporting year. "
            "If no year is provided, use the dashboard reporting period."
        ),
        {
            "year": YEAR_PROPERTY,
        },
    ),

    # --------------------------------------------------------
    # 3. TOP PRODUCTS
    # --------------------------------------------------------

    _tool_definition(
        "get_top_products",
        (
            "Get the best-selling products ranked by sales revenue. "
            "Returns product name, sales, profit and quantity. "
            "The number of products can be specified using limit."
        ),
        {
            "limit": {
                "type": "integer",
                "description": (
                    "Number of products to return, between 1 and 20. "
                    "Default is 5."
                ),
                "default": 5,
            },
            "year": YEAR_PROPERTY,
        },
    ),

    # --------------------------------------------------------
    # 4. CATEGORY ANALYSIS
    # --------------------------------------------------------

    _tool_definition(
        "get_category_analysis",
        (
            "Get sales revenue, profit, quantity and profit margin "
            "grouped by product category for the selected reporting year."
        ),
        {
            "year": YEAR_PROPERTY,
        },
    ),

    # --------------------------------------------------------
    # 5. MONTHLY SALES
    # --------------------------------------------------------

    _tool_definition(
        "get_monthly_sales",
        (
            "Get monthly sales revenue and profit, including the "
            "period completion status. The current incomplete month "
            "is identified as Month-to-Date."
        ),
        {
            "year": YEAR_PROPERTY,
        },
    ),

    # --------------------------------------------------------
    # 6. SALES FORECAST
    # --------------------------------------------------------

    _tool_definition(
        "predict_next_month_sales",
        (
            "Predict sales for the next month using the trained "
            "seasonal machine learning model. The current incomplete "
            "month is excluded from model training."
        ),
        {},
    ),

    # --------------------------------------------------------
    # 7. YEAR-OVER-YEAR COMPARISON
    # --------------------------------------------------------

    _tool_definition(
        "compare_sales_years",
        (
            "Compare two different reporting years. Returns exact "
            "sales revenue, sales difference, sales growth rate, "
            "total profit, profit difference, profit growth rate, "
            "profit margins, order difference and quantity difference. "
            "Always use this tool when the user asks to compare "
            "two reporting years. Do not calculate these metrics manually."
        ),
        {
            "year_1": YEAR_PROPERTY,
            "year_2": YEAR_PROPERTY,
        },
        required=[
            "year_1",
            "year_2",
        ],
    ),
]


# ============================================================
# TOOL EXECUTION
# ============================================================

def execute_tool(
    function_name: str,
    arguments: dict,
    selected_year=None,
) -> Any:
    """
    Execute an allowlisted business function.

    Arguments are validated before execution.
    Unsupported functions and invalid parameters raise
    clear ValueError messages for the chatbot to handle.
    """

    if not isinstance(arguments, dict):
        raise ValueError(
            "Function arguments must be a dictionary."
        )

    # --------------------------------------------------------
    # 1. SALES SUMMARY
    # --------------------------------------------------------

    if function_name == "get_sales_summary":

        _validate_arguments(
            arguments,
            allowed_arguments={"year"},
        )

        year = _resolve_year(
            arguments,
            selected_year,
        )

        return get_sales_summary(
            year=year
        )

    # --------------------------------------------------------
    # 2. PROFIT SUMMARY
    # --------------------------------------------------------

    if function_name == "get_profit_summary":

        _validate_arguments(
            arguments,
            allowed_arguments={"year"},
        )

        year = _resolve_year(
            arguments,
            selected_year,
        )

        return get_profit_summary(
            year=year
        )

    # --------------------------------------------------------
    # 3. TOP PRODUCTS
    # --------------------------------------------------------

    if function_name == "get_top_products":

        _validate_arguments(
            arguments,
            allowed_arguments={"limit", "year"},
        )

        limit = _validate_limit(
            arguments.get("limit", 5)
        )

        year = _resolve_year(
            arguments,
            selected_year,
        )

        return get_top_products(
            limit=limit,
            year=year,
        )

    # --------------------------------------------------------
    # 4. CATEGORY ANALYSIS
    # --------------------------------------------------------

    if function_name == "get_category_analysis":

        _validate_arguments(
            arguments,
            allowed_arguments={"year"},
        )

        year = _resolve_year(
            arguments,
            selected_year,
        )

        return get_category_analysis(
            year=year
        )

    # --------------------------------------------------------
    # 5. MONTHLY SALES
    # --------------------------------------------------------

    if function_name == "get_monthly_sales":

        _validate_arguments(
            arguments,
            allowed_arguments={"year"},
        )

        year = _resolve_year(
            arguments,
            selected_year,
        )

        return get_monthly_sales(
            year=year
        )

    # --------------------------------------------------------
    # 6. SALES FORECAST
    # --------------------------------------------------------

    if function_name == "predict_next_month_sales":

        _validate_arguments(
            arguments,
            allowed_arguments=set(),
        )

        return predict_next_month_sales()

    # --------------------------------------------------------
    # 7. YEAR COMPARISON
    # --------------------------------------------------------

    if function_name == "compare_sales_years":

        _validate_arguments(
            arguments,
            allowed_arguments={"year_1", "year_2"},
            required_arguments={"year_1", "year_2"},
        )

        year_1 = _validate_year(
            arguments["year_1"]
        )

        year_2 = _validate_year(
            arguments["year_2"]
        )

        if year_1 == year_2:
            raise ValueError(
                "Please select two different years."
            )

        return compare_sales_years(
            year_1=year_1,
            year_2=year_2,
        )

    # --------------------------------------------------------
    # UNKNOWN FUNCTION
    # --------------------------------------------------------

    raise ValueError(
        f"Function '{function_name}' is not allowed."
    )


# ============================================================
# FUNCTION TOOL TESTS
# ============================================================

if __name__ == "__main__":

    import json

    print("=" * 60)
    print("FUNCTION TOOLS TEST")
    print("=" * 60)

    test_cases = [

        (
            "get_sales_summary",
            {"year": 2025},
        ),

        (
            "get_profit_summary",
            {"year": 2026},
        ),

        (
            "get_top_products",
            {"limit": 5, "year": 2026},
        ),

        (
            "get_category_analysis",
            {"year": 2026},
        ),

        (
            "get_monthly_sales",
            {"year": 2026},
        ),

        (
            "predict_next_month_sales",
            {},
        ),

        (
            "compare_sales_years",
            {"year_1": 2024, "year_2": 2025},
        ),
    ]

    for function_name, arguments in test_cases:

        print("\n" + "-" * 60)
        print(f"FUNCTION: {function_name}")
        print(f"ARGUMENTS: {arguments}")

        try:
            result = execute_tool(
                function_name,
                arguments,
            )

            print("STATUS: SUCCESS")
            print(
                json.dumps(
                    result,
                    indent=2,
                    ensure_ascii=False,
                    default=str,
                )
            )

        except Exception as error:

            print("STATUS: ERROR")
            print(f"{type(error).__name__}: {error}")

    print("\n" + "=" * 60)
    print("VALIDATION TESTS")
    print("=" * 60)

    validation_tests = [

        (
            "Unsupported year",
            "get_sales_summary",
            {"year": 2027},
        ),

        (
            "Decimal year",
            "get_sales_summary",
            {"year": 2024.9},
        ),

        (
            "Boolean year",
            "get_sales_summary",
            {"year": True},
        ),

        (
            "Invalid product limit",
            "get_top_products",
            {"limit": 25},
        ),

        (
            "Same comparison years",
            "compare_sales_years",
            {"year_1": 2024, "year_2": 2024},
        ),

        (
            "Missing comparison year",
            "compare_sales_years",
            {"year_1": 2024},
        ),

        (
            "Unknown argument",
            "get_sales_summary",
            {"year": 2025, "unknown": "test"},
        ),

        (
            "Unknown function",
            "unknown_function",
            {},
        ),
    ]

    for test_name, function_name, arguments in validation_tests:

        print("\n" + "-" * 60)
        print(f"TEST: {test_name}")

        try:
            result = execute_tool(
                function_name,
                arguments,
            )

            print("UNEXPECTED SUCCESS")
            print(result)

        except ValueError as error:

            print("EXPECTED ERROR")
            print(error)

    print("\n" + "=" * 60)
    print("ALL FUNCTION TOOL TESTS COMPLETED!")
    print("=" * 60)
