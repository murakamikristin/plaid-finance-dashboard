import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

# --- CUSTOM STYLE ---
minimal_style = """
<style>
    /* Import Montserrat font from Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600&display=swap');
    @import url('https://fonts.googleapis.com/icon?family=Material+Icons');

    /* Target main app container */
    .stApp {
        background-color: #F7F7F7 !important;
    }

    /* Apply font to entire app */
    html, body, [class*="st-"], [class*="css-"] {
        font-family: 'Montserrat', sans-serif;
    }

    /* Style headers */
    h1, h2, h3 {
        font-family: 'Montserrat', sans-serif !important;
        font-weight: 600 !important;
        color: #31333F !important;
    }
    
    /* Specifically target the expander's arrow icon using a data attribute */
    [data-testid = "stExpander"] summary span {
        font-family: 'Material Icons' !important;
    }

    /* Customize Streamlit's specific components */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 40px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px;
        padding: 10px 12px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF;
        box-shadow: 0 1px 2px 0 rgba(0,0,0,0.5);
    }

    /* Style Plotly chart containers */
    [data-testid = "stPlotlyChart"] {
        background-color: #FFFFFF;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }

    st.PlotlyChart {
        position: relative !important;
    }

    /* Customize Plotly ModeBar */
    /* By default, make invisible & add fade in effect */
    .modebar {
        position: absolute !important;
        top: 10pm !important;
        right: 40px !important;
        opacity: 0;
        transition: opacity 0.3s ease-in-out !important}

    /* When user hovers over chart container, make modebar visible */
    .stPlotlyChart:hover .modebar {
        opacity: 1 !important;
    }

    /* Style ModeBar */
    .modebar-group {
        background-color: white !important;
        border: 1px solid #E0E0E0 !important;
        border-radius: 8px !important;
        height: 34px !important;
        line-height: 34px important!;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }

    /* Style ModeBar Icons */
    .modebar-btn path {
        fill: #6E6E6E !important;
    }

</style>
"""
st.markdown(minimal_style, unsafe_allow_html = True)

# --- ICONS & COLORS ---
# f"{CATEGORY_CONFIG[category]['icon']} {category}"
CATEGORY_CONFIG = {
    "Food & Dining" : {"icon" : "🍽️", "color" : "#B2C9AB"},
    "Shopping" : {"icon" : "🛒", "color" : "#C07869"},
    "Transportation" : {"icon" : "🚙", "color" : "#C6C6C6"},
    "Travel" : {"icon" : "✈️", "color" : "#A3B7C9"}
}

# --- LOAD TRANSACTION DATA ---
@st.cache_data
def load_data():
    conn = sqlite3.connect('transactions.db')
    df = pd.read_sql_query("SELECT * FROM transactions", conn)
    conn.close()
    df['date'] = pd.to_datetime(df['date'])
    return df

df = load_data()

# --- PREP DATA FOR CHARTS ---
# list categories to exclude from spend charts
exclude_categories = ['Transfer', 'Income/Deposits']

# filter df for only spend-related transactions
spend_df = df[~df['category'].isin(exclude_categories)]

# group by category and sum amounts for net spend
spend_by_category = spend_df.groupby('category')['amount'].sum()

# group by date and sum amounts
spend_by_date = spend_df.groupby('date')['amount'].sum()

# --- BUDGET (DYNAMIC) ---
# initialize budget values in session_state if DNE
if 'budgets' not in st.session_state:
    st.session_state.budgets = {
        "Food & Dining" : 500,
        "Shopping" : 300,
        "Transportation" : 150,
        "Travel" : 1000
}
# create collapsible container for budget inputs  
with st.expander("Click here to edit monthly budgets"):
    # loop thru budgets stored in session_state to create input fields
    # 'key' : links input to session_state variable
    # when user changes a budget, streamlit automatically updates st.session_state[category]
    for category, budget in st.session_state.budgets.items():
        new_budget = st.number_input(f"{category} Budget", value = budget, key = category)
        st.session_state.budgets[category] = new_budget

dynamic_budgets = st.session_state.budgets

def budget_ring(category, spend, budget, config):
    """Creates a minimal budget ring using HTML and SVG."""
    
    # --- 1. CALCULATIONS ---
    amount_left = budget - spend
    percent_spent = 0 if budget == 0 else min((spend / budget) * 100, 100)
    
    if spend > budget:
        status_color = "#E55451"
        amount_text = f"${abs(amount_left):.2f} over"
    else:
        status_color = config.get("color", "#000000")
        amount_text = f"${amount_left:.2f} left"

    circumference = 2 * 3.14159 * 45
    stroke_dashoffset = circumference * (1 - (percent_spent / 100))
    
    icon = config.get("icon", "💰")

    # --- 2. HTML & SVG STRUCTURE ---
    html_parts = [
        # main container for a single ring
        f'<div style="display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; width: 150px;">',
        # prevents text from wrapping
        f'    <div style="font-size: 0.9em; font-weight: 600; color: #31333F; margin-top: 10px; margin-bottom: 15px; white-space: nowrap; width: 100%; overflow: hidden;">',
        f'        <span style="vertical-align: middle;">{icon}</span>',
        f'        <span style="vertical-align: middle; margin-left: 8px;">{category}</span>',
        f'    </div>',
        # svg & amount left
        f'    <svg width="100" height="100" viewBox="0 0 100 100" style="transform: rotate(-90deg);">',
        f'        <circle cx="50" cy="50" r="45" fill="none" stroke="#E0E0E0" stroke-width="10" />',
        f'        <circle cx="50" cy="50" r="45" fill="none" stroke="{status_color}" stroke-width="10"',
        f'                stroke-dasharray="{circumference}"',
        f'                stroke-dashoffset="{stroke_dashoffset}"',
        f'                stroke-linecap="round" />',
        f'    </svg>',
        f'    <div style="font-size: 14px; font-weight: 600; color: #31333F; margin-top: 15px;">',
        f'        {amount_text}',
        f'    </div>',
        f'</div>'
    ]
    
    return "".join(html_parts)

# --- BUILD THE WEBPAGE ---
st.title("My Personal Finance Dashboard")

# implement tabs
tab1, tab2, tab3 = st.tabs(["Overview", "All Transactions", "Accounts"])

with tab1:
    st.header("Monthly Budgets")
    # rank/sort budget data by high to low percent spent
    budget_data = []
    for category, budget in st.session_state.budgets.items():
        if budget > 0:
            spend = spend_by_category.get(category, 0)
            percent_spent = (spend / budget) * 100
            budget_data.append({
                "category": category,
                "spend": spend,
                "budget": budget,
                "percent_spent": percent_spent
            })
    sorted_budgets = sorted(budget_data, key = lambda x: x["percent_spent"], reverse = True)

    cols = st.columns(len(sorted_budgets))

    for i, item in enumerate(sorted_budgets):
        with cols[i]:
            config = CATEGORY_CONFIG.get(item["category"], {})
            ring_html = budget_ring(item["category"], item["spend"], item["budget"], config)
            st.markdown(ring_html, unsafe_allow_html = True)

    # --- LINE CHART: CUMULATIVE SPEND VS BUDGET ---
    st.header("Spend Over Time")

    # create filter (categories)
    category_options = ["All"] + sorted(spend_df['category'].unique())
    selected_category = st.selectbox("Show spend for: ", category_options)

    if selected_category == "All":
        df_chart = spend_df.copy()
        title = "Total Cumulative Spend vs Budget"
        chart_budget = sum(st.session_state.budgets.values())
        line_color = "#8A9A5B"
    else:
        df_chart = spend_df[spend_df['category'] == selected_category].copy()
        title = f"Cumulative Spend for {selected_category}"
        chart_budget = st.session_state.budgets.get(selected_category, 0)
        line_color = CATEGORY_CONFIG.get(selected_category, {}).get("color", "#6E6E6E")

    daily_spend = df_chart.groupby(df_chart['date'].dt.date)['amount'].sum().reset_index()
    daily_spend = daily_spend.sort_values('date')
    daily_spend['cumulative_spend'] = daily_spend['amount'].cumsum()

    # create chart
    if len(daily_spend) < 2:
        st.info(f"Only one transaction found for {selected_category}. Showing total spend instead of a chart.")
        total_spend = daily_spend['cumulative_spend'].iloc[0]
        transaction_date = daily_spend['date'].iloc[0]
        formatted_date = transaction_date.strftime("%B %d, %Y")
        st.metric(
            label = f"Total Spend for {selected_category}", 
            value = f"${total_spend:,.2f}",
            delta = f"On {formatted_date}")
    else:
        fig = go.Figure()
            
        fig.add_trace(go.Scatter(
            x = daily_spend['date'],
            y = daily_spend['cumulative_spend'],
            mode = 'lines+markers',
            line = dict(color = line_color, width = 3),
            marker = dict(color = line_color, size = 4)
        ))

        # dotted budget line
        if chart_budget > 0:    
            fig.add_trace(go.Scatter(
                x = daily_spend['date'],
                y = [chart_budget] * len(daily_spend),
                mode = 'lines',
                name = 'Budget',
                line = dict(color = 'gray', width = 2, dash = 'dash')
            ))

        fig.update_layout(
            title = title, 
            xaxis_title = "Date", 
            yaxis_title = "Amount ($)",
            showlegend = False,
            paper_bgcolor = 'rgba(0,0,0,0)',
            plot_bgcolor = 'rgba(0,0,0,0)',
            margin = dict(l=20, r=50, t=60, b=20),
            modebar = dict(),
        )

        st.plotly_chart(fig, use_container_width = True)

        # create custom legend
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f'<div style="display: flex; align-items: center;">'
                        f'<div style="width: 20px; height: 3px; background-color: {line_color}; margin-right: 10px;"></div>'
                        f'<span>Cumulative Spend</span></div>', unsafe_allow_html = True
                        )
        with col2:
            st.markdown(f'<div style="display: flex; align-items: center;">'
                        f'<div style="width: 20px; height: 0; border-top: 2px dashed gray; margin-right:10px;"></div>'
                        f'<span>Budget</span></div>', 
                        unsafe_allow_html = True
                        )


with tab2:
    st.header("Transaction Details")
    st.dataframe(df)

with tab3:
    st.header("Accounts")    





