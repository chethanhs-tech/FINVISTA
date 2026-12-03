"""
FINVISTA — Multi-User Financial Transaction Intelligence & Spending Analytics Platform

Entry point for the Streamlit application.
Run with: streamlit run app.py

Architecture
------------
app.py               — Entry point, page config, navigation
pages/               — Individual page modules (Streamlit multi-page)
src/analytics/       — Financial calculations (pure Python, no Streamlit)
src/detection/       — Recurring + anomaly detection
src/ingestion/       — CSV/XLSX loading + validation
src/cleaning/        — Merchant normalization + deduplication
src/categorization/  — Rule-based categorizer
src/utils/           — Database helpers + UI helpers
database/finvista.db — Production SQLite database

Data Notice
-----------
Current data: synthetic/pseudonymous demo users (user_001, user_002, user_003).
No real personal financial data is included in this repository.
Users may upload their own CSV/XLSX statements via the Data Management page.
"""

import sys
import os
from pathlib import Path

import streamlit as st

# Ensure src/ is on the path regardless of working directory
_ROOT = Path(__file__).parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.utils.database import initialize_database, get_connection

# ---------------------------------------------------------------------------
# Page configuration — MUST be first Streamlit call
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="FINVISTA",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "FINVISTA — Financial Intelligence & Spending Analytics Platform",
    },
)

# ---------------------------------------------------------------------------
# Load CSS theme
# ---------------------------------------------------------------------------
_CSS_PATH = _ROOT / "assets" / "style.css"
if _CSS_PATH.exists():
    st.markdown(f"<style>{_CSS_PATH.read_text()}</style>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Database initialization — ensure DB exists on startup
# ---------------------------------------------------------------------------
_DB_PATH = _ROOT / "database" / "finvista.db"
_DB_PATH.parent.mkdir(parents=True, exist_ok=True)

@st.cache_resource
def _get_db_connection():
    """Return a persistent SQLite connection (cached per session)."""
    conn = initialize_database(str(_DB_PATH))
    return conn

# Initialize connection early so all pages can import it
_conn = _get_db_connection()

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
if "selected_user" not in st.session_state:
    st.session_state["selected_user"] = "user_003"  # Primary analytics user

if "db_path" not in st.session_state:
    st.session_state["db_path"] = str(_DB_PATH)

# ---------------------------------------------------------------------------
# Sidebar — Brand + Navigation
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-logo">
            <div class="brand-name">💎 FINVISTA</div>
            <div class="brand-sub">Financial Intelligence Platform</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # Quick user selector in sidebar (affects Personal Analytics page)
    st.markdown(
        '<p style="font-size:11px;color:#9AA9BF;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:4px;">Active Profile</p>',
        unsafe_allow_html=True,
    )

    # Get available users from DB
    try:
        users = [r[0] for r in _conn.execute("SELECT user_id FROM users ORDER BY user_id").fetchall()]
    except Exception:
        users = ["user_001", "user_002", "user_003"]

    selected = st.selectbox(
        "Select user",
        options=users,
        index=users.index(st.session_state["selected_user"]) if st.session_state["selected_user"] in users else 0,
        label_visibility="collapsed",
    )
    st.session_state["selected_user"] = selected

    st.markdown(
        """
        <div style="
            background:rgba(79,140,255,0.08);
            border:1px solid rgba(79,140,255,0.2);
            border-radius:8px;
            padding:8px 12px;
            font-size:11px;
            color:#9AA9BF;
            text-align:center;
            margin-top:8px;
        ">
            🔬 Synthetic demo data only.<br>
            Upload your own data on<br><strong>Data Management</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # DB status
    try:
        txn_count = _conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        st.markdown(
            f'<p style="font-size:11px;color:#9AA9BF;text-align:center;">📊 {txn_count:,} transactions in DB</p>',
            unsafe_allow_html=True,
        )
    except Exception:
        pass

# ---------------------------------------------------------------------------
# Landing page (home)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div style="padding: 32px 0 16px 0;">
        <h1 style="color:#F3F6FC;font-size:36px;font-weight:800;margin:0;">
            💎 FINVISTA
        </h1>
        <p style="color:#9AA9BF;font-size:16px;margin-top:8px;">
            Financial Intelligence &amp; Spending Analytics Platform
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Quick stats row
try:
    users_count  = _conn.execute("SELECT COUNT(DISTINCT user_id) FROM transactions").fetchone()[0]
    txn_total    = _conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
    catd_total   = _conn.execute("SELECT COUNT(*) FROM transactions WHERE category_id IS NOT NULL").fetchone()[0]
    anomaly_tot  = _conn.execute("SELECT COUNT(*) FROM anomaly_results").fetchone()[0]

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Demo Users", f"{users_count}")
    with col2:
        st.metric("Total Transactions", f"{txn_total:,}")
    with col3:
        st.metric("Categorized", f"{catd_total/txn_total*100:.0f}%" if txn_total else "0%")
    with col4:
        st.metric("Anomalies Detected", f"{anomaly_tot}")
except Exception as e:
    st.info("Database initializing... refresh if this persists.")

st.markdown("---")

st.markdown(
    """
    <div style="color:#9AA9BF;font-size:13px;line-height:1.8;">
        <strong style="color:#F3F6FC;">Navigate using the sidebar pages to:</strong><br>
        📊 <strong>Executive Overview</strong> — Full financial summary and KPIs<br>
        👤 <strong>Personal Analytics</strong> — Per-user spending breakdown<br>
        🔍 <strong>Transaction Explorer</strong> — Search, filter, and edit transactions<br>
        🔁 <strong>Recurring Payments</strong> — Detected subscriptions and regular bills<br>
        ⚠️ <strong>Anomaly Insights</strong> — Unusual transactions flagged for review<br>
        👥 <strong>Multi-User Insights</strong> — Compare spending across demo profiles<br>
        📁 <strong>Data Management</strong> — Upload CSV/XLSX, view import history<br>
    </div>
    """,
    unsafe_allow_html=True,
)
