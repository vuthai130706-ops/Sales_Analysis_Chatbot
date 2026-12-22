
"""
Qwen2.5 + Ollama Function Calling chatbot.
Compatible with the existing Streamlit app.

Public API:
    process_question(question, selected_year=None) -> str
    get_last_trace() -> list[dict]
"""

from __future__ import annotations

import json
import logging
import re
import threading
import time
from typing import Any

import ollama

from function_tools import TOOLS, execute_tool


# ============================================================
# CONFIGURATION
# ============================================================

MODEL = "qwen2.5:7b"
MAX_TOOL_ROUNDS = 5

SUPPORTED_YEARS = {2023, 2024, 2025, 2026}

logger = logging.getLogger(__name__)
_trace_local = threading.local()


# ============================================================
# SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are the AI Sales Assistant for a business intelligence dashboard.

SCOPE:
- Answer questions about sales, revenue, profit, orders, products, categories,
  monthly/yearly performance, business metrics and sales forecasting.
- If a question is unrelated to sales/business analytics, politely say:
  "I can help with sales and business analysis for the available Superstore data.
  Please ask a question about sales, profit, products, categories or forecasts."
- Do not treat a year mentioned in an unrelated question as a reporting-year request.

GENERAL RULES:
- Use supplied Python tools for all business data questions.
- Never invent, estimate, or alter business statistics.
- Use exact numerical results returned by Python.
- Never fabricate replacement values after a tool error.
- Do not claim a tool result contains details that were not returned.

REPORTING YEARS:
- Historical reporting years: 2023, 2024, 2025 and 2026.
- Preserve the exact years requested by the user.
- Never replace unsupported years with supported years.
- An explicit reporting year overrides the dashboard filter.
- If no year is specified, use the dashboard reporting period.
- A future year used as a forecast target is valid only for a forecast request.

FUNCTION SELECTION:
- Sales summary: get_sales_summary.
- Profit analysis: get_profit_summary.
- Top products: get_top_products.
- Category analysis: get_category_analysis.
- Monthly sales: get_monthly_sales.
- Year comparison: compare_sales_years.
- Forecast: predict_next_month_sales.

COMPARISON AND REASONING:
- Compare like with like: the same month against the same month, or a full
  year against a full year.
- Never compare a one-month forecast with a full-year actual total as if the
  periods were equivalent.
- When comparing a monthly forecast with historical actual sales,
  ALWAYS use get_monthly_sales for historical monthly data.
- NEVER use get_sales_summary for a monthly comparison.
- For January 2027 forecast versus January 2026 actual sales:
  1. Call predict_next_month_sales.
  2. Call get_monthly_sales with year=2026.
  3. Extract January 2026 sales from the returned monthly data.
  4. Compare January 2027 forecast with January 2026 actual sales.
- Never label annual sales as monthly sales.
- If January 2026 actual sales cannot be identified in the tool result,
  state that the comparison cannot be completed.
- If a valid same-period comparison cannot be obtained from the tools, explain
  the limitation instead of making an invalid comparison.
- Do not calculate growth rates or differences manually when a Python tool
  supplies them. For any necessary arithmetic not supplied by a tool, verify
  the calculation before stating it.
- Do not describe fluctuating monthly values as a steady or continuous trend
  unless the data supports that description.

SALES DEFINITIONS:
- Distinguish unique orders from average sales per record.
- average_sales_per_record is not average revenue per unique order.

DATA PERIOD:
- December 2026 is incomplete through 2026-12-20.
- Identify December 2026 as Month-to-Date.
- Forecasts are estimates, not actual recorded sales.

OUTPUT:
- Explain results clearly in English.
- Use exact values returned by Python tools.
- Clearly label actual results, forecasts, time periods and assumptions.
"""


# ============================================================
# MESSAGE HELPERS
# ============================================================

def _tool_calls(message: Any) -> list:
    if isinstance(message, dict):
        return message.get("tool_calls") or []

    return getattr(message, "tool_calls", None) or []


def _message_dict(message: Any) -> dict:
    if isinstance(message, dict):
        return message

    if hasattr(message, "model_dump"):
        return message.model_dump(exclude_none=True)

    raise TypeError("Unsupported Ollama assistant message type.")


def _message_content(message: Any) -> str:
    if isinstance(message, dict):
        return str(message.get("content") or "")

    return str(getattr(message, "content", "") or "")


def _call_details(call: Any) -> tuple[str, dict]:

    if isinstance(call, dict):

        function = call.get("function") or {}

        name = function.get("name")
        arguments = function.get("arguments") or {}

    else:

        function = getattr(call, "function", None)

        name = getattr(function, "name", None)

        arguments = (
            getattr(function, "arguments", {})
            if function else {}
        )

    if not isinstance(name, str) or not name:

        raise ValueError(
            "The model returned a tool call without a function name."
        )

    if isinstance(arguments, str):

        try:
            arguments = json.loads(arguments)

        except json.JSONDecodeError as error:

            raise ValueError(
                f"Invalid JSON arguments for {name}: {error}"
            ) from error

    if not isinstance(arguments, dict):

        raise ValueError(
            f"Invalid arguments for {name}: expected a JSON object."
        )

    return name, arguments


def _json_safe(value: Any) -> Any:

    try:

        return json.loads(
            json.dumps(
                value,
                ensure_ascii=False,
                default=str
            )
        )

    except Exception:

        return repr(value)


# ============================================================
# YEAR AND FORECAST DETECTION
# ============================================================

def _extract_explicit_years(question: str) -> list[int]:

    matches = re.findall(
        r"(?<!\d)(?:19|20)\d{2}(?!\d)",
        question
    )

    return list(
        dict.fromkeys(
            int(year) for year in matches
        )
    )


def _is_forecast_question(question: str) -> bool:

    forecast_pattern = re.compile(
        r"\b("
        r"forecast(?:s|ing)?|"
        r"predict(?:s|ed|ing|ion|ions)?|"
        r"project(?:s|ed|ing|ion|ions)?|"
        r"future\s+sales|"
        r"sales\s+forecast"
        r")\b",
        re.IGNORECASE
    )

    return bool(
        forecast_pattern.search(question)
    )


def _is_business_question(question: str) -> bool:
    """
    Return True for questions within the sales/business analytics scope.
    This check runs before year validation so unrelated questions containing
    a year are not incorrectly rejected as unsupported reporting years.
    """

    pattern = re.compile(
        r"\b("
        r"sales?|revenue|profit|profits|profitable|loss(?:es)?|"
        r"order(?:s)?|quantity|quantities|product(?:s)?|"
        r"category|categories|margin|margins|monthly|month-to-date|"
        r"yearly|annual|forecast(?:s|ing)?|predict(?:s|ed|ing|ion|ions)?|"
        r"project(?:s|ed|ing|ion|ions)?|business|superstore|performance|"
        r"top[- ]selling|best[- ]selling"
        r")\b",
        re.IGNORECASE,
    )

    return bool(
        pattern.search(question)
    )


def _validate_explicit_years(years: list[int]) -> str | None:

    unsupported = [
        year
        for year in years
        if year not in SUPPORTED_YEARS
    ]

    if unsupported:

        year_text = ", ".join(
            str(year) for year in unsupported
        )

        return (
            f"The requested year {year_text} is not supported. "
            "Available historical reporting years are 2023, "
            "2024, 2025 and 2026. No business data was retrieved."
        )

    return None


def _enforce_requested_years(
    function_name: str,
    arguments: dict,
    explicit_years: list[int],
) -> dict:

    arguments = dict(arguments)

    if not explicit_years:
        return arguments

    # Forecast target years can be outside the historical data range.
    if function_name == "predict_next_month_sales":
        return arguments

    if function_name == "compare_sales_years":

        if len(explicit_years) != 2:

            raise ValueError(
                "A year comparison requires exactly two "
                "explicitly requested years."
            )

        year_1 = explicit_years[0]
        year_2 = explicit_years[1]

        if "year_1" in arguments:

            if arguments["year_1"] != year_1:

                raise ValueError(
                    "The model changed the first requested year."
                )

        if "year_2" in arguments:

            if arguments["year_2"] != year_2:

                raise ValueError(
                    "The model changed the second requested year."
                )

        arguments["year_1"] = year_1
        arguments["year_2"] = year_2

        return arguments

    reporting_tools = {
        "get_sales_summary",
        "get_profit_summary",
        "get_top_products",
        "get_category_analysis",
        "get_monthly_sales",
    }

    if len(explicit_years) == 1:

        requested_year = explicit_years[0]

        if function_name in reporting_tools:

            if "year" in arguments:

                if arguments["year"] != requested_year:

                    raise ValueError(
                        "The model changed the requested reporting year."
                    )

            arguments["year"] = requested_year

    return arguments


# ============================================================
# TRACE HELPERS
# ============================================================

def get_last_trace() -> list[dict]:

    return list(
        getattr(
            _trace_local,
            "trace",
            []
        )
    )


def _append_request_summary(
    trace: list[dict],
    started_at: float,
) -> None:

    tool_steps = [
        item
        for item in trace
        if item.get("step") == "tool_execution"
    ]

    trace.append({

        "step": "request_summary",

        "total_duration_seconds": round(
            time.perf_counter() - started_at,
            4
        ),

        "tool_calls": len(tool_steps),

        "tool_errors": sum(
            1
            for item in tool_steps
            if item.get("status") == "error"
        ),

        "model_rounds": sum(
            1
            for item in trace
            if item.get("step") == "model_tool_request"
        ),
    })

    _trace_local.trace = trace


# ============================================================
# MAIN QUESTION PROCESSOR
# ============================================================

def process_question(
    question: str,
    selected_year=None
) -> str:

    trace: list[dict] = []

    _trace_local.trace = trace

    started_at = time.perf_counter()

    try:

        # ----------------------------------------------------
        # 1. INPUT VALIDATION
        # ----------------------------------------------------

        if question is None or not str(question).strip():

            return "Please enter a question."

        question = str(question).strip()

        # ----------------------------------------------------
        # 2. CLASSIFY BUSINESS SCOPE BEFORE YEAR VALIDATION
        # ----------------------------------------------------

        is_business_question = _is_business_question(question)

        if not is_business_question:

            out_of_scope_message = (
                "I can help with sales and business analysis for the available "
                "Superstore data. Please ask a question about sales, profit, "
                "products, categories or forecasts."
            )

            trace.append({

                "step": "intent_classification",

                "status": "out_of_scope",

                "business_intent": False,

                "explicit_years": _extract_explicit_years(question),

                "forecast_intent": False,

                "message": out_of_scope_message,
            })

            return out_of_scope_message

        # ----------------------------------------------------
        # 3. EXTRACT YEARS AND FORECAST INTENT
        # ----------------------------------------------------

        explicit_years = _extract_explicit_years(question)

        is_forecast = _is_forecast_question(question)

        trace.append({

            "step": "input_validation",

            "status": "success",

            "business_intent": True,

            "explicit_years": explicit_years,

            "forecast_intent": is_forecast,
        })

        # ----------------------------------------------------
        # 4. VALIDATE HISTORICAL REPORTING YEARS
        # ----------------------------------------------------

        # Do not reject a future year when it is used as a forecast target.

        if not is_forecast:

            year_error = _validate_explicit_years(
                explicit_years
            )

            if year_error:

                trace.append({

                    "step": "input_validation",

                    "status": "error",

                    "error": year_error,
                })

                return year_error

        # ----------------------------------------------------
        # 5. VALIDATE DASHBOARD YEAR
        # ----------------------------------------------------

        if selected_year == "All Years":

            selected_year = None

        if selected_year is not None:

            if isinstance(selected_year, bool):

                raise ValueError(
                    "Invalid dashboard reporting year."
                )

            try:

                converted_year = int(selected_year)

            except (TypeError, ValueError) as error:

                raise ValueError(
                    "Invalid dashboard reporting year."
                ) from error

            if str(converted_year) != str(selected_year).strip():

                raise ValueError(
                    "Invalid dashboard reporting year."
                )

            selected_year = converted_year

            if selected_year not in SUPPORTED_YEARS:

                raise ValueError(
                    "Unsupported dashboard reporting year."
                )

        # ----------------------------------------------------
        # 6. BUILD MESSAGES
        # ----------------------------------------------------

        period = (
            "All available data (2023–2026)"
            if selected_year is None
            else str(selected_year)
        )

        messages = [

            {
                "role": "system",

                "content": (
                    SYSTEM_PROMPT
                    + f"\nDashboard reporting period: {period}."
                ),
            },

            {
                "role": "user",

                "content": question,
            },
        ]

        # ----------------------------------------------------
        # 7. FUNCTION CALLING LOOP
        # ----------------------------------------------------

        for round_number in range(
            1,
            MAX_TOOL_ROUNDS + 1
        ):

            model_started = time.perf_counter()

            response = ollama.chat(

                model=MODEL,

                messages=messages,

                tools=TOOLS,

                options={
                    "temperature": 0.1
                },
            )

            model_elapsed = round(
                time.perf_counter() - model_started,
                4
            )

            assistant_message = response.message

            calls = _tool_calls(
                assistant_message
            )

            # ------------------------------------------------
            # 8. FINAL MODEL RESPONSE
            # ------------------------------------------------

            if not calls:

                answer = _message_content(
                    assistant_message
                ).strip()

                trace.append({

                    "step": "model_response",

                    "round": round_number,

                    "duration_seconds": model_elapsed,

                    "status": (
                        "success"
                        if answer
                        else "empty_response"
                    ),

                    "content": answer,
                })

                return (
                    answer
                    or "I could not generate a response. Please try again."
                )

            # ------------------------------------------------
            # 9. MODEL TOOL REQUEST
            # ------------------------------------------------

            trace.append({

                "step": "model_tool_request",

                "round": round_number,

                "duration_seconds": model_elapsed,

                "tool_count": len(calls),
            })

            messages.append(
                _message_dict(assistant_message)
            )

            # ------------------------------------------------
            # 10. EXECUTE TOOLS
            # ------------------------------------------------

            for call_index, call in enumerate(
                calls,
                start=1
            ):

                tool_started = time.perf_counter()

                function_name = "unknown_function"

                arguments = {}

                try:

                    function_name, arguments = _call_details(
                        call
                    )

                    arguments = _enforce_requested_years(
                        function_name,
                        arguments,
                        explicit_years,
                    )

                    result = execute_tool(
                        function_name,
                        arguments,
                        selected_year,
                    )

                    safe_result = _json_safe(
                        result
                    )

                    tool_content = json.dumps(
                        safe_result,
                        ensure_ascii=False
                    )

                    status = "success"

                    error_text = None

                except Exception as error:

                    safe_result = None

                    error_text = (
                        f"{type(error).__name__}: {error}"
                    )

                    tool_content = json.dumps(
                        {"error": error_text},
                        ensure_ascii=False
                    )

                    status = "error"

                    logger.exception(
                        "Function Calling tool execution failed: %s",
                        function_name
                    )

                duration = round(
                    time.perf_counter() - tool_started,
                    4
                )

                trace.append({

                    "step": "tool_execution",

                    "round": round_number,

                    "call_index": call_index,

                    "function": function_name,

                    "arguments": _json_safe(arguments),

                    "status": status,

                    "duration_seconds": duration,

                    "result": safe_result,

                    "error": error_text,
                })

                messages.append({

                    "role": "tool",

                    "name": function_name,

                    "content": tool_content,
                })

                # Prevent fabricated answers after tool failures.

                if status == "error":

                    return (
                        "The requested business data could not be retrieved. "
                        f"Tool '{function_name}' failed: {error_text}"
                    )

        # ----------------------------------------------------
        # 11. MAXIMUM TOOL ROUNDS
        # ----------------------------------------------------

        trace.append({

            "step": "limit_reached",

            "status": "error",

            "message": (
                f"Maximum tool rounds ({MAX_TOOL_ROUNDS}) reached."
            ),
        })

        return (
            "The request required too many tool-calling steps. "
            "Please make it more specific."
        )

    # ========================================================
    # ERROR HANDLING
    # ========================================================

    except ollama.ResponseError as error:

        error_text = (
            f"Ollama ResponseError: {error}"
        )

        trace.append({

            "step": "chat_error",

            "status": "error",

            "error": error_text,
        })

        logger.exception(
            "Ollama response error"
        )

        return (
            f"Ollama error: {error}. "
            f"Check that Ollama is running and "
            f"the model '{MODEL}' is installed."
        )

    except Exception as error:

        error_text = (
            f"{type(error).__name__}: {error}"
        )

        trace.append({

            "step": "chat_error",

            "status": "error",

            "error": error_text,
        })

        logger.exception(
            "Chatbot request failed"
        )

        return (
            "Sorry, an error occurred while processing "
            f"your question: {error}"
        )

    finally:

        _append_request_summary(
            trace,
            started_at
        )


# ============================================================
# COMMAND LINE TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "SALES ANALYSIS CHATBOT - QWEN2.5 FUNCTION CALLING"
    )

    print("=" * 60)

    print("Type 'exit' to close.")

    while True:

        question = input(
            "\nYou: "
        ).strip()

        if question.lower() in {
            "exit",
            "quit"
        }:

            print("Goodbye!")

            break

        print("\nChatbot:")

        print(
            process_question(question)
        )

        print("\nFunction Calling Trace:")

        print(
            json.dumps(
                get_last_trace(),
                indent=2,
                ensure_ascii=False
            )
        )
