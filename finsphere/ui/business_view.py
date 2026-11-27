"""
FinSphere AI - Small Business Finance View
Complete enterprise financial dashboard for SMBs:
- Revenue & sales tracking
- Inventory expenses, valuation, and low-stock reorder triggers
- Pending payments management (Receivables & Payables with aging)
- Cash-flow monitoring & 30-Day statistical forecasting with confidence intervals
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from finsphere.modules.business import (
    get_business_account,
    get_cash_flow_metrics,
    record_sale,
    record_inventory_expense,
    get_inventory_items,
    get_invoices,
    create_invoice,
    mark_invoice_paid,
    get_business_transactions
)
from finsphere.ui.components import render_kpi_card, plot_forecast_chart, plot_cash_flow_timeline

def render_business_view():
    st.markdown("## 🏢 Small Business Finance & Cash-Flow Engine")
    st.caption("Cash-flow forecasting, sales analytics, inventory tracking, and pending receivables.")

    account = get_business_account("ACC-BIZ-01")
    if not account:
        st.error("Business account not found.")
        return

    metrics = get_cash_flow_metrics("ACC-BIZ-01")

    # 1. Top KPI Row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Business Cash Reserves", f"₹{metrics['current_balance']:,.2f}", "Operating Liquidity", "blue")
    with col2:
        render_kpi_card("Gross Sales Revenue", f"₹{metrics['total_sales']:,.2f}", "Client & Retainers", "green")
    with col3:
        render_kpi_card("Pending Receivables", f"₹{metrics['pending_receivables']:,.2f}", f"Overdue: ₹{metrics['overdue_receivables']:,.0f}", "yellow" if metrics['overdue_receivables'] == 0 else "red")
    with col4:
        render_kpi_card("Net Operating Profit", f"₹{metrics['net_profit']:,.2f}", f"Expenses: ₹{metrics['total_expenses']:,.0f}", "green" if metrics['net_profit'] >= 0 else "red")

    st.markdown("---")

    # Tabs
    tab_forecast, tab_invoices, tab_inventory, tab_sales = st.tabs([
        "🔮 Cash Flow & 30-Day Forecast", 
        "📑 Invoices & Pending Payments", 
        "📦 Inventory & Stock Expenses", 
        "💰 Record Sales & Expenses"
    ])

    # --- TAB 1: Cash Flow & Forecast ---
    with tab_forecast:
        st.subheader("Cash-Flow Monitoring & Predictive Runway")
        st.caption("Forecast uses linear trend regression and moving-average extrapolation on actual historical cash inflows and outflows.")
        
        fig_fc = plot_forecast_chart(
            metrics['historical_daily_flows'], 
            metrics['forecast_30d'], 
            metrics['current_balance']
        )
        st.plotly_chart(fig_fc, use_container_width=True)
        
        # Forecast Summary Metrics
        if metrics['forecast_30d']:
            end_proj = metrics['forecast_30d'][-1]['projected_balance']
            diff = end_proj - metrics['current_balance']
            color = "green" if diff >= 0 else "red"
            sign = "+" if diff >= 0 else ""
            st.info(f"**30-Day Outlook**: Projected balance is **₹{end_proj:,.2f}** ({sign}₹{diff:,.2f} net drift over the next month). Upper 95% band: ₹{metrics['forecast_30d'][-1]['upper_bound']:,.2f} | Lower 95% band: ₹{metrics['forecast_30d'][-1]['lower_bound']:,.2f}")

    # --- TAB 2: Invoices & Pending Payments ---
    with tab_invoices:
        st.subheader("Pending Invoices & Bills Management")
        inv_col1, inv_col2 = st.columns([3, 2])
        
        with inv_col1:
            st.markdown("#### Outstanding Invoices")
            invoices = get_invoices("ACC-BIZ-01")
            if invoices:
                for inv in invoices:
                    status_color = "#f43f5e" if inv['status'] == "overdue" else ("#f59e0b" if inv['status'] == "pending" else "#10b981")
                    type_label = "RECEIVABLE (INCOMING)" if inv['type'] == "receivable" else "PAYABLE (OUTGOING)"
                    
                    with st.container():
                        st.markdown(f"""
                        <div style="background-color: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 14px; margin-bottom: 10px;">
                            <div style="display: flex; justify-content: space-between;">
                                <b>{inv['invoice_number']} — {inv['client_name']}</b>
                                <span style="font-weight: 700; color: {status_color}; font-size: 1.1rem;">₹{inv['amount']:,.2f}</span>
                            </div>
                            <div style="font-size: 0.8rem; color: #94a3b8; margin-top: 4px;">
                                Type: <b>{type_label}</b> | Due: <code>{inv['due_date']}</code> | Status: <b style="color: {status_color};">{inv['status'].upper()}</b>
                            </div>
                            <div style="font-size: 0.8rem; color: #cbd5e1; margin-top: 2px;">{inv['description']}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if inv['status'] in ('pending', 'overdue'):
                            action_label = "Mark Received & Deposit 💰" if inv['type'] == 'receivable' else "Settle & Pay Bill 💳"
                            if st.button(action_label, key=f"btn_pay_{inv['id']}"):
                                mark_invoice_paid(inv['id'])
                                st.success(f"Invoice {inv['invoice_number']} resolved and posted to ledger!")
                                st.rerun()
            else:
                st.info("No invoices found.")
                
        with inv_col2:
            st.markdown("#### Create New Invoice")
            with st.form("create_inv_form"):
                inv_num = st.text_input("Invoice / Bill #", value=f"INV-2026-{datetime.now().strftime('%M%S')}")
                client = st.text_input("Client / Vendor Name", placeholder="e.g. Acme Corp")
                inv_amt = st.number_input("Amount (₹)", min_value=100.0, max_value=5000000.0, value=50000.0, step=5000.0)
                inv_type = st.selectbox("Invoice Type", ["receivable", "payable"])
                due_d = st.date_input("Due Date", value=datetime.now() + timedelta(days=15))
                inv_desc = st.text_input("Description", placeholder="e.g. Milestone 2 Deliverables")
                
                if st.form_submit_button("Issue Invoice 📤"):
                    if client.strip():
                        create_invoice(
                            account_id="ACC-BIZ-01",
                            invoice_number=inv_num,
                            client_name=client,
                            amount=inv_amt,
                            due_date=due_d.strftime("%Y-%m-%d"),
                            inv_type=inv_type,
                            description=inv_desc
                        )
                        st.success("Invoice created successfully!")
                        st.rerun()

    # --- TAB 3: Inventory ---
    with tab_inventory:
        st.subheader("Inventory Valuation & Reorder Triggers")
        items = get_inventory_items("ACC-BIZ-01")
        total_inv_value = sum(i['quantity'] * i['unit_cost'] for i in items)
        st.caption(f"Total Current Inventory Valuation: **₹{total_inv_value:,.2f}** across {len(items)} SKU types.")
        
        inv_c1, inv_c2 = st.columns([3, 2])
        with inv_c1:
            st.markdown("#### Current SKU Stock Levels")
            if items:
                df_inv = pd.DataFrame(items)[['item_name', 'category', 'quantity', 'unit_cost', 'reorder_level', 'last_restocked']]
                df_inv['total_value'] = df_inv['quantity'] * df_inv['unit_cost']
                df_inv['stock_status'] = df_inv.apply(
                    lambda r: "⚠️ LOW STOCK (Reorder)" if r['quantity'] <= r['reorder_level'] else "✅ Optimal", 
                    axis=1
                )
                st.dataframe(df_inv, use_container_width=True, hide_index=True)
            else:
                st.info("No inventory items found.")
                
        with inv_c2:
            st.markdown("#### Restock / Purchase Inventory")
            with st.form("restock_form"):
                item_name = st.text_input("SKU / Item Name", placeholder="e.g. Edge AI Gateway Node v2")
                item_cat = st.selectbox("Category", ["Hardware", "Sensors", "Electrical", "Accessories"])
                qty = st.number_input("Quantity", min_value=1, max_value=10000, value=20, step=5)
                unit_cost = st.number_input("Unit Cost (₹)", min_value=10.0, max_value=500000.0, value=2500.0, step=100.0)
                supplier = st.text_input("Supplier / Vendor Name", placeholder="e.g. Silico Components")
                
                if st.form_submit_button("Record Purchase & Restock 📦"):
                    if item_name.strip() and supplier.strip():
                        record_inventory_expense(
                            account_id="ACC-BIZ-01",
                            item_name=item_name,
                            category=item_cat,
                            quantity=qty,
                            unit_cost=unit_cost,
                            supplier_name=supplier
                        )
                        st.success(f"Restocked {qty}x {item_name}! Expense logged.")
                        st.rerun()

    # --- TAB 4: Sales Ledger ---
    with tab_sales:
        st.subheader("Record Client Sales & Review Ledger")
        with st.form("record_sale_form"):
            s_c1, s_c2, s_c3 = st.columns(3)
            with s_c1:
                sale_client = st.text_input("Client Name", placeholder="e.g. Global Logistics Corp")
                sale_amt = st.number_input("Revenue Amount (₹)", min_value=100.0, max_value=10000000.0, value=75000.0, step=5000.0)
            with s_c2:
                sale_cat = st.selectbox("Revenue Stream", ["Client Revenue", "SaaS Revenue", "Consulting", "Licensing"])
                sale_method = st.selectbox("Payment Mode", ["Bank Transfer", "Wire Transfer", "UPI", "Cheque"])
            with s_c3:
                sale_desc = st.text_input("Description / Deliverable", placeholder="e.g. Phase 1 API integration")
                
            if st.form_submit_button("Record Sale & Update Balance 💰"):
                if sale_client.strip():
                    record_sale(
                        account_id="ACC-BIZ-01",
                        client_name=sale_client,
                        amount=sale_amt,
                        description=sale_desc,
                        category=sale_cat,
                        payment_method=sale_method
                    )
                    st.success(f"Sale of ₹{sale_amt:,.2f} recorded and credited to business balance!")
                    st.rerun()
                    
        st.markdown("#### Business Transaction Ledger")
        b_txs = get_business_transactions("ACC-BIZ-01", limit=50)
        if b_txs:
            df_btx = pd.DataFrame(b_txs)[['date', 'description', 'category', 'amount', 'counterparty', 'payment_method', 'status']]
            df_btx['amount'] = df_btx['amount'].apply(lambda x: f"+₹{x:,.2f}" if x > 0 else f"-₹{abs(x):,.2f}")
            st.dataframe(df_btx, use_container_width=True, hide_index=True)
