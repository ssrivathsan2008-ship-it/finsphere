"""
FinSphere AI - Intelligent Financial Management Ecosystem
Problem Statement: PS-FIN-01
Streamlit Application Entry Point
"""

import streamlit as st
import os
import sys

# Ensure package directory is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from finsphere.database.db import init_db, execute_query
from finsphere.ui.components import inject_custom_css
from finsphere.ui.overview_view import render_overview
from finsphere.ui.personal_view import render_personal_view
from finsphere.ui.family_view import render_family_view
from finsphere.ui.business_view import render_business_view
from finsphere.ui.ai_view import render_ai_view

def main():
    st.set_page_config(
        page_title="FinSphere AI | Intelligent Financial Ecosystem",
        page_icon="🪙",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Initialize SQLite database with seed data if not present
    init_db(force_recreate=False)

    # Inject polished fintech styles
    inject_custom_css()

    # Sidebar Navigation & Branding
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding-bottom: 15px;">
            <h1 style="color: #38bdf8; font-size: 1.8rem; margin-bottom: 2px;">FinSphere AI</h1>
            <p style="color: #94a3b8; font-size: 0.8rem; letter-spacing: 0.05em; text-transform: uppercase;">
                PS-FIN-01 Intelligent Ecosystem
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        menu = st.radio(
            "Select Ecosystem Module",
            [
                "🌐 Command Dashboard",
                "💳 Personal Finance",
                "👨‍👩‍👧 Family Finance & Approvals",
                "🏢 Small Business & Cash Flow",
                "🤖 AI Financial Intelligence"
            ],
            index=0
        )
        
        st.markdown("---")
        
        # Ecosystem Quick Status
        active_alerts_cnt = execute_query("SELECT COUNT(*) as cnt FROM ai_alerts WHERE status = 'active'")[0]['cnt']
        pending_appr_cnt = execute_query("SELECT COUNT(*) as cnt FROM family_approvals WHERE status = 'pending'")[0]['cnt']
        
        st.markdown(f"""
        <div style="background-color: #0f172a; border-radius: 8px; padding: 12px; margin-bottom: 12px; font-size: 0.85rem;">
            <div style="color: #94a3b8; margin-bottom: 6px;"><b>Live Status:</b></div>
            <div>🤖 Active AI Alerts: <b style="color: {'#f43f5e' if active_alerts_cnt > 0 else '#10b981'};">{active_alerts_cnt}</b></div>
            <div>🛡️ Pending Approvals: <b style="color: {'#f59e0b' if pending_appr_cnt > 0 else '#10b981'};">{pending_appr_cnt}</b></div>
        </div>
        """, unsafe_allow_html=True)
        
        # Reset Database button for demonstration
        if st.button("🔄 Reset Sample Demonstration Data", use_container_width=True):
            init_db(force_recreate=True)
            st.success("Database restored to pristine demo seed state!")
            st.rerun()
            
        st.markdown("---")
        st.caption("FinSphere AI © 2026 | Built for PS-FIN-01 Hackathon")

    # Routing
    if menu == "🌐 Command Dashboard":
        render_overview()
    elif menu == "💳 Personal Finance":
        render_personal_view()
    elif menu == "👨‍👩‍👧 Family Finance & Approvals":
        render_family_view()
    elif menu == "🏢 Small Business & Cash Flow":
        render_business_view()
    elif menu == "🤖 AI Financial Intelligence":
        render_ai_view()

if __name__ == "__main__":
    main()
