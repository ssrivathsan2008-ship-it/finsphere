"""
FinSphere AI - Family Finance View
Implements:
- Parent & Teenager account balance visibility
- Allowance disbursement & configuration
- Spending limit enforcement
- Teen transaction request simulator
- Parent Approval Queue with Accept/Reject actions and notes
"""

import streamlit as st
import pandas as pd
from finsphere.modules.family import (
    get_family_accounts,
    update_spending_limit,
    update_monthly_allowance,
    disburse_allowance,
    request_teen_transaction,
    get_pending_approvals,
    review_approval
)
from finsphere.database.db import execute_query
from finsphere.ui.components import render_kpi_card

def render_family_view():
    st.markdown("## 👨‍👩‍👧 Family Finance & Allowance Ecosystem")
    st.caption("Empowering teenagers with financial literacy while maintaining parental oversight, limits, and approvals.")

    accounts = get_family_accounts()
    parent = accounts['parent']
    teen = accounts['teen']
    
    if not parent or not teen:
        st.error("Family accounts not properly configured.")
        return

    # 1. Accounts Dual-Card Banner
    col_p, col_t = st.columns(2)
    with col_p:
        st.markdown("### 👔 Parent Account: " + parent['name'])
        render_kpi_card("Parent Liquid Balance", f"₹{parent['balance']:,.2f}", "Primary Family Account", "blue")
        
    with col_t:
        st.markdown("### 🎒 Teenager Account: " + teen['name'])
        render_kpi_card(
            "Teenager Available Balance", 
            f"₹{teen['balance']:,.2f}", 
            f"Monthly Allowance: ₹{teen['monthly_allowance']:,.0f} | Max Limit: ₹{teen['spending_limit']:,.0f}", 
            "green" if teen['balance'] > 1000 else "yellow"
        )

    st.markdown("---")

    # Tabs for Parent vs Teen Operations
    tab_approval, tab_allowance, tab_teen_sim, tab_history = st.tabs([
        "🛡️ Parent Approval Queue", 
        "💵 Allowance & Limit Controls", 
        "📱 Teen Transaction Simulator",
        "📜 Family Audit Trail"
    ])

    # --- TAB 1: Parent Approval Queue ---
    with tab_approval:
        st.subheader("Pending Transaction Approval Requests")
        approvals = get_pending_approvals(parent['id'])
        
        if approvals:
            st.warning(f"You have **{len(approvals)}** transaction request(s) awaiting your decision.")
            for appr in approvals:
                with st.container():
                    st.markdown(f"""
                    <div style="background-color: #1e293b; border: 1px solid #475569; border-radius: 10px; padding: 18px; margin-bottom: 14px;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span style="font-size: 1.15rem; font-weight: 700; color: #f8fafc;">{appr['description']}</span>
                            <span style="font-size: 1.25rem; font-weight: 800; color: #38bdf8;">₹{appr['amount']:,.2f}</span>
                        </div>
                        <div style="color: #94a3b8; font-size: 0.85rem; margin-top: 4px;">
                            Category: <b>{appr['category']}</b> | Requested: <code>{appr['requested_at']}</code>
                        </div>
                        <div style="color: #f59e0b; font-size: 0.82rem; margin-top: 4px;">
                            ⚠️ Exceeds teen spending limit of ₹{teen['spending_limit']:,.0f}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    c_act1, c_act2, c_notes = st.columns([1, 1, 2])
                    with c_notes:
                        notes = st.text_input("Parent Decision Notes (Optional)", key=f"notes_{appr['id']}", placeholder="e.g. Approved for school project")
                    with c_act1:
                        if st.button("✅ Approve", key=f"btn_app_{appr['id']}", type="primary", use_container_width=True):
                            review_approval(appr['id'], "approved", notes)
                            st.success(f"Approved transaction for ₹{appr['amount']:,.2f}!")
                            st.rerun()
                    with c_act2:
                        if st.button("❌ Reject", key=f"btn_rej_{appr['id']}", use_container_width=True):
                            review_approval(appr['id'], "rejected", notes)
                            st.error(f"Rejected transaction.")
                            st.rerun()
                    st.markdown("<hr style='border: 0.5px solid #334155;'>", unsafe_allow_html=True)
        else:
            st.success("🎉 No pending approvals. All teen transactions are within limits or resolved.")

    # --- TAB 2: Allowance & Limits ---
    with tab_allowance:
        st.subheader("Manage Allowance & Guardrails")
        col_all1, col_all2 = st.columns(2)
        
        with col_all1:
            st.markdown("#### Instant Allowance Disbursal")
            with st.form("disburse_form"):
                disb_amount = st.number_input("Disbursal Amount (₹)", min_value=100.0, max_value=50000.0, value=teen['monthly_allowance'], step=500.0)
                if st.form_submit_button("Transfer to Teen Account 🚀"):
                    if parent['balance'] >= disb_amount:
                        disburse_allowance(parent['id'], teen['id'], disb_amount)
                        st.success(f"Transferred ₹{disb_amount:,.2f} allowance to {teen['name']}!")
                        st.rerun()
                    else:
                        st.error("Insufficient parent account balance.")
                        
        with col_all2:
            st.markdown("#### Adjust Spending Limits")
            with st.form("limit_form"):
                new_limit = st.number_input("Max Per-Transaction Limit (₹)", min_value=100.0, max_value=25000.0, value=teen['spending_limit'], step=100.0)
                new_monthly = st.number_input("Default Monthly Allowance (₹)", min_value=500.0, max_value=50000.0, value=teen['monthly_allowance'], step=500.0)
                if st.form_submit_button("Update Guardrails 🛡️"):
                    update_spending_limit(teen['id'], new_limit)
                    update_monthly_allowance(teen['id'], new_monthly)
                    st.success("Guardrails updated successfully!")
                    st.rerun()

    # --- TAB 3: Teen Simulator ---
    with tab_teen_sim:
        st.subheader("Teen Purchase Simulator")
        st.caption("Test how purchases below the limit are auto-approved, while purchases above trigger the approval gate.")
        
        with st.form("teen_spend_sim"):
            sim_item = st.text_input("Item / Store Description", value="Nike Running Sneakers")
            sim_amt = st.number_input("Amount (₹)", min_value=10.0, max_value=50000.0, value=2500.0, step=100.0)
            sim_cat = st.selectbox("Category", ["Shopping", "Dining & Takeout", "Entertainment", "Electronics", "Education"])
            
            sim_submit = st.form_submit_button("Simulate Purchase 💳")
            if sim_submit:
                approved_now, msg, req_id = request_teen_transaction(
                    teen_account_id=teen['id'],
                    parent_account_id=parent['id'],
                    amount=sim_amt,
                    description=sim_item,
                    category=sim_cat
                )
                if approved_now:
                    st.success(f"✅ {msg}")
                else:
                    st.warning(f"⏳ {msg} (Request ID: {req_id})")
                st.rerun()

    # --- TAB 4: History ---
    with tab_history:
        st.subheader("Family Transaction & Approval History")
        hist_df = pd.DataFrame(execute_query("""
            SELECT requested_at, description, category, amount, status, reviewed_at, parent_notes 
            FROM family_approvals 
            WHERE teen_account_id = ? 
            ORDER BY requested_at DESC
        """, (teen['id'],)))
        if not hist_df.empty:
            hist_df['amount'] = hist_df['amount'].apply(lambda x: f"₹{x:,.2f}")
            st.dataframe(hist_df, use_container_width=True, hide_index=True)
        else:
            st.info("No approval records yet.")
