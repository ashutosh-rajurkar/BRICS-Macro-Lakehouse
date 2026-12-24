import os
import re
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="BRICS+ Economic & Trade Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# 1. THEME TOGGLE & PREMIUM HIGH-CONTRAST CSS + TOOLTIP ICONS
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(
        "### <span class='tip-icon-sm'>🌍</span> BRICS+ Intelligence",
        unsafe_allow_html=True
    )
    st.caption("Global Economy & Trade Dashboard")
    theme_mode = st.radio(
        "Appearance",
        ["Executive Light", "Midnight Dark"],
        horizontal=True,
        label_visibility="collapsed"
    )
    st.divider()

is_dark = theme_mode == "Midnight Dark"

if is_dark:
    bg_color = "#0b1120"
    card_bg = "#131c31"
    card_alt = "#1e293b"
    text_color = "#f8fafc"
    muted_color = "#cbd5e1"
    border_color = "#334155"
    plotly_template = "plotly_dark"
    plotly_font_color = "#f8fafc"
    grid_color = "#1e293b"
    accent_b5 = "#38bdf8"
    accent_bp = "#c084fc"
    insight_bg = "#172554"
    insight_border = "#3b82f6"
    chat_input_bg = "#1e293b"
    chat_bot_bg = "#131c31"
    icon_badge_bg = "rgba(56, 189, 248, 0.14)"
    tooltip_bg = "#f8fafc"
    tooltip_text = "#0f172a"
else:
    bg_color = "#f1f5f9"
    card_bg = "#ffffff"
    card_alt = "#f8fafc"
    text_color = "#0f172a"
    muted_color = "#334155"
    border_color = "#cbd5e1"
    plotly_template = "plotly_white"
    plotly_font_color = "#0f172a"
    grid_color = "#e2e8f0"
    accent_b5 = "#0284c7"
    accent_bp = "#7c3aed"
    insight_bg = "#eff6ff"
    insight_border = "#2563eb"
    chat_input_bg = "#ffffff"
    chat_bot_bg = "#ffffff"
    icon_badge_bg = "rgba(2, 132, 199, 0.10)"
    tooltip_bg = "#0f172a"
    tooltip_text = "#f8fafc"

st.markdown(f"""
<style>
    /* Global high-contrast background and typography */
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
    }}
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp span, .stApp li, .stApp em, .stApp strong {{
        color: {text_color};
    }}
    /* Tabs styling */
    button[data-baseweb="tab"] {{
        font-weight: 700 !important;
        font-size: 0.92rem !important;
        color: {muted_color} !important;
        padding: 11px 18px !important;
        border-radius: 10px 10px 0 0 !important;
        transition: transform 0.2s ease, background-color 0.2s ease, color 0.2s ease !important;
    }}
    button[data-baseweb="tab"]:hover {{
        transform: scale(1.04) !important;
        color: {text_color} !important;
        background-color: {'rgba(255,255,255,0.08)' if is_dark else 'rgba(2,132,199,0.09)'} !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {accent_b5} !important;
        border-bottom: 3px solid {accent_b5} !important;
        background-color: {'rgba(56,189,248,0.08)' if is_dark else 'rgba(2,132,199,0.06)'} !important;
    }}

    /* LARGE ATTRACTIVE ICONS WITH INTERACTIVE HOVER TOOLTIPS */
    .tip-icon {{
        position: relative;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 48px;
        height: 48px;
        font-size: 1.75rem;
        background: {icon_badge_bg};
        border: 1.5px solid {border_color};
        border-radius: 14px;
        margin-right: 10px;
        cursor: help;
        transition: transform 0.22s ease, border-color 0.22s ease, background-color 0.22s ease;
        vertical-align: middle;
    }}
    .tip-icon:hover {{
        transform: scale(1.18) rotate(-3deg);
        border-color: {accent_b5};
        background: {'rgba(56, 189, 248, 0.28)' if is_dark else 'rgba(2, 132, 199, 0.20)'};
        z-index: 999;
    }}
    .tip-icon::after {{
        content: attr(data-tip);
        position: absolute;
        bottom: 118%;
        left: 0;
        transform: translateY(4px);
        background-color: {tooltip_bg};
        color: {tooltip_text};
        padding: 9px 13px;
        border-radius: 9px;
        font-size: 0.78rem;
        font-weight: 600;
        line-height: 1.4;
        white-space: normal;
        width: 240px;
        text-align: left;
        opacity: 0;
        pointer-events: none;
        transition: opacity 0.2s ease, transform 0.2s ease;
        z-index: 1000;
        border: 1px solid {border_color};
        box-shadow: 0 8px 20px rgba(0,0,0,0.18);
    }}
    .tip-icon:hover::after {{
        opacity: 1;
        transform: translateY(0);
    }}
    .tip-icon-sm {{
        position: relative;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 34px;
        height: 34px;
        font-size: 1.25rem;
        background: {icon_badge_bg};
        border: 1px solid {border_color};
        border-radius: 10px;
        margin-right: 6px;
        cursor: help;
        transition: transform 0.2s ease, border-color 0.2s ease;
        vertical-align: middle;
    }}
    .tip-icon-sm:hover {{
        transform: scale(1.22);
        border-color: {accent_b5};
        z-index: 999;
    }}

    /* Premium Hero Banner */
    .hero-banner {{
        background: linear-gradient(135deg, {card_bg} 0%, {'#1e293b' if is_dark else '#e0f2fe'} 55%, {'#172554' if is_dark else '#ede9fe'} 100%);
        border: 1px solid {border_color};
        border-radius: 18px;
        padding: 26px 30px;
        margin-bottom: 18px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.07);
    }}
    .hero-title {{
        font-size: 2.0rem;
        font-weight: 800;
        color: {text_color};
        margin: 0 0 8px 0;
        letter-spacing: -0.02em;
        display: flex;
        align-items: center;
    }}
    .hero-sub {{
        font-size: 0.98rem;
        color: {muted_color};
        margin: 0;
        line-height: 1.5;
    }}
    .badge-row {{
        margin-top: 14px;
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }}
    .hero-badge {{
        display: inline-block;
        padding: 5px 13px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
        background: {card_bg};
        border: 1px solid {border_color};
        color: {text_color};
        transition: transform 0.18s ease, border-color 0.18s ease;
    }}
    .hero-badge:hover {{
        transform: scale(1.05);
        border-color: {accent_b5};
    }}

    /* Premium KPI Cards */
    .kpi-card {{
        background: linear-gradient(180deg, {card_bg} 0%, {card_alt} 100%);
        border: 1px solid {border_color};
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.06);
        transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
        height: 100%;
    }}
    .kpi-card:hover {{
        transform: translateY(-4px);
        box-shadow: 0 12px 26px rgba(0,0,0,0.13);
        border-color: {accent_b5};
    }}
    .kpi-top {{
        display: flex;
        align-items: center;
        margin-bottom: 10px;
    }}
    .kpi-label {{
        font-size: 0.78rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: {muted_color};
    }}
    .kpi-value {{
        font-size: 1.7rem;
        font-weight: 800;
        color: {text_color};
        line-height: 1.2;
    }}
    .kpi-sub {{
        font-size: 0.82rem;
        margin-top: 7px;
        font-weight: 600;
        color: {muted_color};
    }}
    .pill-b5 {{
        display: inline-block;
        padding: 2px 9px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        background: rgba(2, 132, 199, 0.16);
        color: {accent_b5};
    }}
    .pill-bp {{
        display: inline-block;
        padding: 2px 9px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        background: rgba(124, 58, 237, 0.16);
        color: {accent_bp};
    }}

    /* Plain-English Insight & Tip Boxes */
    .insight-box {{
        background-color: {insight_bg};
        border-left: 5px solid {insight_border};
        border-top: 1px solid {border_color};
        border-right: 1px solid {border_color};
        border-bottom: 1px solid {border_color};
        border-radius: 0 12px 12px 0;
        padding: 14px 18px;
        font-size: 0.93rem;
        line-height: 1.55;
        color: {text_color};
        margin-top: 8px;
        margin-bottom: 18px;
    }}
    .tip-strip {{
        background-color: {card_bg};
        border: 1px dashed {accent_b5};
        border-radius: 12px;
        padding: 10px 16px;
        font-size: 0.88rem;
        color: {muted_color};
        margin-bottom: 14px;
    }}

    /* Crisp Chat Messages & Input Box */
    [data-testid="stChatMessage"] {{
        background-color: {chat_bot_bg} !important;
        border: 1px solid {border_color} !important;
        border-radius: 14px !important;
        padding: 12px 16px !important;
        margin-bottom: 10px !important;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04) !important;
    }}
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] em,
    [data-testid="stChatMessage"] strong,
    [data-testid="stChatMessage"] span,
    [data-testid="stChatMessage"] div {{
        color: {text_color} !important;
    }}
    [data-testid="stChatInput"] {{
        background-color: {chat_input_bg} !important;
        border: 2px solid {accent_b5} !important;
        border-radius: 14px !important;
        padding: 4px !important;
    }}
    [data-testid="stChatInput"] textarea {{
        background-color: {chat_input_bg} !important;
        color: {text_color} !important;
        caret-color: {accent_b5} !important;
        font-size: 0.96rem !important;
    }}
    [data-testid="stChatInput"] textarea::placeholder {{
        color: {muted_color} !important;
        opacity: 0.85 !important;
    }}
    [data-testid="stChatInput"] button {{
        background-color: {accent_b5} !important;
        color: #ffffff !important;
        border-radius: 10px !important;
    }}
    /* Keep sidebar crisp dark */
    section[data-testid="stSidebar"] * {{
        color: #f8fafc !important;
    }}
    div[data-testid="stDownloadButton"] > button {{
        font-weight: 700 !important;
        border-radius: 10px !important;
        transition: transform 0.2s ease !important;
    }}
    div[data-testid="stDownloadButton"] > button:hover {{
        transform: scale(1.04) !important;
    }}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. METADATA & DATA LOADING
# ---------------------------------------------------------
INDICATOR_INFO = {
    "gdp_current_usd": {
        "label": "Economy Size (GDP in US$)",
        "unit": "USD",
        "icon": "💰",
        "desc": "The total value of everything a country produces in a single year (goods + services). Higher means a larger economy.",
        "tip": "Tip: Compare China and India against the new BRICS+ members to see how strongly the founding nations anchor total economic output."
    },
    "gdp_growth_pct": {
        "label": "Yearly Growth Rate (%)",
        "unit": "%",
        "icon": "📈",
        "desc": "How fast the economy grew (or shrank) compared to the year before. Above 0% means growing; below 0% means shrinking.",
        "tip": "Tip: Switch the sidebar Preset to 'COVID-19 Shock (2020)' to instantly see how each country reacted during the global slowdown."
    },
    "trade_pct_gdp": {
        "label": "World Trade (% of GDP)",
        "unit": "%",
        "icon": "🚢",
        "desc": "Total exports + imports compared to economy size. Higher means the country trades heavily with the rest of the world.",
        "tip": "Tip: Smaller, trade-hub economies (like UAE) often score above 100% because their trade volume exceeds their domestic output."
    },
    "inflation_cpi_pct": {
        "label": "Price Rise / Inflation (%)",
        "unit": "%",
        "icon": "🛒",
        "desc": "How fast everyday prices (food, fuel, essentials) increased over the last year. Lower and steady is healthier for families.",
        "tip": "Tip: Moderate inflation (2%–5%) is usually manageable; sharp spikes signal rising living costs and currency pressure."
    },
    "population_total": {
        "label": "Total Population",
        "unit": "People",
        "icon": "👥",
        "desc": "The total number of people living in the country. A bigger population means more workers and a larger consumer market.",
        "tip": "Tip: Together, India and China account for the majority of the entire BRICS+ consumer base."
    }
}

CURRENCY_NAMES = {
    "BRL": "Brazilian Real (BRL)",
    "CNY": "Chinese Yuan (CNY)",
    "INR": "Indian Rupee (INR)",
    "ZAR": "South African Rand (ZAR)"
}

COLOR_MAP = {
    "BRICS-5 (Original)": accent_b5,
    "BRICS+ (2024 Expansion)": accent_bp
}

@st.cache_data
def load_data():
    df_bloc = pd.read_parquet("data/gold/gold_bloc_summary.parquet")
    df_wide = pd.read_parquet("data/gold/gold_country_wide.parquet")
    df_fx = pd.read_parquet("data/gold/gold_fx_usd.parquet")
    return df_bloc, df_wide, df_fx

df_bloc, df_wide, df_fx = load_data()

def fmt_val(val, unit):
    if pd.isna(val):
        return "N/A"
    if unit == "USD":
        return f"${val/1e12:,.2f}T" if abs(val) >= 1e12 else f"${val/1e9:,.1f}B"
    if unit == "People":
        return f"{val/1e9:,.2f}B" if abs(val) >= 1e9 else f"{val/1e6:,.1f}M"
    return f"{val:,.2f}%"

def style_plotly(fig, hovermode="x unified"):
    fig.update_layout(
        template=plotly_template,
        paper_bgcolor=card_bg,
        plot_bgcolor=card_bg,
        font=dict(color=plotly_font_color, size=13),
        hoverlabel=dict(
            bgcolor=card_bg,
            bordercolor=border_color,
            font=dict(color=text_color, size=13)
        ),
        xaxis=dict(gridcolor=grid_color, tickfont=dict(color=plotly_font_color), title_font=dict(color=plotly_font_color)),
        yaxis=dict(gridcolor=grid_color, tickfont=dict(color=plotly_font_color), title_font=dict(color=plotly_font_color)),
        legend=dict(font=dict(color=plotly_font_color)),
        margin=dict(l=14, r=45, t=34, b=14),
        hovermode=hovermode
    )
    return fig

# ---------------------------------------------------------
# 3. SIDEBAR CONTROLS & PRESET VIEWS
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("#### ⚡ Quick Views")
    preset = st.selectbox(
        "Preset View",
        ["Custom", "Latest Snapshot (2025)", "COVID-19 Shock (2020)", "Post-2010 Growth"],
        index=0,
        label_visibility="collapsed"
    )

    st.markdown("#### 🎛️ Dashboard Controls")
    selected_indicator = st.selectbox(
        "1. Pick a Metric to Study",
        options=list(INDICATOR_INFO.keys()),
        format_func=lambda k: f"{INDICATOR_INFO[k]['icon']}  {INDICATOR_INFO[k]['label']}",
        index=0
    )
    info = INDICATOR_INFO[selected_indicator]

    valid_years = sorted(
        df_bloc[df_bloc["indicator_name"] == selected_indicator]["year"].unique(),
        reverse=True
    )
    min_y, max_y = min(valid_years), max(valid_years)

    if preset == "Latest Snapshot (2025)" and 2025 in valid_years:
        default_year, default_range = 2025, (max(min_y, 2015), max_y)
    elif preset == "COVID-19 Shock (2020)" and 2020 in valid_years:
        default_year, default_range = 2020, (max(min_y, 2017), min(max_y, 2023))
    else:
        default_year, default_range = valid_years[0], (max(min_y, 2010), max_y)

    selected_year = st.selectbox(
        "2. Snapshot Year",
        options=valid_years,
        index=valid_years.index(default_year)
    )

    year_range = st.slider(
        "3. Trend Year Range",
        min_value=min_y,
        max_value=max_y,
        value=default_range
    )

    all_countries = sorted(df_wide["country_name"].unique())
    selected_countries = st.multiselect(
        "4. Compare Countries",
        options=all_countries,
        default=["India", "China", "Brazil", "Saudi Arabia", "United Arab Emirates"]
    )

# ---------------------------------------------------------
# 4. HERO HEADER & INFORMATIVE GUIDE
# ---------------------------------------------------------
st.markdown(f"""
<div class="hero-banner">
    <div class="hero-title">
        <span class="tip-icon" data-tip="Shows how 5 original BRICS nations compare with 5 new 2024 BRICS+ members across 2000–2025.">🌍</span>
        BRICS+ Economic &amp; Trade Intelligence
    </div>
    <p class="hero-sub">
        A simple, visual guide comparing the <strong>original BRICS-5</strong> (Brazil, Russia, India, China, South Africa)
        with the <strong>new 2024 BRICS+ members</strong> (Egypt, Ethiopia, Iran, Saudi Arabia, UAE) using World Bank Open Data.
    </p>
    <div class="badge-row">
        <span class="hero-badge">📅 Data Years: 2000–2025</span>
        <span class="hero-badge">🌐 10 BRICS+ Countries</span>
        <span class="hero-badge">💱 Live Currency Rates</span>
        <span class="hero-badge">🤖 Built-In AI Analyst</span>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="insight-box">
    <span class="tip-icon" data-tip="You are currently viewing {info['label']} for the year {selected_year}.">{info['icon']}</span>
    <span style="display:inline-block; vertical-align:middle; max-width:90%;">
        <strong>Simple Explanation — {info['label']}:</strong> {info['desc']}<br>
        <span style="font-size:0.86rem; color:{muted_color};">💡 {info['tip']}</span>
    </span>
</div>
""", unsafe_allow_html=True)

bloc_trend = df_bloc[
    (df_bloc["indicator_name"] == selected_indicator) &
    (df_bloc["year"].between(year_range[0], year_range[1]))
].sort_values("year")

bloc_year = df_bloc[
    (df_bloc["indicator_name"] == selected_indicator) &
    (df_bloc["year"] == selected_year)
]

wide_year = df_wide[df_wide["year"] == selected_year].dropna(subset=[selected_indicator]).copy()
wide_year = wide_year.sort_values(selected_indicator, ascending=False)
wide_year["pretty_label"] = wide_year[selected_indicator].apply(lambda v: fmt_val(v, info["unit"]))

# ---------------------------------------------------------
# 5. FIVE EXECUTIVE KPI CARDS WITH NUMBER-FOCUSED TOOLTIP ICONS
# ---------------------------------------------------------
b5_row = bloc_year[bloc_year["bloc_tier"] == "BRICS-5 (Original)"]
bp_row = bloc_year[bloc_year["bloc_tier"] == "BRICS+ (2024 Expansion)"]

b5_val = b5_row["avg_value"].values[0] if not b5_row.empty else None
bp_val = bp_row["avg_value"].values[0] if not bp_row.empty else None
b5_cnt = int(b5_row["country_count"].values[0]) if not b5_row.empty else 0
bp_cnt = int(bp_row["country_count"].values[0]) if not bp_row.empty else 0

total_val = wide_year[selected_indicator].sum() if info["unit"] in ["USD", "People"] else wide_year[selected_indicator].mean()
total_label = "Combined Total" if info["unit"] in ["USD", "People"] else "Overall Average"

top_country = wide_year.iloc[0]["country_name"] if not wide_year.empty else "N/A"
top_val = wide_year.iloc[0][selected_indicator] if not wide_year.empty else None

gap_str = "N/A"
gap_color = muted_color
gap_tip = "Compares the BRICS+ average against the BRICS-5 average."
if b5_val is not None and bp_val is not None:
    diff = bp_val - b5_val
    gap_str = f"{diff:+,.2f}%" if info["unit"] == "%" else fmt_val(abs(diff), info["unit"]) + (" higher" if diff > 0 else " lower")
    gap_color = "#10b981" if diff >= 0 else "#ef4444"
    gap_tip = f"This number shows BRICS+ ({fmt_val(bp_val, info['unit'])}) minus BRICS-5 ({fmt_val(b5_val, info['unit'])}). Difference: {gap_str}."

st.markdown("<div class='tip-strip'>🖱️ <strong>Quick Tip:</strong> Move your cursor over any <strong>large icon badge</strong> to see a plain-English explanation of that exact number.</div>", unsafe_allow_html=True)

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="tip-icon" data-tip="This shows {fmt_val(total_val, info['unit'])} combined across all {len(wide_year)} reporting countries in {selected_year}.">🌐</span>
            <div class="kpi-label">{total_label} ({selected_year})</div>
        </div>
        <div class="kpi-value">{fmt_val(total_val, info['unit'])}</div>
        <div class="kpi-sub">Across {len(wide_year)} reporting countries</div>
    </div>
    """, unsafe_allow_html=True)
with k2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="tip-icon" data-tip="Average of the {b5_cnt} original BRICS-5 countries (Brazil, Russia, India, China, South Africa): {fmt_val(b5_val, info['unit'])}.">🔵</span>
            <div class="kpi-label"><span class="pill-b5">BRICS-5</span> Avg</div>
        </div>
        <div class="kpi-value">{fmt_val(b5_val, info['unit'])}</div>
        <div class="kpi-sub">Original {b5_cnt} founding members</div>
    </div>
    """, unsafe_allow_html=True)
with k3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="tip-icon" data-tip="Average of the {bp_cnt} new 2024 BRICS+ countries (Egypt, Ethiopia, Iran, Saudi Arabia, UAE): {fmt_val(bp_val, info['unit'])}.">🟣</span>
            <div class="kpi-label"><span class="pill-bp">BRICS+</span> Avg</div>
        </div>
        <div class="kpi-value">{fmt_val(bp_val, info['unit'])}</div>
        <div class="kpi-sub">New {bp_cnt} expansion members</div>
    </div>
    """, unsafe_allow_html=True)
with k4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="tip-icon" data-tip="{gap_tip}">⚖️</span>
            <div class="kpi-label">Group Gap</div>
        </div>
        <div class="kpi-value" style="color:{gap_color};">{gap_str}</div>
        <div class="kpi-sub">BRICS+ compared to BRICS-5</div>
    </div>
    """, unsafe_allow_html=True)
with k5:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <span class="tip-icon" data-tip="Highest-ranking country in {selected_year}: {top_country} with {fmt_val(top_val, info['unit'])}.">🏆</span>
            <div class="kpi-label">Top Country</div>
        </div>
        <div class="kpi-value">{top_country}</div>
        <div class="kpi-sub" style="color:#10b981;">{fmt_val(top_val, info['unit'])} in {selected_year}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------
# 6. FIVE INTERACTIVE TABS
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Big Picture Overview",
    "🔎 Country Comparison",
    "💱 Currency vs. US Dollar",
    "📋 Explore & Download Data",
    "🤖 Live Rates, Predictions & AI"
])

# ---------------- TAB 1 ----------------
with tab1:
    c_left, c_right = st.columns([1.2, 1])

    with c_left:
        st.markdown(f"#### Group Trend Over Time ({year_range[0]}–{year_range[1]})")
        fig_line = px.line(
            bloc_trend,
            x="year",
            y="avg_value",
            color="bloc_tier",
            color_discrete_map=COLOR_MAP,
            markers=True,
            labels={"year": "Year", "avg_value": info["label"], "bloc_tier": "Group"}
        )
        fig_line = style_plotly(fig_line)
        fig_line.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        st.plotly_chart(fig_line, width="stretch")

        b5_t = bloc_trend[bloc_trend["bloc_tier"] == "BRICS-5 (Original)"].sort_values("year")
        if len(b5_t) >= 2:
            start_v, end_v = b5_t["avg_value"].iloc[0], b5_t["avg_value"].iloc[-1]
            direction = "increased" if end_v > start_v else "decreased"
            st.markdown(f"""
            <div class="insight-box">
                <strong>💡 Easy Takeaway:</strong> From <strong>{year_range[0]} to {year_range[1]}</strong>, the average for the original <strong>BRICS-5</strong> group
                <strong>{direction}</strong> from <strong>{fmt_val(start_v, info['unit'])}</strong> to <strong>{fmt_val(end_v, info['unit'])}</strong>.
            </div>
            """, unsafe_allow_html=True)

    with c_right:
        st.markdown(f"#### Country Ranking ({selected_year})")
        fig_bar = px.bar(
            wide_year,
            x=selected_indicator,
            y="country_name",
            color="bloc_tier",
            color_discrete_map=COLOR_MAP,
            orientation="h",
            text="pretty_label",
            hover_data={"country_name": True, "bloc_tier": True, "pretty_label": True, selected_indicator: False},
            labels={"country_name": "Country", selected_indicator: info["label"], "bloc_tier": "Group", "pretty_label": info["label"]}
        )
        fig_bar = style_plotly(fig_bar, hovermode="closest")
        fig_bar.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color=plotly_font_color))
        fig_bar.update_layout(yaxis=dict(categoryorder="total ascending"), showlegend=False, margin=dict(l=14, r=60, t=34, b=14))
        st.plotly_chart(fig_bar, width="stretch")

    # Second row of richer visuals
    r1, r2 = st.columns(2)
    with r1:
        st.markdown(f"#### Share by Group — {selected_year}")
        if info["unit"] in ["USD", "People"]:
            share_df = wide_year.groupby("bloc_tier", as_index=False)[selected_indicator].sum()
            fig_pie = px.pie(
                share_df,
                names="bloc_tier",
                values=selected_indicator,
                color="bloc_tier",
                color_discrete_map=COLOR_MAP,
                hole=0.52
            )
            fig_pie = style_plotly(fig_pie, hovermode="closest")
            fig_pie.update_traces(textinfo="percent+label", textfont=dict(color=plotly_font_color))
            st.plotly_chart(fig_pie, width="stretch")
            st.markdown(f"""
            <div class="insight-box">
                <strong>💡 What This Donut Shows:</strong> Out of the combined total of <strong>{fmt_val(total_val, info['unit'])}</strong>,
                this chart shows how much comes from the <strong>original BRICS-5</strong> vs. the <strong>new BRICS+ members</strong>.
            </div>
            """, unsafe_allow_html=True)
        else:
            share_df = wide_year.groupby("bloc_tier", as_index=False)[selected_indicator].mean()
            fig_grp_bar = px.bar(
                share_df,
                x="bloc_tier",
                y=selected_indicator,
                color="bloc_tier",
                color_discrete_map=COLOR_MAP,
                text_auto=".2f",
                labels={"bloc_tier": "Group", selected_indicator: f"Average {info['label']}"}
            )
            fig_grp_bar = style_plotly(fig_grp_bar, hovermode="closest")
            fig_grp_bar.update_layout(showlegend=False)
            st.plotly_chart(fig_grp_bar, width="stretch")
            st.markdown("""
            <div class="insight-box">
                <strong>💡 Simple Comparison:</strong> Compares the average rate of the two groups side by side for the selected year.
            </div>
            """, unsafe_allow_html=True)

    with r2:
        st.markdown(f"#### Snapshot Scorecard Across Metrics ({selected_year})")
        heat_cols = ["gdp_growth_pct", "trade_pct_gdp", "inflation_cpi_pct"]
        heat_df = df_wide[df_wide["year"] == selected_year][["country_name"] + heat_cols].dropna(how="all")
        if not heat_df.empty:
            heat_melt = heat_df.set_index("country_name").rename(columns={
                "gdp_growth_pct": "Growth (%)",
                "trade_pct_gdp": "Trade (% GDP)",
                "inflation_cpi_pct": "Inflation (%)"
            })
            fig_heat = px.imshow(
                heat_melt,
                text_auto=".1f",
                aspect="auto",
                color_continuous_scale="RdYlBu_r"
            )
            fig_heat = style_plotly(fig_heat, hovermode="closest")
            st.plotly_chart(fig_heat, width="stretch")
            st.markdown("""
            <div class="insight-box">
                <strong>💡 How to Read the Color Table:</strong> Warmer colors mean higher numbers; cooler colors mean lower numbers.
                Look for countries with <strong>high Growth</strong>, <strong>healthy Trade</strong>, and <strong>low Inflation</strong>.
            </div>
            """, unsafe_allow_html=True)

# ---------------- TAB 2 ----------------
with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"#### Compare Chosen Countries ({year_range[0]}–{year_range[1]})")
        if selected_countries:
            country_df = df_wide[
                (df_wide["country_name"].isin(selected_countries)) &
                (df_wide["year"].between(year_range[0], year_range[1]))
            ].sort_values("year")

            fig_country = px.line(
                country_df,
                x="year",
                y=selected_indicator,
                color="country_name",
                markers=True,
                labels={"year": "Year", selected_indicator: info["label"], "country_name": "Country"}
            )
            fig_country = style_plotly(fig_country)
            st.plotly_chart(fig_country, width="stretch")
            st.markdown(f"""
            <div class="insight-box">
                <strong>💡 How to Read This:</strong> Each line tracks one country you picked on the left.
                A rising line means that country is going up in <strong>{info['label']}</strong>.
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("Pick at least one country from the left sidebar.")

    with c2:
        st.markdown(f"#### Growth vs. Price Rise Map ({selected_year})")
        quad_df = df_wide[df_wide["year"] == selected_year].dropna(
            subset=["gdp_growth_pct", "inflation_cpi_pct"]
        )
        if not quad_df.empty:
            fig_quad = px.scatter(
                quad_df,
                x="gdp_growth_pct",
                y="inflation_cpi_pct",
                color="bloc_tier",
                color_discrete_map=COLOR_MAP,
                text="country_iso",
                size="population_total",
                size_max=34,
                labels={
                    "gdp_growth_pct": "Yearly Growth (%)",
                    "inflation_cpi_pct": "Price Rise / Inflation (%)",
                    "bloc_tier": "Group"
                }
            )
            fig_quad = style_plotly(fig_quad, hovermode="closest")
            fig_quad.update_traces(textposition="top center", textfont=dict(color=plotly_font_color))
            fig_quad.add_vline(x=quad_df["gdp_growth_pct"].median(), line_dash="dash", line_color=muted_color, opacity=0.6)
            fig_quad.add_hline(y=quad_df["inflation_cpi_pct"].median(), line_dash="dash", line_color=muted_color, opacity=0.6)
            st.plotly_chart(fig_quad, width="stretch")
            st.markdown("""
            <div class="insight-box">
                <strong>💡 Best Zone to Look For:</strong><br>
                • <strong>Bottom-Right:</strong> Fast economic growth + low price rise (ideal balance).<br>
                • <strong>Top-Left:</strong> Slower growth + high price rise (economic pressure).
            </div>
            """, unsafe_allow_html=True)

# ---------------- TAB 3 ----------------
with tab3:
    fx_c1, fx_c2 = st.columns([2, 1])
    with fx_c1:
        st.markdown("#### 💱 Local Money Needed to Buy 1 US Dollar")
    with fx_c2:
        fx_mode = st.radio(
            "View Mode",
            ["Actual Rate (per 1 USD)", "Fair Comparison (Start = 100)"],
            horizontal=True
        )

    fx_years = sorted(df_fx["year"].unique(), reverse=True)
    fx_year_sel = st.selectbox("Select Snapshot Year", fx_years, index=0)
    fx_snap = df_fx[df_fx["year"] == fx_year_sel].sort_values("fx_per_usd", ascending=False)

    f1, f2 = st.columns([1, 1.3])
    with f1:
        fig_fx_bar = px.bar(
            fx_snap,
            x="country_name",
            y="fx_per_usd",
            color="bloc_tier",
            color_discrete_map=COLOR_MAP,
            text_auto=".2f",
            labels={"country_name": "Country", "fx_per_usd": "Units per 1 USD"}
        )
        fig_fx_bar = style_plotly(fig_fx_bar, hovermode="closest")
        fig_fx_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_fx_bar, width="stretch")

    with f2:
        if selected_countries:
            fx_trend = df_fx[
                (df_fx["country_name"].isin(selected_countries)) &
                (df_fx["year"].between(year_range[0], year_range[1]))
            ].sort_values("year").copy()

            y_col = "fx_per_usd"
            y_label = "Units per 1 USD"
            if fx_mode == "Fair Comparison (Start = 100)" and not fx_trend.empty:
                base = fx_trend.groupby("country_name")["fx_per_usd"].transform("first")
                fx_trend["fx_indexed"] = (fx_trend["fx_per_usd"] / base) * 100
                y_col = "fx_indexed"
                y_label = f"Index ({year_range[0]} = 100)"

            fig_fx_line = px.line(
                fx_trend,
                x="year",
                y=y_col,
                color="country_name",
                markers=True,
                labels={"year": "Year", y_col: y_label, "country_name": "Country"}
            )
            fig_fx_line = style_plotly(fig_fx_line)
            st.plotly_chart(fig_fx_line, width="stretch")

    st.markdown("""
    <div class="insight-box">
        <strong>💡 Simple Takeaway:</strong> If a line goes <strong>UP</strong>, it takes more local money to buy <strong>$1 USD</strong>—meaning that currency got weaker against the US Dollar.
    </div>
    """, unsafe_allow_html=True)

# ---------------- TAB 4 ----------------
with tab4:
    st.markdown(f"#### Explore & Download Country Data — {selected_year}")
    st.caption("Search for any country below, inspect all yearly economic numbers, and download the table as a CSV spreadsheet.")
    search_q = st.text_input("Search by country name or 3-letter code (e.g., IND, China, BRA):", "")
    table_df = wide_year.drop(columns=["pretty_label"], errors="ignore").copy()
    if search_q:
        table_df = table_df[
            table_df["country_name"].str.contains(search_q, case=False, na=False) |
            table_df["country_iso"].str.contains(search_q, case=False, na=False)
        ]

    st.dataframe(table_df, width="stretch", hide_index=True)

    csv_data = table_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=f"⬇️ Download {selected_year} Data as CSV",
        data=csv_data,
        file_name=f"brics_country_data_{selected_year}.csv",
        mime="text/csv"
    )

# ---------------- TAB 5 ----------------
with tab5:
    st.markdown("### 💱 Live Currency Exchange Rates (vs. 1 US Dollar)")
    fx_live_path = os.path.join("data", "gold", "gold_fx_live.parquet")
    if os.path.exists(fx_live_path):
        df_fx_live = pd.read_parquet(fx_live_path).sort_values("currency")
        cols = st.columns(len(df_fx_live))
        for i, (_, row) in enumerate(df_fx_live.iterrows()):
            cur_code = row["currency"]
            cur_name = CURRENCY_NAMES.get(cur_code, cur_code)
            tip_text = f"This icon shows the comparison of US Dollars (USD) vs. {cur_name}. Currently, 1 USD = {row['rate']:.4f} {cur_code}."
            with cols[i]:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-top">
                        <span class="tip-icon" data-tip="{tip_text}">💱</span>
                        <div class="kpi-label">1 USD → {cur_code}</div>
                    </div>
                    <div class="kpi-value">{row['rate']:.4f}</div>
                    <div class="kpi-sub">Updated: {row['api_date']}</div>
                </div>
                """, unsafe_allow_html=True)

        fig_live = px.bar(
            df_fx_live,
            x="currency",
            y="rate",
            color="currency",
            text_auto=".3f",
            labels={"currency": "Currency", "rate": "Units per 1 USD"}
        )
        fig_live = style_plotly(fig_live, hovermode="closest")
        fig_live.update_layout(showlegend=False, height=280)
        st.plotly_chart(fig_live, width="stretch")
    else:
        st.info("Live FX rates will appear once Kafka, `07_live_fx_producer.py`, and `08_live_fx_consumer.py` are running.")

    st.divider()

    st.markdown("### 🧠 Smart Predictions & Country Groups")
    st.caption("Automatically groups similar economies together and predicts next year's economic growth rate from historical World Bank data.")

    ml_clusters_path = os.path.join("data", "gold", "gold_ml_clusters.parquet")
    ml_forecasts_path = os.path.join("data", "gold", "gold_ml_forecasts.parquet")

    df_clusters = pd.read_parquet(ml_clusters_path) if os.path.exists(ml_clusters_path) else pd.DataFrame()
    df_forecasts = pd.read_parquet(ml_forecasts_path) if os.path.exists(ml_forecasts_path) else pd.DataFrame()

    m1, m2 = st.columns(2)
    with m1:
        st.markdown("#### Similar Country Groups (5-Year Average)")
        if not df_clusters.empty:
            fig_cluster = px.scatter(
                df_clusters,
                x="gdp_growth_pct",
                y="inflation_cpi_pct",
                color="regime_label",
                text="country_iso",
                size="trade_pct_gdp",
                size_max=32,
                labels={
                    "gdp_growth_pct": "Avg Growth (%)",
                    "inflation_cpi_pct": "Avg Price Rise (%)",
                    "regime_label": "Country Group"
                }
            )
            fig_cluster = style_plotly(fig_cluster, hovermode="closest")
            fig_cluster.update_traces(textposition="top center", textfont=dict(color=plotly_font_color))
            st.plotly_chart(fig_cluster, width="stretch")
        else:
            st.warning("Run `src/09_ml_models.py` to generate country groups.")

    with m2:
        st.markdown("#### Predicted Next-Year Growth Rate (%)")
        if not df_forecasts.empty:
            f_melt = df_forecasts.melt(
                id_vars=["country_name"],
                value_vars=["last_actual_gdp_growth", "predicted_gdp_growth"],
                var_name="Type",
                value_name="Growth (%)"
            )
            f_melt["Type"] = f_melt["Type"].map({
                "last_actual_gdp_growth": "Last Actual Year",
                "predicted_gdp_growth": "Predicted Next Year"
            })
            fig_fc = px.bar(
                f_melt,
                x="country_name",
                y="Growth (%)",
                color="Type",
                barmode="group",
                color_discrete_map={"Last Actual Year": accent_b5, "Predicted Next Year": "#10b981"},
                labels={"country_name": ""}
            )
            fig_fc = style_plotly(fig_fc, hovermode="closest")
            st.plotly_chart(fig_fc, width="stretch")
            st.caption(
                f"Accuracy Check — Avg Error: **{df_forecasts['model_mae'].iloc[0]:.2f}%** | "
                f"Fit Score (R²): **{df_forecasts['model_r2'].iloc[0]:.2f}**"
            )
        else:
            st.warning("Run `src/09_ml_models.py` to generate growth predictions.")

    st.divider()

    # Improved AI Data Analyst
    st.markdown("### 🤖 BRICS+ AI Data Analyst")
    st.caption("Ask in plain English — e.g., *'Predict Indian currency in 2057 vs USD'*, *'What changed after BRICS expansion?'*, *'Live FX rates'*, *'Next year forecast'*, or *'Compare India and China'*.")

    if "ai_messages" not in st.session_state:
        st.session_state.ai_messages = [
            {"role": "assistant", "content": "Hello! I am your BRICS+ Data Analyst. Ask me anything about the economy before and after BRICS expansion, live currency rates, future currency projections, next-year growth predictions, or specific countries."}
        ]

    for msg in st.session_state.ai_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    def answer_local_agent(query: str) -> str:
        q = query.lower()
        latest_y = int(df_wide["year"].max())
        latest_df = df_wide[df_wide["year"] == latest_y]

        # 1. BRICS-5 vs BRICS+ Expansion Difference
        if any(k in q for k in ["difference", "added", "expansion", "brics+", "new member", "before", "after", "compare bloc"]):
            b_snap = df_bloc[df_bloc["year"] == latest_y]
            lines = []
            for ind_key, ind_meta in INDICATOR_INFO.items():
                sub = b_snap[b_snap["indicator_name"] == ind_key]
                b5 = sub[sub["bloc_tier"] == "BRICS-5 (Original)"]["avg_value"]
                bp = sub[sub["bloc_tier"] == "BRICS+ (2024 Expansion)"]["avg_value"]
                if not b5.empty and not bp.empty:
                    lines.append(
                        f"- **{ind_meta['label']}**: BRICS-5 avg = **{fmt_val(b5.values[0], ind_meta['unit'])}** "
                        f"vs. BRICS+ avg = **{fmt_val(bp.values[0], ind_meta['unit'])}**"
                    )
            if lines:
                return (
                    f"Here is the major economic difference between **BRICS-5 (Original)** and the **BRICS+ (2024 Expansion)** "
                    f"in **{latest_y}**:\n" + "\n".join(lines) +
                    "\n\n*In short: Adding the new members expands total economic weight and trade reach, while the original BRICS-5 still holds a higher average economy size and population.*"
                )

        # 1B. Future Currency Projection (e.g., "Predict Indian currency in 2057 vs USD")
        year_match = re.search(r"\b(20\d{2}|21\d{2})\b", q)
        if year_match and any(k in q for k in ["predict", "forecast", "future", "will be", "projection"]) and any(k in q for k in ["currency", "fx", "usd", "dollar", "inr", "rupee", "brl", "cny", "zar", "exchange", "rate"]):
            target_year = int(year_match.group(1))
            country_map = {
                "india": "India", "indian": "India", "rupee": "India", "inr": "India",
                "china": "China", "chinese": "China", "yuan": "China", "cny": "China",
                "brazil": "Brazil", "brazilian": "Brazil", "real": "Brazil", "brl": "Brazil",
                "south africa": "South Africa", "rand": "South Africa", "zar": "South Africa",
            }
            target_country = None
            for k, v in country_map.items():
                if k in q:
                    target_country = v
                    break
            if not target_country:
                for c in df_fx["country_name"].unique():
                    if c.lower() in q:
                        target_country = c
                        break

            if target_country:
                sub_fx = df_fx[df_fx["country_name"] == target_country].dropna(subset=["fx_per_usd"]).sort_values("year")
                if len(sub_fx) >= 5:
                    slope, intercept = np.polyfit(sub_fx["year"], sub_fx["fx_per_usd"], 1)
                    pred_rate = slope * target_year + intercept
                    last_y = int(sub_fx["year"].max())
                    last_rate = float(sub_fx["fx_per_usd"].iloc[-1])
                    return (
                        f"### 🔮 Trend Projection: **{target_country}** Currency vs. USD in **{target_year}**\n"
                        f"- **Last Historical Rate ({last_y}):** 1 USD = **{last_rate:.2f}** local units\n"
                        f"- **Projected Rate ({target_year}):** 1 USD ≈ **{pred_rate:.2f}** local units *(linear trend)*\n\n"
                        f"*Note: This is a simple statistical trend line based on historical data ({int(sub_fx['year'].min())}–{last_y}). Real exchange rates in {target_year} will depend on inflation, central bank policy, and global events.*"
                    )
                return f"Not enough historical FX data for **{target_country}** to build a trend projection."
            return "Please mention a country or currency (e.g., *'Predict Indian currency in 2057 vs USD'*)."

        # 2. Live FX rates
        if any(k in q for k in ["live", "fx", "currency", "usd", "inr", "brl", "cny", "zar", "exchange", "rate"]):
            if os.path.exists(fx_live_path):
                fx = pd.read_parquet(fx_live_path)
                lines = [f"- **1 USD = {r['rate']:.4f} {r['currency']}** (Updated: {r['api_date']})" for _, r in fx.iterrows()]
                return "Here are the latest **Live Currency Rates**:\n" + "\n".join(lines)
            return "Live FX data isn't available yet. Start Kafka, `07_live_fx_producer.py`, and `08_live_fx_consumer.py`."

        # 3. Growth Forecasts
        if any(k in q for k in ["forecast", "predict", "next year", "future", "2026", "2027"]):
            if not df_forecasts.empty:
                top_f = df_forecasts.sort_values("predicted_gdp_growth", ascending=False).head(5)
                lines = [f"- **{r['country_name']}**: **{r['predicted_gdp_growth']:.2f}%** (last actual: {r['last_actual_gdp_growth']:.2f}%)" for _, r in top_f.iterrows()]
                return f"Top 5 **predicted growth rates for {int(df_forecasts['forecast_year'].iloc[0])}**:\n" + "\n".join(lines)
            return "Growth predictions aren't generated yet. Run `src/09_ml_models.py` first."

        # 4. Country Groups (Clusters)
        if any(k in q for k in ["cluster", "group", "regime", "similar", "kmeans"]):
            if not df_clusters.empty:
                lines = [f"- **{r['country_name']}**: *{r['regime_label']}* (Growth: {r['gdp_growth_pct']:.2f}%, Inflation: {r['inflation_cpi_pct']:.2f}%)" for _, r in df_clusters.iterrows()]
                return "**Country Groups based on 5-year averages:**\n" + "\n".join(lines)
            return "Country groups aren't generated yet. Run `src/09_ml_models.py` first."

        # 5. Inflation Leader / Lowest
        if "inflation" in q or "price" in q:
            sub = latest_df.dropna(subset=["inflation_cpi_pct"]).sort_values("inflation_cpi_pct", ascending=False)
            if not sub.empty:
                hi, lo = sub.iloc[0], sub.iloc[-1]
                return (
                    f"In **{latest_y}**:\n"
                    f"- **Highest Inflation:** {hi['country_name']} (**{hi['inflation_cpi_pct']:.2f}%**)\n"
                    f"- **Lowest Inflation:** {lo['country_name']} (**{lo['inflation_cpi_pct']:.2f}%**)"
                )

        # 6. Trade Leader
        if "trade" in q:
            sub = latest_df.dropna(subset=["trade_pct_gdp"]).sort_values("trade_pct_gdp", ascending=False)
            if not sub.empty:
                hi = sub.iloc[0]
                return f"In **{latest_y}**, **{hi['country_name']}** had the highest trade openness at **{hi['trade_pct_gdp']:.2f}% of GDP**."

        # 7. Population Leader
        if "population" in q or "people" in q:
            sub = latest_df.dropna(subset=["population_total"]).sort_values("population_total", ascending=False)
            if not sub.empty:
                top3 = [f"- **{r['country_name']}**: {fmt_val(r['population_total'], 'People')}" for _, r in sub.head(3).iterrows()]
                return f"Top 3 **most populated BRICS+ countries ({latest_y})**:\n" + "\n".join(top3)

        # 8. Specific Country Lookup / Comparison
        mentioned = [c for c in latest_df["country_name"].unique() if c.lower() in q]
        if mentioned or "growth" in q or "gdp" in q:
            if mentioned:
                lines = []
                for c in mentioned:
                    row = latest_df[latest_df["country_name"] == c].iloc[0]
                    lines.append(
                        f"- **{c} ({latest_y})**: Economy = **{fmt_val(row['gdp_current_usd'], 'USD')}**, "
                        f"Growth = **{fmt_val(row['gdp_growth_pct'], '%')}**, "
                        f"Inflation = **{fmt_val(row['inflation_cpi_pct'], '%')}**, "
                        f"Trade = **{fmt_val(row['trade_pct_gdp'], '%')}**"
                    )
                return "Here is the side-by-side summary:\n" + "\n".join(lines)
            top = latest_df.dropna(subset=["gdp_growth_pct"]).sort_values("gdp_growth_pct", ascending=False).iloc[0]
            return f"In **{latest_y}**, **{top['country_name']}** led BRICS+ economic growth at **{top['gdp_growth_pct']:.2f}%**."

        return (
            "I can help with any of these questions:\n"
            "- *Predict Indian currency in 2057 vs USD*\n"
            "- *What is the difference in BRICS economy after countries were added?*\n"
            "- *What are the live FX rates?*\n"
            "- *Show next year's growth forecast*\n"
            "- *Which country has the highest inflation or trade?*\n"
            "- *Compare India and China*"
        )

    user_prompt = st.chat_input("Ask a question about BRICS+ data...")
    if user_prompt:
        st.session_state.ai_messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        reply = answer_local_agent(user_prompt)
        st.session_state.ai_messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)