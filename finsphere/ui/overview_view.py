"""
FinSphere AI - Executive Overview Dashboard View
Provides the primary fintech command center: total balance, income, expenses,
budget utilization, savings goals progress, interactive charts, and recent activity.
"""

import streamlit as st
import pandas as pd
from finsphere.database.db import execute_query
from finsphere.ui.components import (
    render_kpi_card, 
    plot_cash_flow_timeline, 
    plot_category_donut, 
    plot_budget_bars
)
from finsphere.modules.personal import get_personal_analytics, get_budgets, get_savings_goals
from finsphere.modules.business import get_cash_flow_metrics

def render_overview():
    st.markdown("## 🌐 Executive Command Center")
    st.markdown("Consolidated multi-portfolio intelligence across **Personal**, **Family**, and **Small Business** accounts.")
    
    # 1. Fetch data
    accounts = execute_query("SELECT * FROM accounts")
    total_net_worth = sum(a['balance'] for a in accounts)
    
    pers_analytics = get_personal_analytics("ACC-PERS-01")
    biz_metrics = get_cash_flow_metrics("ACC-BIZ-01")
    
    total_income = pers_analytics['total_income'] + biz_metrics['total_sales']
    total_expenses = pers_analytics['total_expense'] + biz_metrics['total_expenses']
    net_savings = total_income - total_expenses
    
    # 2. Top Metric KPI Row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Total Ecosystem Balance", f"₹{total_net_worth:,.2f}", "Across 4 active accounts", "blue")
    with col2:
        render_kpi_card("Total Inflow (Income/Sales)", f"₹{total_income:,.2f}", "Personal + Business", "green")
    with col3:
        render_kpi_card("Total Outflow (Expenses)", f"₹{total_expenses:,.2f}", "Personal + Operations", "red")
    with col4:
        render_kpi_card("Net Capital Generated", f"₹{net_savings:,.2f}", f"Savings rate: {pers_analytics['savings_rate_pct']}%", "yellow")

    st.markdown("---")

    # 3. Interactive Charts Row
    chart_col1, chart_col2 = st.columns([3, 2])
    with chart_col1:
        # Cash Flow Timeline
        fig_cf = plot_cash_flow_timeline(biz_metrics['historical_daily_flows'])
        st.plotly_chart(fig_cf, use_container_width=True)
        
    with chart_col2:
        # Category spending Donut
        fig_donut = plot_category_donut(pers_analytics['category_spending'])
        st.plotly_chart(fig_donut, use_container_width=True)

    # 4. Budget Utilization & Savings Goals Progress
    b_col, g_col = st.columns(2)
    with b_col:
        st.subheader("📊 Monthly Budget Utilization")
        budgets = get_budgets("ACC-PERS-01")
        fig_budget = plot_budget_bars(budgets)
        st.plotly_chart(fig_budget, use_container_width=True)
        
    with g_col:
        st.subheader("🎯 Savings Goals Tracker")
        goals = get_savings_goals("ACC-PERS-01")
        if goals:
            for g in goals:
                pct = min(1.0, g['current_amount'] / g['target_amount']) if g['target_amount'] > 0 else 0
                st.markdown(f"**{g['title']}** — Target: ₹{g['target_amount']:,.0f} by `{g['target_date']}`")
                st.progress(pct)
                st.caption(f"Saved: ₹{g['current_amount']:,.0f} ({pct*100:.1f}%) | Remaining: ₹{max(0.0, g['target_amount'] - g['current_amount']):,.0f}")
                st.markdown("<div style='margin-bottom: 12px;'></div>", unsafe_allow_html=True)
        else:
            st.info("No savings goals currently created.")

    st.markdown("---")

    # 5. Live AI Financial Alerts Banner & Recent Transactions
    st.subheader("🤖 Active AI Financial Intelligence Alerts")
    alerts = execute_query("SELECT * FROM ai_alerts WHERE status = 'active' ORDER BY created_at DESC LIMIT 4")
    if alerts:
        a_cols = st.columns(len(alerts))
        for idx, alt in enumerate(alerts):
            with a_cols[idx]:
                sev = alt['severity']
                pill_class = f"pill-{sev}"
                st.markdown(f"""
                <div style="background-color: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 14px; min-height: 140px;">
                    <span class="ai-pill {pill_class}">{sev.upper()}</span>
                    <h5 style="margin-top: 8px; margin-bottom: 4px; color: #f8fafc; font-size: 0.95rem;">{alt['title']}</h5>
                    <p style="font-size: 0.8rem; color: #94a3b8; line-height: 1.3;">{alt['message'][:110]}...</p>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.success("All systems optimal. No suspicious or duplicate alerts detected.")

    st.markdown("---")

    # 6. Recent Ecosystem Transactions Table
    st.subheader("📜 Recent Transactions (Ecosystem-Wide)")
    tx_df = pd.DataFrame(execute_query("""
        SELECT t.date, a.name as account, t.description, t.category, t.amount, t.payment_method, t.status 
        FROM transactions t 
        JOIN accounts a ON t.account_id = a.id 
        ORDER BY t.date DESC LIMIT 10
    """))
    if not tx_df.empty:
        # Format amount with currency
        tx_df['amount'] = tx_df['amount'].apply(lambda x: f"+₹{x:,.2f}" if x > 0 else f"-₹{abs(x):,.2f}")
        st.dataframe(tx_df, use_container_width=True, hide_index=True)
    else:
        st.info("No transactions logged yet.")
