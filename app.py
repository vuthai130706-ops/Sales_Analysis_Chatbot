
import streamlit as st
import pandas as pd
import altair as alt
import textwrap

from chatbot import process_question, get_last_trace

from business_functions import (
    get_sales_summary,
    get_profit_summary,
    get_top_products,
    get_category_analysis,
    get_monthly_sales,
    predict_next_month_sales
)


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Sales Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. HTML RENDER FUNCTION
# =====================================================

def render_html(content):

    st.html(
        textwrap.dedent(content).strip()
    )


# =====================================================
# 3. CUSTOM CSS
# =====================================================

render_html("""
<style>

.stApp {
    background-color: #F4F7FB;
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #102A43 0%,
        #173B56 55%,
        #1E4968 100%
    );
}

section[data-testid="stSidebar"] * {
    color: #F8FAFC !important;
}

section[data-testid="stSidebar"] button {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 10px;
    min-height: 42px;
    text-align: left;
}

section[data-testid="stSidebar"] button:hover {
    background: #2563EB;
    border-color: #60A5FA;
}

.sidebar-brand {
    padding: 15px 0 20px 0;
}

.sidebar-icon {
    font-size: 34px;
    margin-bottom: 8px;
}

.sidebar-title {
    color: white;
    font-size: 22px;
    font-weight: 800;
}

.sidebar-subtitle {
    color: #CBD5E1;
    font-size: 10px;
    letter-spacing: 1px;
    margin-top: 5px;
}

.hero {
    background: linear-gradient(
        115deg,
        #102A43 0%,
        #1D4E89 55%,
        #2563EB 100%
    );
    padding: 35px 38px;
    border-radius: 20px;
    margin-bottom: 25px;
    box-shadow: 0 10px 30px rgba(37,99,235,0.14);
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.14);
    border: 1px solid rgba(255,255,255,0.25);
    padding: 6px 13px;
    border-radius: 20px;
    color: white;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-bottom: 15px;
}

.hero-title {
    color: white !important;
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 10px;
}

.hero-description {
    color: #DBEAFE !important;
    font-size: 15px;
    margin: 0;
}

.section-title {
    color: #102A43;
    font-size: 21px;
    font-weight: 750;
    margin-top: 12px;
    margin-bottom: 4px;
}

.section-subtitle {
    color: #64748B;
    font-size: 13px;
    margin-bottom: 16px;
}

.kpi-card {
    background: white;
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #E5EAF2;
    box-shadow: 0 4px 15px rgba(15,23,42,0.04);
    min-height: 140px;
}

.kpi-icon {
    font-size: 23px;
    margin-bottom: 9px;
}

.kpi-label {
    color: #64748B;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.6px;
    margin-bottom: 10px;
}

.kpi-value {
    color: #102A43;
    font-size: 25px;
    font-weight: 800;
}

.kpi-note {
    color: #94A3B8;
    font-size: 11px;
    margin-top: 8px;
}

.chat-header {
    background: linear-gradient(
        110deg,
        #FFFFFF 0%,
        #EFF6FF 100%
    );
    border: 1px solid #DBEAFE;
    padding: 20px 23px;
    border-radius: 16px;
    margin-top: 15px;
    margin-bottom: 18px;
}

.chat-heading {
    color: #102A43;
    font-size: 20px;
    font-weight: 750;
    margin-bottom: 5px;
}

.chat-description {
    color: #64748B;
    font-size: 13px;
    margin: 0;
}

div[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #E5EAF2;
    border-radius: 14px;
    padding: 14px 18px;
    margin-bottom: 12px;
}

.footer {
    text-align: center;
    color: #94A3B8;
    font-size: 11px;
    line-height: 1.8;
    padding: 30px 0 5px 0;
}

</style>
""")


# =====================================================
# 4. SESSION STATE
# =====================================================

if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! 👋 Welcome to Sales Analysis Chatbot.\n\n"
                "I can help you analyze sales, profits, products, "
                "business performance and sales forecasts.\n\n"
                "What would you like to know today?"
            )
        }
    ]


if "selected_question" not in st.session_state:

    st.session_state.selected_question = None


# =====================================================
# 5. SIDEBAR
# =====================================================

with st.sidebar:

    render_html("""
    <div class="sidebar-brand">
        <div class="sidebar-icon">📊</div>

        <div class="sidebar-title">
            Sales Intelligence
        </div>

        <div class="sidebar-subtitle">
            ANALYSIS & PREDICTION SYSTEM
        </div>
    </div>
    """)

    st.divider()

    st.markdown("### 💡 Suggested Questions")

    suggestions = [
        "What is the total sales revenue?",
        "What is the total profit in 2026?",
        "What are the top 5 best-selling products?",
        "Which category generates the highest profit?",
        "What are the monthly sales in 2026?",
        "What is the next month's sales forecast?"
    ]

    for index, question in enumerate(suggestions):

        if st.button(
            question,
            key=f"suggestion_{index}",
            use_container_width=True
        ):

            st.session_state.selected_question = question

    st.divider()

    st.markdown("### ⚙️ Settings")

    if st.button(
        "🗑️ Clear Conversation",
        use_container_width=True
    ):

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! 👋 Welcome to Sales Analysis Chatbot.\n\n"
                    "What would you like to analyze today?"
                )
            }
        ]

        st.session_state.selected_question = None

        st.rerun()

    st.divider()

    render_html("""
    <div style="
        color: #CBD5E1;
        font-size: 11px;
        line-height: 1.9;
    ">
        <b>PROJECT INFORMATION</b><br>
        Sales Analysis Chatbot<br>
        Python & Machine Learning<br>
        Version 2.0
    </div>
    """)


# =====================================================
# 6. HERO HEADER
# =====================================================

render_html("""
<div class="hero">

    <div class="hero-tag">
        BUSINESS INTELLIGENCE PLATFORM
    </div>

    <div class="hero-title">
        📊 Sales Intelligence Dashboard
    </div>

    <p class="hero-description">
        Analyze business performance, discover sales trends
        and predict future revenue.
    </p>

</div>
""")


# =====================================================
# 7. YEAR FILTER
# =====================================================

st.markdown("### 🗓️ Analysis Period")

filter_col, info_col = st.columns([1, 3])

with filter_col:

    selected_year = st.selectbox(
        "Select reporting year",
        options=[
            "All Years",
            2023,
            2024,
            2025,
            2026
        ],
        index=0
    )

with info_col:

    if selected_year == "All Years":

        st.info(
            "Showing all available records through December 20, 2026."
        )

    elif selected_year == 2026:

        st.info(
            "December 2026 is an incomplete month "
            "through December 20, 2026."
        )

    else:

        st.info(
            f"Showing sales and profit data for {selected_year}."
        )


year_argument = (
    None if selected_year == "All Years"
    else selected_year
)


# =====================================================
# 8. LOAD BUSINESS DATA
# =====================================================

sales = get_sales_summary(year_argument)

profit = get_profit_summary(year_argument)

top_products = get_top_products(
    limit=5,
    year=year_argument
)

category_data = get_category_analysis(
    year=year_argument
)

monthly_data = get_monthly_sales(
    year=year_argument
)

monthly_df = pd.DataFrame(monthly_data)

category_df = pd.DataFrame(category_data)

products_df = pd.DataFrame(top_products)


# =====================================================
# 9. BUSINESS OVERVIEW
# =====================================================

render_html("""
<div class="section-title">
    Business Overview
</div>

<div class="section-subtitle">
    Key performance indicators for the selected reporting period.
</div>
""")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:

    render_html(f"""
    <div class="kpi-card">
        <div class="kpi-icon">💰</div>
        <div class="kpi-label">TOTAL SALES</div>
        <div class="kpi-value">${sales['total_sales']:,.0f}</div>
        <div class="kpi-note">Recorded sales revenue</div>
    </div>
    """)

with kpi2:

    render_html(f"""
    <div class="kpi-card">
        <div class="kpi-icon">📈</div>
        <div class="kpi-label">TOTAL PROFIT</div>
        <div class="kpi-value">${profit['total_profit']:,.0f}</div>
        <div class="kpi-note">Total business profit</div>
    </div>
    """)

with kpi3:

    render_html(f"""
    <div class="kpi-card">
        <div class="kpi-icon">📦</div>
        <div class="kpi-label">TOTAL ORDERS</div>
        <div class="kpi-value">{sales['total_orders']:,}</div>
        <div class="kpi-note">Unique order IDs</div>
    </div>
    """)

with kpi4:

    render_html(f"""
    <div class="kpi-card">
        <div class="kpi-icon">🎯</div>
        <div class="kpi-label">PROFIT MARGIN</div>
        <div class="kpi-value">{profit['profit_margin_percent']:.2f}%</div>
        <div class="kpi-note">Profit / Sales Revenue</div>
    </div>
    """)


# Average sales per record

st.markdown("")

average_col, quantity_col, profitable_col, loss_col = st.columns(4)

with average_col:
    st.metric(
        "Average Sales per Record",
        f"${sales['average_sales_per_record']:,.2f}"
    )

with quantity_col:
    st.metric(
        "Total Quantity Sold",
        f"{sales['total_quantity']:,}"
    )

with profitable_col:
    st.metric(
        "Profitable Records",
        f"{profit['profitable_records']:,}"
    )

with loss_col:
    st.metric(
        "Loss Records",
        f"{profit['loss_records']:,}"
    )


# =====================================================
# 10. SALES AND PROFIT TRENDS
# =====================================================

st.markdown("")

render_html("""
<div class="section-title">
    Sales & Profit Analytics
</div>

<div class="section-subtitle">
    Explore revenue and profitability over time.
</div>
""")

if not monthly_df.empty:

    monthly_df["Month_Date"] = pd.to_datetime(
        monthly_df["Month"].astype(str)
    )

    monthly_df["Month_Label"] = (
        monthly_df["Month_Date"].dt.strftime("%b %Y")
    )

    monthly_df["Status"] = monthly_df[
        "Period_Status"
    ].apply(
        lambda value: (
            "Month-to-Date"
            if value == "Month-to-Date"
            else "Completed"
        )
    )

    # Sales chart

    sales_profit_col1, sales_profit_col2 = st.columns(2)

    with sales_profit_col1:

        with st.container(border=True):

            st.markdown("#### 📊 Sales Revenue Trend")

            sales_chart = alt.Chart(
                monthly_df
            ).mark_bar(
                cornerRadiusTopLeft=4,
                cornerRadiusTopRight=4
            ).encode(

                x=alt.X(
                    "Month_Date:T",
                    title="Month",
                    axis=alt.Axis(
                        format=(
                            "%b"
                            if selected_year != "All Years"
                            else "%b %y"
                        ),
                        labelAngle=-35
                    )
                ),

                y=alt.Y(
                    "Sales:Q",
                    title="Sales Revenue",
                    scale=alt.Scale(zero=True),
                    axis=alt.Axis(format=",.0f")
                ),

                color=alt.Color(
                    "Status:N",
                    scale=alt.Scale(
                        domain=[
                            "Completed",
                            "Month-to-Date"
                        ],
                        range=[
                            "#2563EB",
                            "#F59E0B"
                        ]
                    ),
                    legend=alt.Legend(title=None)
                ),

                tooltip=[
                    alt.Tooltip(
                        "Month_Label:N",
                        title="Month"
                    ),
                    alt.Tooltip(
                        "Sales:Q",
                        format=",.2f"
                    ),
                    alt.Tooltip(
                        "Status:N"
                    )
                ]

            ).properties(
                height=300
            ).configure_view(
                strokeWidth=0
            )

            st.altair_chart(
                sales_chart,
                use_container_width=True
            )

    with sales_profit_col2:

        with st.container(border=True):

            st.markdown("#### 📈 Monthly Profit Trend")

            profit_chart = alt.Chart(
                monthly_df
            ).mark_line(
                point=alt.OverlayMarkDef(
                    filled=True,
                    size=55
                ),
                strokeWidth=3,
                color="#10B981"
            ).encode(

                x=alt.X(
                    "Month_Date:T",
                    title="Month",
                    axis=alt.Axis(
                        format=(
                            "%b"
                            if selected_year != "All Years"
                            else "%b %y"
                        ),
                        labelAngle=-35
                    )
                ),

                y=alt.Y(
                    "Profit:Q",
                    title="Profit",
                    axis=alt.Axis(format=",.0f")
                ),

                tooltip=[
                    alt.Tooltip(
                        "Month_Label:N",
                        title="Month"
                    ),
                    alt.Tooltip(
                        "Profit:Q",
                        format=",.2f"
                    )
                ]

            ).properties(
                height=300
            ).configure_view(
                strokeWidth=0
            )

            st.altair_chart(
                profit_chart,
                use_container_width=True
            )

else:

    st.info("No monthly data available for this period.")


# =====================================================
# 11. CATEGORY PERFORMANCE
# =====================================================

render_html("""
<div class="section-title">
    Category Performance
</div>

<div class="section-subtitle">
    Compare revenue, profit and profitability across categories.
</div>
""")

if not category_df.empty:

    category_col1, category_col2 = st.columns(2)

    with category_col1:

        with st.container(border=True):

            st.markdown("#### 🏆 Profit by Category")

            category_profit = category_df.sort_values(
                "Profit",
                ascending=True
            )

            category_chart = alt.Chart(
                category_profit
            ).mark_bar(
                cornerRadiusEnd=6,
                size=35
            ).encode(

                x=alt.X(
                    "Profit:Q",
                    title="Total Profit",
                    scale=alt.Scale(
                        domain=[
                            min(
                                0,
                                float(category_profit["Profit"].min()) * 1.1
                            ),
                            max(
                                1,
                                float(category_profit["Profit"].max()) * 1.15
                            )
                        ]
                    ),
                    axis=alt.Axis(format=",.0f")
                ),

                y=alt.Y(
                    "Category:N",
                    title=None,
                    sort=alt.SortField(
                        field="Profit",
                        order="ascending"
                    )
                ),

                color=alt.Color(
                    "Category:N",
                    scale=alt.Scale(
                        domain=[
                            "Furniture",
                            "Office Supplies",
                            "Technology"
                        ],
                        range=[
                            "#F59E0B",
                            "#10B981",
                            "#2563EB"
                        ]
                    ),
                    legend=None
                ),

                tooltip=[
                    "Category:N",
                    alt.Tooltip(
                        "Sales:Q",
                        format=",.2f"
                    ),
                    alt.Tooltip(
                        "Profit:Q",
                        format=",.2f"
                    ),
                    alt.Tooltip(
                        "Profit_Margin:Q",
                        format=".2f"
                    )
                ]

            ).properties(
                height=280
            )

            st.altair_chart(
                category_chart,
                use_container_width=True
            )

    with category_col2:

        with st.container(border=True):

            st.markdown("#### 📋 Category Summary")

            display_category = category_df.copy()

            display_category = display_category.rename(
                columns={
                    "Category": "Category",
                    "Sales": "Sales Revenue",
                    "Profit": "Total Profit",
                    "Quantity": "Quantity Sold",
                    "Profit_Margin": "Profit Margin (%)"
                }
            )

            st.dataframe(
                display_category,
                hide_index=True,
                use_container_width=True,
                column_config={
                    "Category": st.column_config.TextColumn(
                        "Category",
                        width="medium"
                    ),
                    "Sales Revenue": st.column_config.NumberColumn(
                        "Sales Revenue",
                        format="$%,.2f",
                        width="medium"
                    ),
                    "Total Profit": st.column_config.NumberColumn(
                        "Total Profit",
                        format="$%,.2f",
                        width="medium"
                    ),
                    "Quantity Sold": st.column_config.NumberColumn(
                        "Quantity Sold",
                        format="%,d",
                        width="small"
                    ),
                    "Profit Margin (%)": st.column_config.NumberColumn(
                        "Profit Margin (%)",
                        format="%.2f%%",
                        width="medium"
                    )
                }
            )


# =====================================================
# 12. TOP 5 PRODUCTS
# =====================================================

render_html("""
<div class="section-title">
    Top 5 Best-Selling Products
</div>

<div class="section-subtitle">
    Products ranked by total sales revenue.
</div>
""")

if not products_df.empty:

    with st.container(border=True):

        product_display = products_df.rename(
            columns={
                "Product Name": "Product",
                "Sales": "Sales Revenue",
                "Profit": "Total Profit",
                "Quantity": "Quantity Sold"
            }
        )

        product_display.insert(
            0,
            "Rank",
            range(1, len(product_display) + 1)
        )

        st.dataframe(
            product_display,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Rank": st.column_config.NumberColumn(
                    "Rank",
                    format="%d"
                ),
                "Sales Revenue": st.column_config.NumberColumn(
                    format="$%,.2f"
                ),
                "Total Profit": st.column_config.NumberColumn(
                    format="$%,.2f"
                ),
                "Quantity Sold": st.column_config.NumberColumn(
                    format="%,d"
                )
            }
        )

else:

    st.info("No product data available.")


# =====================================================
# 13. SALES FORECAST
# =====================================================

render_html("""
<div class="section-title">
    Sales Forecast
</div>

<div class="section-subtitle">
    Machine learning prediction for the next complete month.
</div>
""")

try:

    forecast = predict_next_month_sales()

    forecast_col1, forecast_col2 = st.columns(
        [1, 2]
    )

    with forecast_col1:

        with st.container(border=True):

            st.markdown("#### 🔮 Next Month Prediction")

            st.metric(
                "Forecast Month",
                forecast["prediction_month"]
            )

            st.metric(
                "Predicted Sales Revenue",
                f"${forecast['predicted_sales']:,.2f}"
            )

            st.caption(
                f"Model: {forecast['model_name']}"
            )

            st.caption(
                f"Training months: {forecast['training_months']}"
            )

            st.caption(
                f"Last training month: "
                f"{forecast['last_training_month']}"
            )

            st.caption(
                f"Analysis cutoff date: "
                f"{forecast['analysis_cutoff_date']}"
            )

            st.caption(
                f"Excluded partial month: "
                f"{forecast['excluded_partial_month']}"
            )

    with forecast_col2:

        with st.container(border=True):

            st.markdown("#### 📈 Actual vs Forecast")

            completed_months = pd.DataFrame(
                get_monthly_sales()
            )

            completed_months = completed_months[
                completed_months["Period_Status"] == "Completed"
            ].copy()

            completed_months["Month"] = pd.to_datetime(
                completed_months["Month"]
            )

            completed_months = completed_months.tail(12)

            actual_forecast = pd.DataFrame({
                "Month": completed_months["Month"].tolist()
                + [
                    pd.to_datetime(
                        forecast["prediction_month"]
                    )
                ],
                "Sales": completed_months["Sales"].tolist()
                + [
                    forecast["predicted_sales"]
                ],
                "Type": ["Actual"] * len(completed_months)
                + ["Forecast"]
            })

            # Use an explicitly ordered categorical month axis so the
            # forecast is always labelled with its true month (e.g. Jan 2027).
            actual_forecast["Month_Label"] = (
                actual_forecast["Month"].dt.strftime("%b %Y")
            )
            month_order = actual_forecast["Month_Label"].tolist()

            forecast_chart = alt.Chart(
                actual_forecast
            ).mark_bar(
                cornerRadiusTopLeft=4,
                cornerRadiusTopRight=4
            ).encode(

                x=alt.X(
                    "Month_Label:N",
                    title="Month",
                    sort=month_order,
                    axis=alt.Axis(
                        labelAngle=-40,
                        labelOverlap=False,
                        labelLimit=110
                    )
                ),

                y=alt.Y(
                    "Sales:Q",
                    title="Sales Revenue",
                    scale=alt.Scale(zero=True),
                    axis=alt.Axis(format=",.0f")
                ),

                color=alt.Color(
                    "Type:N",
                    scale=alt.Scale(
                        domain=["Actual", "Forecast"],
                        range=["#2563EB", "#F59E0B"]
                    ),
                    legend=alt.Legend(title=None)
                ),

                tooltip=[
                    alt.Tooltip(
                        "Month_Label:N",
                        title="Month"
                    ),
                    alt.Tooltip(
                        "Sales:Q",
                        format=",.2f"
                    ),
                    "Type:N"
                ]

            ).properties(
                height=300
            )

            st.altair_chart(
                forecast_chart,
                use_container_width=True
            )

    st.info(
        "Forecast values are estimates generated from historical "
        "completed monthly sales. December 2026 was excluded "
        "from model training because it was incomplete."
    )

except Exception as error:

    st.error(
        f"Unable to load sales forecast: {error}"
    )


# =====================================================
# 14. AI SALES ASSISTANT
# =====================================================

render_html("""
<div class="chat-header">

    <div class="chat-heading">
        💬 AI Sales Assistant
    </div>

    <p class="chat-description">
        Ask questions about sales, products, profits and forecasts.
    </p>

</div>
""")

# Display chat history

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# User input

user_input = st.chat_input(
    "Ask about sales, profits, products or predictions..."
)

if st.session_state.selected_question:

    user_input = st.session_state.selected_question

    st.session_state.selected_question = None


# Process chatbot response

if user_input:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    with st.chat_message("user"):

        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner("Analyzing business data..."):

            try:

                answer = process_question(
                    user_input,
                    selected_year=year_argument
                )

                # Save Function Calling trace for this interaction
                st.session_state.last_function_trace = get_last_trace()

                st.markdown(answer)

            except Exception as error:

                answer = (
                    "Sorry, an error occurred while "
                    f"processing your question: {error}"
                )

                st.error(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )

# =====================================================
# 14.1 FUNCTION CALLING EXECUTION LOG
# =====================================================

if "last_function_trace" not in st.session_state:
    st.session_state.last_function_trace = []


with st.expander(
    "🔍 Function Calling Execution Log",
    expanded=False
):

    st.caption(
        "Audit trail showing how Qwen2.5 selected, "
        "validated and executed Python business functions."
    )

    trace = st.session_state.last_function_trace

    # =================================================
    # 1. EMPTY TRACE
    # =================================================

    if not trace:

        st.info(
            "No Function Calling execution has been recorded yet. "
            "Ask the AI Sales Assistant a data-related question."
        )

    else:

        # =============================================
        # 2. EXTRACT EXECUTION STEPS
        # =============================================

        tool_steps = [
            item for item in trace
            if item.get("step") == "tool_execution"
        ]

        summary_steps = [
            item for item in trace
            if item.get("step") == "request_summary"
        ]

        model_steps = [
            item for item in trace
            if item.get("step") == "model_tool_request"
        ]

        validation_steps = [
            item for item in trace
            if item.get("step") == "input_validation"
        ]

        response_steps = [
            item for item in trace
            if item.get("step") == "model_response"
        ]

        error_steps = [
            item for item in trace
            if item.get("step") == "chat_error"
        ]

        # =============================================
        # 3. CALCULATE EXECUTION STATISTICS
        # =============================================

        total_calls = len(tool_steps)

        successful_calls = sum(
            1 for item in tool_steps
            if item.get("status") == "success"
        )

        failed_calls = sum(
            1 for item in tool_steps
            if item.get("status") == "error"
        )

        # =============================================
        # 4. EXECUTION OVERVIEW
        # =============================================

        st.markdown("### Execution Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Function Calls",
            total_calls
        )

        col2.metric(
            "Successful Calls",
            successful_calls
        )

        col3.metric(
            "Failed Calls",
            failed_calls
        )

        # =============================================
        # 5. EXECUTION STATUS
        # =============================================

        if failed_calls > 0 or error_steps:

            st.error(
                "Execution completed with errors. "
                "Review the failed steps below."
            )

        elif total_calls > 0:

            st.success(
                "All executed Python functions completed successfully."
            )

        else:

            st.warning(
                "No Python function was executed for this request."
            )

        st.divider()

        # =============================================
        # 6. INPUT VALIDATION
        # =============================================

        st.markdown("### Input Validation")

        if validation_steps:

            for index, item in enumerate(
                validation_steps,
                start=1
            ):

                validation_status = item.get(
                    "status",
                    "unknown"
                )

                explicit_years = item.get(
                    "explicit_years",
                    []
                )

                forecast_intent = item.get(
                    "forecast_intent",
                    None
                )

                if validation_status == "success":

                    st.success(
                        f"Validation Step {index}: "
                        "Input validation passed."
                    )

                    st.caption(
                        f"Explicit years: {explicit_years}"
                    )

                    if forecast_intent is not None:

                        st.caption(
                            f"Forecast intent: {forecast_intent}"
                        )

                else:

                    st.error(
                        item.get(
                            "error",
                            "Input validation failed."
                        )
                    )

        else:

            st.info(
                "No input validation information available."
            )

        st.divider()

        # =============================================
        # 7. PYTHON FUNCTION EXECUTION DETAILS
        # =============================================

        st.markdown("### Python Function Execution")

        if not tool_steps:

            st.info(
                "The model did not execute any Python function "
                "for this request."
            )

        for index, item in enumerate(
            tool_steps,
            start=1
        ):

            function_name = item.get(
                "function",
                "Unknown function"
            )

            status = item.get(
                "status",
                "unknown"
            )

            duration = item.get(
                "duration_seconds",
                0
            )

            status_icon = (
                "✅" if status == "success"
                else "❌"
            )

            with st.container(border=True):

                # -------------------------------------
                # Function heading
                # -------------------------------------

                st.markdown(
                    f"**{status_icon} Function Call {index}: "
                    f"`{function_name}`**"
                )

                st.caption(
                    f"Round: {item.get('round', '-')}"
                    f" | Duration: {duration:.4f} seconds"
                )

                # -------------------------------------
                # Arguments
                # -------------------------------------

                st.markdown("**Function Arguments**")

                arguments = item.get(
                    "arguments",
                    {}
                )

                st.json(
                    arguments,
                    expanded=True
                )

                # -------------------------------------
                # Python result
                # -------------------------------------

                if status == "success":

                    st.markdown(
                        "**Python Function Result**"
                    )

                    result = item.get("result")

                    if result is not None:

                        st.json(
                            result,
                            expanded=False
                        )

                    else:

                        st.info(
                            "The function completed without "
                            "returning a displayable result."
                        )

                    st.success(
                        "Function executed successfully."
                    )

                else:

                    st.error(
                        "Function execution failed: "
                        + str(
                            item.get(
                                "error",
                                "Unknown execution error"
                            )
                        )
                    )

        st.divider()

        # =============================================
        # 8. MODEL EXECUTION STEPS
        # =============================================

        st.markdown("### Model Execution Steps")

        st.write(
            f"Number of model tool-request rounds: "
            f"**{len(model_steps)}**"
        )

        if model_steps:

            for index, item in enumerate(
                model_steps,
                start=1
            ):

                st.write(
                    f"Round {item.get('round', index)}: "
                    f"{item.get('tool_count', 0)} "
                    "tool request(s)"
                )

                st.caption(
                    f"Model processing time: "
                    f"{item.get('duration_seconds', 0):.4f} seconds"
                )

        else:

            st.info(
                "No model tool-request rounds were recorded."
            )

        # =============================================
        # 9. MODEL RESPONSE
        # =============================================

        st.divider()

        st.markdown("### Model Response")

        if response_steps:

            latest_response = response_steps[-1]

            st.success(
                "Qwen2.5 generated a response successfully."
            )

            st.caption(
                f"Round: {latest_response.get('round', '-')}"
                f" | Duration: "
                f"{latest_response.get('duration_seconds', 0):.4f} seconds"
            )

        elif error_steps:

            st.error(
                "The model encountered an error before "
                "generating a final response."
            )

            for item in error_steps:

                st.code(
                    item.get(
                        "error",
                        "Unknown model error"
                    )
                )

        else:

            st.info(
                "No final model response was recorded."
            )

        # =============================================
        # 10. REQUEST SUMMARY
        # =============================================

        st.divider()

        st.markdown("### Request Summary")

        if summary_steps:

            summary = summary_steps[-1]

            col1, col2 = st.columns(2)

            col1.metric(
                "Total Processing Time",
                (
                    f"{summary.get('total_duration_seconds', 0):.2f} s"
                )
            )

            col2.metric(
                "Total Tool Calls",
                summary.get("tool_calls", 0)
            )

            col3, col4 = st.columns(2)

            col3.metric(
                "Tool Execution Errors",
                summary.get("tool_errors", 0)
            )

            col4.metric(
                "Model Tool Rounds",
                summary.get("model_rounds", len(model_steps))
            )

        else:

            st.warning(
                "Request summary is unavailable."
            )


# =====================================================
# 15. FOOTER
# =====================================================

render_html("""
<div class="footer">

    <b>SALES INTELLIGENCE PLATFORM</b><br>

    BUSINESS ANALYSIS & MACHINE LEARNING PREDICTION<br>

    Built with Python · Streamlit · Pandas · Altair

</div>
""")
