"""
FinSphere AI - Personal Finance View
Comprehensive management of individual finances:
- Add and manage income and expenses
- AI auto-categorization
- Monthly budget tracking
- Savings goals with quick deposit
- Spending analytics & charts
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from finsphere.modules.personal import (
    get_personal_account,
    get_transactions,
    add_transaction,
    get_budgets,
    set_budget,
    get_savings_goals,
    add_savings_goal,
    contribute_to_goal,
    get_personal_analytics
)
from finsphere.modules.ai_engine import intelligent_categorize
from finsphere.ui.components import render_kpi_card, plot_category_donut, plot_budget_bars

def render_personal_view():
    st.markdown("## 💳 Personal Finance Management")
    st.caption("Manage daily spending, smart budgets, auto-categorized expenses, and goal progress.")
    
    account = get_personal_account("ACC-PERS-01")
    if not account:
        st.error("Personal account not found.")
        return
        
    analytics = get_personal_analytics("ACC-PERS-01")
    
    # 1. KPI Metric Bar
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Current Balance", f"₹{account['balance']:,.2f}", "Liquid Savings", "blue")
    with col2:
        render_kpi_card("Total Income (MTD)", f"₹{analytics['total_income']:,.2f}", "Salary & Freelance", "green")
    with col3:
        render_kpi_card("Total Expenses (MTD)", f"₹{analytics['total_expense']:,.2f}", "Living & Discretionary", "red")
    with col4:
        render_kpi_card("Net Monthly Savings", f"₹{analytics['net_savings']:,.2f}", f"Rate: {analytics['savings_rate_pct']}%", "yellow")

    st.markdown("---")
    
    # Tabs for Organization
    tab_tx, tab_budget, tab_goals, tab_analytics = st.tabs([
        "➕ Add & View Transactions", 
        "📊 Monthly Budgets", 
        "🎯 Savings Goals", 
        "📈 Spending Analytics"
    ])
    
    # --- TAB 1: Transactions ---
    with tab_tx:
        st.subheader("Add New Transaction")
        with st.form("add_tx_form", clear_on_submit=True):
            col_t1, col_t2, col_t3 = st.columns(3)
            with col_t1:
                desc = st.text_input("Description / Merchant", placeholder="e.g. Swiggy food delivery, Reliance Fresh")
                amount = st.number_input("Amount (₹)", min_value=1.0, max_value=1000000.0, value=500.0, step=50.0)
            with col_t2:
                tx_type = st.selectbox("Transaction Type", ["expense", "income"])
                payment_method = st.selectbox("Payment Method", ["UPI", "Card", "NetBanking", "Cash", "Bank Transfer"])
            with col_t3:
                category_options = [
                    "Auto-Detect (AI)", "Groceries", "Dining & Takeout", "Rent & Housing", 
                    "Utilities & Bills", "Transportation", "Entertainment", "Shopping", 
                    "Electronics", "Healthcare", "Education", "Investment & Trading", "Salary", "Freelance"
                ]
                selected_cat = st.selectbox("Category", category_options)
                counterparty = st.text_input("Counterparty / Store Name (Optional)", placeholder="e.g. Swiggy, Amazon")
                
            submitted = st.form_submit_button("Record Transaction ⚡", use_container_width=True)
            if submitted:
                if not desc.strip():
                    st.error("Please enter a valid description.")
                else:
                    cat_arg = None if selected_cat == "Auto-Detect (AI)" else selected_cat
                    result = add_transaction(
                        account_id="ACC-PERS-01",
                        description=desc,
                        amount=amount,
                        tx_type=tx_type,
                        category=cat_arg,
                        counterparty=counterparty,
                        payment_method=payment_method
                    )
                    st.success(f"Transaction recorded! Category: **{result['category']}** (AI Confidence: {int(result['confidence']*100)}%)")
                    st.rerun()

        st.markdown("### Transaction Ledger")
        txs = get_transactions("ACC-PERS-01", limit=100)
        if txs:
            df = pd.DataFrame(txs)[['date', 'description', 'category', 'amount', 'payment_method', 'status', 'is_suspicious', 'is_duplicate']]
            df['amount'] = df['amount'].apply(lambda x: f"+₹{x:,.2f}" if x > 0 else f"-₹{abs(x):,.2f}")
            df['flag'] = df.apply(lambda r: "⚠️ Duplicate" if r['is_duplicate'] else ("🚨 Suspicious" if r['is_suspicious'] else "✅ Verified"), axis=1)
            st.dataframe(df[['date', 'description', 'category', 'amount', 'payment_method', 'status', 'flag']], use_container_width=True, hide_index=True)
        else:
            st.info("No transactions logged yet.")

    # --- TAB 2: Budgets ---
    with tab_budget:
        st.subheader("Monthly Budget Allocations & Tracking")
        budgets = get_budgets("ACC-PERS-01")
        
        b_col1, b_col2 = st.columns([3, 2])
        with b_col1:
            fig_b = plot_budget_bars(budgets)
            st.plotly_chart(fig_b, use_container_width=True)
            
        with b_col2:
            st.markdown("#### Set or Adjust Category Budget")
            with st.form("set_budget_form"):
                cat_to_budget = st.selectbox("Category", [
                    "Groceries", "Dining & Takeout", "Rent & Housing", "Utilities & Bills", 
                    "Transportation", "Entertainment", "Shopping", "Healthcare", "Education"
                ])
                new_allocated = st.number_input("Monthly Limit (₹)", min_value=500.0, max_value=500000.0, value=10000.0, step=500.0)
                if st.form_submit_button("Save Budget Limit"):
                    set_budget("ACC-PERS-01", cat_to_budget, new_allocated)
                    st.success(f"Budget updated for {cat_to_budget} to ₹{new_allocated:,.0f}!")
                    st.rerun()
                    
        st.markdown("#### Budget Breakdown Table")
        if budgets:
            b_df = pd.DataFrame(budgets)[['category', 'allocated_amount', 'spent_amount']]
            b_df['remaining'] = b_df['allocated_amount'] - b_df['spent_amount']
            b_df['utilization'] = (b_df['spent_amount'] / b_df['allocated_amount'] * 100).round(1).astype(str) + "%"
            b_df['status'] = b_df.apply(lambda r: "🚨 Over Budget" if r['spent_amount'] > r['allocated_amount'] else "✅ On Track", axis=1)
            st.dataframe(b_df, use_container_width=True, hide_index=True)

    # --- TAB 3: Savings Goals ---
    with tab_goals:
        st.subheader("Savings Goals Portfolio")
        goals = get_savings_goals("ACC-PERS-01")
        
        g_col1, g_col2 = st.columns([3, 2])
        with g_col1:
            for g in goals:
                pct = min(1.0, g['current_amount'] / g['target_amount']) if g['target_amount'] > 0 else 0
                st.markdown(f"### {g['title']}")
                st.caption(f"Category: {g['category']} | Target Date: `{g['target_date']}`")
                st.progress(pct)
                col_amt, col_action = st.columns([2, 1])
                with col_amt:
                    st.markdown(f"**Saved**: ₹{g['current_amount']:,.0f} / ₹{g['target_amount']:,.0f} (`{pct*100:.1f}%`)")
                with col_action:
                    with st.popover("Deposit Funds 📥"):
                        deposit_amt = st.number_input(f"Amount (₹) for {g['title']}", min_value=100.0, max_value=account['balance'], value=1000.0, step=500.0)
                        if st.button(f"Confirm Deposit", key=f"btn_dep_{g['id']}"):
                            contribute_to_goal(g['id'], deposit_amt, "ACC-PERS-01")
                            st.success(f"Deposited ₹{deposit_amt:,.0f} into {g['title']}!")
                            st.rerun()
                st.markdown("---")
                
        with g_col2:
            st.markdown("#### Create New Savings Goal")
            with st.form("new_goal_form"):
                goal_title = st.text_input("Goal Title", placeholder="e.g. Electric Vehicle Fund")
                goal_target = st.number_input("Target Amount (₹)", min_value=1000.0, max_value=5000000.0, value=50000.0, step=1000.0)
                goal_date = st.date_input("Target Date")
                goal_cat = st.selectbox("Category", ["Safety & Emergency", "Technology", "Travel", "Vehicle", "Home", "General"])
                if st.form_submit_button("Create Goal"):
                    if goal_title.strip():
                        add_savings_goal("ACC-PERS-01", goal_title, goal_target, goal_date.strftime("%Y-%m-%d"), goal_cat)
                        st.success(f"Goal '{goal_title}' created!")
                        st.rerun()

    # --- TAB 4: Analytics ---
    with tab_analytics:
        st.subheader("Deep-Dive Personal Spending Analytics")
        a1, a2 = st.columns([1, 1])
        with a1:
            fig_don = plot_category_donut(analytics['category_spending'])
            st.plotly_chart(fig_don, use_container_width=True)
        with a2:
            st.markdown("#### Category Distribution Summary")
            cat_df = pd.DataFrame(list(analytics['category_spending'].items()), columns=["Category", "Total Spent (₹)"])
            cat_df = cat_df.sort_values(by="Total Spent (₹)", ascending=False)
            st.dataframe(cat_df, use_container_width=True, hide_index=True)
