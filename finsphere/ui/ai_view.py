"""
FinSphere AI - Financial Intelligence Center View
Interactive dashboard for:
- Suspicious Transaction & Outlier Detection (Z-Score & Heuristics)
- Duplicate Transaction Detector (Time-window & NLP match)
- 50/30/20 Financial Health Diagnosis
- Spending Pattern & Recurring Subscription Miner
- Real-time Intelligent Categorizer Playground
- Personalized Financial Recommendations
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from finsphere.database.db import execute_query
from finsphere.modules.ai_engine import (
    intelligent_categorize,
    detect_duplicates,
    detect_anomalies,
    analyze_spending_patterns,
    generate_financial_recommendations
)
from finsphere.modules.personal import get_personal_analytics
from finsphere.ui.components import render_kpi_card

def render_ai_view():
    st.markdown("## 🤖 AI Financial Intelligence Center")
    st.caption("Machine-learning heuristics, statistical anomaly detection, and actionable financial advisory.")

    # Fetch transactions for personal and business
    pers_txs = execute_query("SELECT * FROM transactions WHERE account_id = 'ACC-PERS-01'")
    pers_analytics = get_personal_analytics("ACC-PERS-01")
    
    # Run intelligence algorithms
    duplicates = detect_duplicates(pers_txs, hours_window=48)
    anomalies = detect_anomalies(pers_txs)
    patterns = analyze_spending_patterns(pers_txs)
    recommendations = generate_financial_recommendations(
        pers_analytics['total_income'],
        pers_analytics['total_expense'],
        pers_analytics['category_spending'],
        145000.0  # current liquid reserve
    )

    # Top KPI summary
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Duplicate Charges Flagged", str(len(duplicates)), "Potential double billings", "yellow" if duplicates else "green")
    with col2:
        render_kpi_card("Statistical Anomalies", str(len(anomalies)), "Outliers (Z-Score > 2.0)", "red" if anomalies else "green")
    with col3:
        render_kpi_card("Active Subscriptions", str(len(patterns['subscriptions'])), "Recurring automated bills", "blue")
    with col4:
        render_kpi_card("AI Recommendations", str(len(recommendations)), "50/30/20 rule & budget tips", "yellow")

    st.markdown("---")

    # Tabs
    tab_anomalies, tab_dups, tab_health, tab_subscriptions, tab_playground = st.tabs([
        "🚨 Anomaly & Fraud Guard", 
        "🔍 Duplicate Detection", 
        "💡 Recommendations & 50/30/20", 
        "🔁 Recurring Patterns", 
        "⚡ AI Categorizer Playground"
    ])

    # --- TAB 1: Anomalies ---
    with tab_anomalies:
        st.subheader("Statistical Outlier & High-Risk Transaction Monitor")
        st.caption("Identifies transactions deviating by more than 2.0 standard deviations from the user's spending baseline, unusual nocturnal hours, or high-risk counterparty entities.")
        
        if anomalies:
            for a in anomalies:
                tx = a['transaction']
                sev = a['severity']
                pill_class = f"pill-{sev}"
                
                st.markdown(f"""
                <div style="background-color: #1e293b; border-left: 5px solid {'#f43f5e' if sev=='critical' else '#f59e0b'}; border-radius: 8px; padding: 16px; margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-size: 1.1rem; font-weight: 700; color: #f8fafc;">{tx['description']}</span>
                        <span style="font-size: 1.2rem; font-weight: 800; color: #f43f5e;">₹{a['amount']:,.2f}</span>
                    </div>
                    <div style="margin-top: 6px;">
                        <span class="ai-pill {pill_class}">{sev.upper()}</span>
                        <span style="color: #94a3b8; font-size: 0.82rem; margin-left: 8px;">Date: {tx['date']} | Z-Score: <b>{a['z_score']}</b></span>
                    </div>
                    <ul style="color: #cbd5e1; font-size: 0.85rem; margin-top: 8px; margin-bottom: 0;">
                        {"".join(f"<li>{r}</li>" for r in a['reasons'])}
                    </ul>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("No anomalies detected across recent transactions.")

    # --- TAB 2: Duplicate Detection ---
    with tab_dups:
        st.subheader("Automated Duplicate Billing Detection")
        st.caption("Detects charges with identical/near amounts, matching merchants, occurring within a 48-hour time window.")
        
        if duplicates:
            for d in duplicates:
                st.markdown(f"""
                <div style="background-color: #1e293b; border: 1px solid #f59e0b; border-radius: 8px; padding: 16px; margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between;">
                        <span style="font-size: 1.05rem; font-weight: 700; color: #f8fafc;">Potential Double Charge: ₹{d['amount']:,.2f}</span>
                        <span class="ai-pill pill-high">CONFIDENCE: {int(d['confidence']*100)}%</span>
                    </div>
                    <p style="color: #cbd5e1; font-size: 0.85rem; margin-top: 6px;">{d['reason']}</p>
                    <div style="background-color: #0f172a; padding: 10px; border-radius: 6px; font-size: 0.82rem; color: #94a3b8;">
                        <div><b>First Charge:</b> {d['original_tx']['description']} ({d['original_tx']['date']})</div>
                        <div><b>Second Charge:</b> {d['duplicate_tx']['description']} ({d['duplicate_tx']['date']})</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("No duplicate transactions found.")

    # --- TAB 3: Recommendations & 50/30/20 ---
    with tab_health:
        st.subheader("Financial Health Diagnostic & Actionable Recommendations")
        
        # 50/30/20 Rule Breakdown
        st.markdown("#### 📐 The 50/30/20 Spending Framework")
        inc = pers_analytics['total_income']
        exp = pers_analytics['total_expense']
        
        needs_cats = ["Rent & Housing", "Groceries", "Utilities & Bills", "Healthcare", "Transportation"]
        wants_cats = ["Dining & Takeout", "Entertainment", "Shopping", "Electronics"]
        
        needs_spend = sum(pers_analytics['category_spending'].get(c, 0.0) for c in needs_cats)
        wants_spend = sum(pers_analytics['category_spending'].get(c, 0.0) for c in wants_cats)
        savings_curr = max(0.0, inc - exp)
        
        needs_pct = (needs_spend / inc * 100) if inc > 0 else 0
        wants_pct = (wants_spend / inc * 100) if inc > 0 else 0
        savings_pct = (savings_curr / inc * 100) if inc > 0 else 0
        
        c_n, c_w, c_s = st.columns(3)
        with c_n:
            st.markdown(f"**Needs (Target: 50%)**<br><h3 style='color: {'#10b981' if needs_pct<=55 else '#f43f5e'};'>{needs_pct:.1f}%</h3>(₹{needs_spend:,.0f} / ₹{inc*0.5:,.0f})", unsafe_allow_html=True)
        with c_w:
            st.markdown(f"**Wants (Target: 30%)**<br><h3 style='color: {'#10b981' if wants_pct<=32 else '#f43f5e'};'>{wants_pct:.1f}%</h3>(₹{wants_spend:,.0f} / ₹{inc*0.3:,.0f})", unsafe_allow_html=True)
        with c_s:
            st.markdown(f"**Savings (Target: 20%)**<br><h3 style='color: {'#10b981' if savings_pct>=20 else '#f59e0b'};'>{savings_pct:.1f}%</h3>(₹{savings_curr:,.0f} / ₹{inc*0.2:,.0f})", unsafe_allow_html=True)
            
        st.markdown("---")
        st.markdown("#### 💡 Tailored Action Plan")
        for rec in recommendations:
            st.markdown(f"""
            <div style="background-color: #1e293b; border-left: 4px solid #38bdf8; border-radius: 8px; padding: 14px; margin-bottom: 10px;">
                <b style="color: #f8fafc; font-size: 0.95rem;">{rec['title']}</b>
                <p style="color: #cbd5e1; font-size: 0.85rem; margin-top: 4px; margin-bottom: 4px;">{rec['message']}</p>
                <span style="font-size: 0.78rem; color: #10b981; font-weight: 600;">Impact: {rec['impact']}</span>
            </div>
            """, unsafe_allow_html=True)

    # --- TAB 4: Recurring Patterns ---
    with tab_subscriptions:
        st.subheader("Recurring Expenses & Subscription Audit")
        subs = patterns['subscriptions']
        if subs:
            st.caption(f"Detected **{len(subs)}** recurring billing streams:")
            df_subs = pd.DataFrame(subs)
            df_subs.columns = ["Merchant / Service", "Billing Amount (₹)", "Billing Occurrences", "Monthly Projection (₹)"]
            st.dataframe(df_subs, use_container_width=True, hide_index=True)
        else:
            st.info("No recurring subscriptions identified yet.")

        st.markdown("#### Weekday Spending Behavior")
        if patterns['weekday_spending']:
            df_week = pd.DataFrame(list(patterns['weekday_spending'].items()), columns=["Day of Week", "Total Spend (₹)"])
            st.dataframe(df_week, use_container_width=True, hide_index=True)

    # --- TAB 5: AI Categorizer Playground ---
    with tab_playground:
        st.subheader("⚡ Intelligent Categorization Playground")
        st.caption("Test the real NLP keyword tokenization classifier against any raw merchant or expense string.")
        
        with st.form("categorizer_playground"):
            test_desc = st.text_input("Enter Transaction Description", value="Zomato Biryani Lunch Order")
            test_cparty = st.text_input("Enter Store / Counterparty", value="Zomato India")
            if st.form_submit_button("Classify with AI 🤖"):
                cat, conf = intelligent_categorize(test_desc, test_cparty)
                st.markdown(f"""
                <div style="background-color: #1e293b; border: 1px solid #10b981; border-radius: 8px; padding: 18px; margin-top: 10px;">
                    <div style="font-size: 0.9rem; color: #94a3b8;">Predicted Category:</div>
                    <div style="font-size: 1.5rem; font-weight: 800; color: #10b981;">{cat}</div>
                    <div style="font-size: 0.85rem; color: #38bdf8; margin-top: 4px;">Confidence Score: <b>{int(conf*100)}%</b></div>
                </div>
                """, unsafe_allow_html=True)
