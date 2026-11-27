"""
FinSphere AI - Reusable Fintech UI Components & Plotly Visualizations
Provides polished CSS styling, KPI metric cards, and responsive Plotly charts.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Any

# Custom Fintech CSS
FINTECH_CSS = """
<style>
    /* Metric Card Styling */
    .metric-container {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px 22px;
        margin-bottom: 14px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }
    .metric-title {
        color: #94a3b8;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
    }
    .metric-value {
        color: #f8fafc;
        font-size: 1.8rem;
        font-weight: 700;
    }
    .metric-sub {
        font-size: 0.82rem;
        margin-top: 4px;
    }
    .badge-green {
        color: #10b981;
        font-weight: 600;
    }
    .badge-red {
        color: #f43f5e;
        font-weight: 600;
    }
    .badge-yellow {
        color: #f59e0b;
        font-weight: 600;
    }
    .badge-blue {
        color: #38bdf8;
        font-weight: 600;
    }
    
    /* Card Container */
    .fintech-card {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
    }
    
    /* Alert Pill */
    .ai-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    .pill-critical { background-color: rgba(244, 63, 94, 0.2); color: #fb7185; border: 1px solid #f43f5e; }
    .pill-high { background-color: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid #f59e0b; }
    .pill-medium { background-color: rgba(56, 189, 248, 0.2); color: #7dd3fc; border: 1px solid #38bdf8; }
    .pill-low { background-color: rgba(16, 185, 129, 0.2); color: #6ee7b7; border: 1px solid #10b981; }
</style>
"""

def inject_custom_css():
    st.markdown(FINTECH_CSS, unsafe_allow_html=True)

def render_kpi_card(title: str, value: str, subtext: str = "", badge_type: str = "green"):
    color_class = f"badge-{badge_type}"
    html = f"""
    <div class="metric-container">
        <div class="metric-title">{title}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-sub {color_class}">{subtext}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def plot_cash_flow_timeline(daily_flows: List[tuple]) -> go.Figure:
    """Plots interactive Cash Flow Timeline with Inflows & Outflows."""
    if not daily_flows:
        fig = go.Figure()
        fig.add_annotation(text="No transaction history available", showarrow=False)
        return fig
        
    dates = [x[0] for x in daily_flows]
    inflows = [max(0.0, x[1]) for x in daily_flows]
    outflows = [abs(min(0.0, x[1])) for x in daily_flows]
    net_flows = [x[1] for x in daily_flows]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=dates, y=inflows, name="Cash Inflow (Income)", 
        marker_color="#10b981", opacity=0.85
    ))
    fig.add_trace(go.Bar(
        x=dates, y=outflows, name="Cash Outflow (Expense)", 
        marker_color="#f43f5e", opacity=0.85
    ))
    fig.add_trace(go.Scatter(
        x=dates, y=net_flows, name="Net Daily Flow",
        mode="lines+markers", line=dict(color="#38bdf8", width=2.5),
        marker=dict(size=6)
    ))
    
    fig.update_layout(
        title="Daily Cash Flow Activity (Inflows vs Outflows)",
        barmode="group",
        height=360,
        margin=dict(l=20, r=20, t=45, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="#334155"),
        yaxis=dict(showgrid=True, gridcolor="#334155", title="INR (₹)")
    )
    return fig

def plot_category_donut(category_data: Dict[str, float]) -> go.Figure:
    """Plots clean Donut chart for spending by category."""
    if not category_data:
        fig = go.Figure()
        fig.add_annotation(text="No category spending data", showarrow=False)
        return fig
        
    labels = list(category_data.keys())
    values = list(category_data.values())
    
    colors = ["#38bdf8", "#818cf8", "#c084fc", "#f472b6", "#fb7185", "#f59e0b", "#34d399", "#a3e635"]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=colors),
        textinfo="percent+label",
        hoverinfo="label+value+percent"
    )])
    
    fig.update_layout(
        title="Expense Breakdown by Category",
        height=360,
        margin=dict(l=10, r=10, t=45, b=10),
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)"
    )
    return fig

def plot_budget_bars(budgets: List[Dict[str, Any]]) -> go.Figure:
    """Plots horizontal comparison bars for allocated vs actual spend."""
    if not budgets:
        fig = go.Figure()
        fig.add_annotation(text="No active budgets found", showarrow=False)
        return fig
        
    categories = [b['category'] for b in budgets]
    allocated = [b['allocated_amount'] for b in budgets]
    spent = [b['spent_amount'] for b in budgets]
    
    # Color code over budget categories
    colors = ["#f43f5e" if s > a else "#10b981" for s, a in zip(spent, allocated)]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=categories, x=allocated, name="Budget Cap",
        orientation='h', marker_color="#475569", opacity=0.6
    ))
    fig.add_trace(go.Bar(
        y=categories, x=spent, name="Actual Spent",
        orientation='h', marker=dict(color=colors)
    ))
    
    fig.update_layout(
        title="Budget Utilization vs Limit",
        barmode="overlay",
        height=340,
        margin=dict(l=20, r=20, t=45, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="#334155", title="INR (₹)"),
        yaxis=dict(showgrid=False)
    )
    return fig

def plot_forecast_chart(historical_daily: List[tuple], forecast_30d: List[Dict[str, Any]], current_balance: float) -> go.Figure:
    """Plots historical balance and statistical 30-day forecast with confidence bands."""
    fig = go.Figure()
    
    # 1. Historical running balance
    if historical_daily:
        hist_dates = [h[0] for h in historical_daily]
        hist_balances = []
        running = current_balance - sum(h[1] for h in historical_daily)
        for h in historical_daily:
            running += h[1]
            hist_balances.append(running)
            
        fig.add_trace(go.Scatter(
            x=hist_dates, y=hist_balances, name="Historical Balance",
            mode="lines+markers", line=dict(color="#94a3b8", width=2),
            marker=dict(size=4)
        ))
        
    # 2. Forecast Line & Confidence Interval
    if forecast_30d:
        fc_dates = [f['date'] for f in forecast_30d]
        fc_projected = [f['projected_balance'] for f in forecast_30d]
        fc_upper = [f['upper_bound'] for f in forecast_30d]
        fc_lower = [f['lower_bound'] for f in forecast_30d]
        
        # Upper Bound (transparent fill)
        fig.add_trace(go.Scatter(
            x=fc_dates, y=fc_upper, name="95% Confidence Upper",
            mode="lines", line=dict(width=0), showlegend=False
        ))
        # Lower Bound with fill
        fig.add_trace(go.Scatter(
            x=fc_dates, y=fc_lower, name="95% Confidence Band",
            mode="lines", line=dict(width=0), fill='tonexty',
            fillcolor='rgba(56, 189, 248, 0.15)', showlegend=True
        ))
        # Mean projection line
        fig.add_trace(go.Scatter(
            x=fc_dates, y=fc_projected, name="Projected Balance (30-Day Trend)",
            mode="lines+markers", line=dict(color="#38bdf8", width=3, dash="dash"),
            marker=dict(size=5)
        ))
        
    fig.update_layout(
        title="30-Day Cash Flow Forecast (Statistical Trend & 95% Confidence Interval)",
        height=380,
        margin=dict(l=20, r=20, t=45, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="#334155"),
        yaxis=dict(showgrid=True, gridcolor="#334155", title="INR (₹)")
    )
    return fig
