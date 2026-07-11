"""
app.py
------
Main entry point for the GRC Compliance Management System.

Run with:
    streamlit run app.py
"""

import streamlit as st

from database import init_db
from auth import login, is_logged_in, current_user
from utils import generate_notifications
from components.theme import load_css, page_header, kpi_row

st.set_page_config(
    page_title="GRC Compliance Management System",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_css()
init_db()


def render_login():
    hero_html = (
        '<div style="text-align:center;padding:1.5rem 0 0.5rem 0;">'
        '<div style="font-size:2.4rem;">🛡️</div>'
        '<div style="font-size:2rem;font-weight:800;color:#101828;letter-spacing:-0.02em;">'
        'GRC Compliance Management System</div>'
        '<div style="color:#5B6472;font-size:1.02rem;margin-top:0.3rem;">'
        'Manage ISO 27001, SOC 2, PCI DSS &amp; NIST CSF compliance in one place.</div>'
        '</div>'
    )
    st.markdown(hero_html, unsafe_allow_html=True)
    st.markdown('<div style="height:1.5rem;"></div>', unsafe_allow_html=True)

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown("#### 🔐 Sign In")
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="e.g. admin")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Log In", use_container_width=True, type="primary")

        if submitted:
            user = login(username, password)
            if user:
                st.session_state["user"] = {
                    "id": user.id,
                    "username": user.username,
                    "full_name": user.full_name,
                    "role": user.role,
                }
                generate_notifications()
                st.success(f"Welcome back, {user.full_name}! Redirecting…")
                st.rerun()
            else:
                st.error("Invalid username or password.")

        with st.expander("ℹ️  Demo credentials"):
            st.code(
                "Admin     -> admin / Admin@123\n"
                "Auditor   -> auditor / Auditor@123\n"
                "Employee  -> employee / Employee@123",
                language="text",
            )

    with right:
        features_html = (
            '<div class="grc-section-card" style="height:100%;">'
            '<div style="font-weight:700;font-size:1.05rem;margin-bottom:0.85rem;">'
            '✨ What you can do here</div>'
            '<ul style="margin:0;padding-left:1.1rem;line-height:2.0;color:#344054;">'
            '<li>📊 Real-time compliance dashboards</li>'
            '<li>✅ Compliance checklist across multiple frameworks</li>'
            '<li>⚠️ Risk register with automatic scoring</li>'
            '<li>📁 Evidence management with file uploads</li>'
            '<li>🔍 Audit management &amp; findings tracking</li>'
            '<li>📈 Gap analysis vs. selected framework</li>'
            '<li>🎯 Automated compliance score &amp; badges</li>'
            '<li>📄 Exportable CSV reports</li>'
            '<li>🔔 Smart notifications</li>'
            '</ul>'
            '</div>'
        )
        st.markdown(features_html, unsafe_allow_html=True)


def render_home():
    user = current_user()
    page_header(
        f"Welcome, {user['full_name']} 👋",
        subtitle=f"Role: {user['role']} — use the sidebar to navigate between modules.",
    )
    st.info(
        "Use the **pages menu** in the left sidebar to open the Dashboard, "
        "Compliance Checklist, Risk Register, Evidence Management, Audit "
        "Management, Gap Analysis, Compliance Score, Reports, Search, and "
        "Notifications modules."
    )

    st.markdown("#### 🚀 Quick Links")
    quick_links = [
        ("📊", "Dashboard", "pages/1_Dashboard.py"),
        ("✅", "Checklist", "pages/2_Compliance_Checklist.py"),
        ("⚠️", "Risk Register", "pages/3_Risk_Register.py"),
        ("📈", "Gap Analysis", "pages/6_Gap_Analysis.py"),
    ]
    cols = st.columns(4)
    for col, (icon, label, page) in zip(cols, quick_links):
        with col:
            card_html = (
                '<div class="grc-section-card" '
                'style="text-align:center;padding:1.4rem 0.8rem;margin-bottom:0.6rem;">'
                f'<div style="font-size:1.6rem;">{icon}</div>'
                f'<div style="font-weight:700;margin-top:0.3rem;">{label}</div>'
                '</div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)
            st.page_link(page, label="Open →", use_container_width=True)


if is_logged_in():
    from components.sidebar import render_sidebar
    render_sidebar()
    render_home()
else:
    render_login()
