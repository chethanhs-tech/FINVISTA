"""
FINVISTA — Shared UI utilities.

Provides reusable components: theme injection, KPI cards, Plotly chart
configuration, and formatting helpers used across all dashboard pages.
"""

import os
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path

# ---------------------------------------------------------------------------
# FINVISTA colour palette
# ---------------------------------------------------------------------------
COLORS = {
    "bg":           "#0B1020",
    "sidebar":      "#111827",
    "card":         "#151F32",
    "surface2":     "#1B2940",
    "border":       "#1F2D45",
    "accent":       "#4F8CFF",
    "teal":         "#22C7B8",
    "positive":     "#20C997",
    "warning":      "#F5B942",
    "negative":     "#F06464",
    "text":         "#F3F6FC",
    "text_muted":   "#9AA9BF",
}

# Category colour mapping for charts
CATEGORY_COLORS = {
    "Food & Dining":    "#F5B942",
    "Transportation":   "#4F8CFF",
    "Groceries":        "#22C7B8",
    "Utilities":        "#9B72CF",
    "Subscriptions":    "#FF7F7F",
    "Shopping":         "#FF9B4F",
    "Investments":      "#20C997",
    "Housing & Rent":   "#6E8EFF",
    "Personal Care":    "#F06464",
    "Healthcare":       "#4FC3F7",
    "Education":        "#AED581",
    "Entertainment":    "#FFD54F",
    "Travel":           "#80DEEA",
    "Cash Withdrawals": "#BCAAA4",
    "Transfers":        "#78909C",
    "Salary & Income":  "#66BB6A",
    "Refunds":          "#A5D6A7",
    "Other":            "#546E7A",
}

PLOTLY_TEMPLATE = "plotly_dark"


def load_css() -> None:
    """Inject FINVISTA CSS into the Streamlit app."""
    css_path = Path(__file__).resolve().parent.parent.parent / "assets" / "style.css"
    if css_path.exists():
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def apply_page_config(title: str = "FINVISTA") -> None:
    """Must be called once at the top of each page before any other st.* calls."""
    # page_config is set in app.py; individual pages just load CSS
    load_css()


def render_sidebar_brand() -> None:
    """Render FINVISTA brand block in sidebar."""
    st.sidebar.markdown(
        """
        <div class="sidebar-logo">
            <div class="brand-name">FINVISTA</div>
            <div class="brand-sub">Financial Intelligence Platform</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "", color_class: str = "kpi-neutral") -> str:
    """Return HTML for a single KPI card."""
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value {color_class}">{value}</div>
        {sub_html}
    </div>
    """


def render_section_header(title: str) -> None:
    st.markdown(f'<div class="section-header">{title}</div>', unsafe_allow_html=True)


def fmt_inr(amount: float) -> str:
    """Format a float as Indian Rupee string with ₹ symbol and comma separation."""
    if amount is None:
        return "₹0"
    try:
        amount = float(amount)
        if abs(amount) >= 1_00_00_000:  # ≥1 crore
            return f"₹{amount/1_00_00_000:.2f}Cr"
        elif abs(amount) >= 1_00_000:   # ≥1 lakh
            return f"₹{amount/1_00_000:.2f}L"
        else:
            return f"₹{amount:,.0f}"
    except (TypeError, ValueError):
        return "₹0"


def fmt_pct(value: float) -> str:
    """Format a float as percentage string."""
    try:
        return f"{float(value):.1f}%"
    except (TypeError, ValueError):
        return "0.0%"


def plotly_layout(fig: go.Figure, title: str = "", height: int = 380) -> go.Figure:
    """Apply standard FINVISTA dark layout to a Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(color=COLORS["text_muted"], size=13)) if title else dict(text=""),
        height=height,
        paper_bgcolor=COLORS["card"],
        plot_bgcolor=COLORS["card"],
        font=dict(color=COLORS["text"], family="system-ui, sans-serif", size=12),
        margin=dict(l=16, r=16, t=36 if title else 16, b=16),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=COLORS["text_muted"], size=11),
        ),
        xaxis=dict(
            gridcolor=COLORS["border"],
            linecolor=COLORS["border"],
            zerolinecolor=COLORS["border"],
        ),
        yaxis=dict(
            gridcolor=COLORS["border"],
            linecolor=COLORS["border"],
            zerolinecolor=COLORS["border"],
        ),
    )
    return fig


def monthly_bar_chart(df, x_col: str, income_col: str, expense_col: str,
                      height: int = 380) -> go.Figure:
    """Grouped bar chart: monthly income vs expenses."""
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df[x_col], y=df[income_col],
        name="Income", marker_color=COLORS["positive"],
        hovertemplate="<b>%{x}</b><br>Income: ₹%{y:,.0f}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        x=df[x_col], y=df[expense_col],
        name="Expenses", marker_color=COLORS["negative"],
        hovertemplate="<b>%{x}</b><br>Expenses: ₹%{y:,.0f}<extra></extra>",
    ))
    fig.update_layout(barmode="group")
    return plotly_layout(fig, height=height)


def category_pie_chart(labels: list, values: list, height: int = 360) -> go.Figure:
    """Donut chart for category spending distribution."""
    colors = [CATEGORY_COLORS.get(l, COLORS["accent"]) for l in labels]
    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.52,
        marker=dict(colors=colors, line=dict(color=COLORS["card"], width=2)),
        hovertemplate="<b>%{label}</b><br>₹%{value:,.0f} (%{percent})<extra></extra>",
        textinfo="none",
    ))
    fig.update_layout(
        legend=dict(
            orientation="v",
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=COLORS["text_muted"], size=11),
        ),
    )
    return plotly_layout(fig, height=height)


def line_trend_chart(df, x_col: str, y_cols: list, names: list,
                     colors: list = None, height: int = 320) -> go.Figure:
    """Multi-line trend chart."""
    if colors is None:
        colors = [COLORS["accent"], COLORS["teal"], COLORS["warning"]]
    fig = go.Figure()
    for i, (col, name) in enumerate(zip(y_cols, names)):
        fig.add_trace(go.Scatter(
            x=df[x_col], y=df[col],
            name=name,
            mode="lines+markers",
            line=dict(color=colors[i % len(colors)], width=2),
            marker=dict(size=5),
            hovertemplate=f"<b>%{{x}}</b><br>{name}: ₹%{{y:,.0f}}<extra></extra>",
        ))
    return plotly_layout(fig, height=height)


def empty_state(message: str = "No data available") -> None:
    """Render a styled empty-state placeholder."""
    st.markdown(
        f"""
        <div style="
            background:{COLORS['card']};
            border:1px solid {COLORS['border']};
            border-radius:12px;
            padding:40px;
            text-align:center;
            color:{COLORS['text_muted']};
            font-size:14px;
        ">
            <div style="font-size:32px;margin-bottom:12px;">📊</div>
            <div>{message}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def demo_badge() -> None:
    """Small notice that the current user data is synthetic/demo."""
    st.sidebar.markdown(
        """
        <div style="
            background:rgba(79,140,255,0.08);
            border:1px solid rgba(79,140,255,0.2);
            border-radius:8px;
            padding:8px 12px;
            font-size:11px;
            color:#9AA9BF;
            text-align:center;
            margin-bottom:8px;
        ">
            🔬 Demo Data — Synthetic users only.<br>
            Upload your own CSV/XLSX on Data Management.
        </div>
        """,
        unsafe_allow_html=True,
    )
