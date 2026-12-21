import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="BRICS+ Macro-Economic & Trade Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# 1. THEME TOGGLE & HIGH-CONTRAST CSS + ZOOM HOVER EFFECTS
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### <span class='zoom-icon'>🌍</span> BRICS+ Lakehouse", unsafe_allow_html=True)
    st.caption("Macro-Economic & Trade Intelligence")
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
else:
    bg_color = "#f1f5f9"
    card_bg = "#ffffff"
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

st.markdown(f"""
<style>
    /* Global high-contrast background and text */
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
    }}
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp span {{
        color: {text_color};
    }}
    /* Make tabs super clear and add zoom hover */
    button[data-baseweb="tab"] {{
        font-weight: 700 !important;
        color: {muted_color} !important;
        padding: 10px 18px !important;
        border-radius: 10px 10px 0 0 !important;
        transition: transform 0.2s ease, background-color 0.2s ease, color 0.2s ease !important;
    }}
    button[data-baseweb="tab"]:hover {{
        transform: scale(1.06) !important;
        color: {text_color} !important;
        background-color: {'rgba(255,255,255,0.08)' if is_dark else 'rgba(2,132,199,0.1)'} !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {accent_b5} !important;
        border-bottom: 3px solid {accent_b5} !important;
    }}
    /* Smooth zoom-out / pop hover for icons, badges, and buttons */
    .zoom-icon {{
        display: inline-block;
        transition: transform 0.22s ease;
        cursor: pointer;
    }}
    .zoom-icon:hover {{
        transform: scale(1.45);
    }}
    .hero-banner {{
        background: linear-gradient(135deg, {card_bg} 0%, {'#1e293b' if is_dark else '#e0f2fe'} 100%);
        border: 1px solid {border_color};
        border-radius: 16px;
        padding: 22px 28px;
        margin-bottom: 18px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.06);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }}
    .hero-banner:hover {{
        transform: scale(1.01);
        box-shadow: 0 10px 24px rgba(0,0,0,0.12);
    }}
    .hero-title {{
        font-size: 1.9rem;
        font-weight: 800;
        color: {text_color};
        margin: 0 0 6px 0;
    }}
    .hero-sub {{
        font-size: 0.96rem;
        color: {muted_color};
        margin: 0;
    }}
    /* KPI Cards with Zoom Hover */
    .kpi-card {{
        background-color: {card_bg};
        border: 1px solid {border_color};
        border-radius: 14px;
        padding: 16px 18px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
        transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
        cursor: default;
        height: 100%;
    }}
    .kpi-card:hover {{
        transform: scale(1.05);
        box-shadow: 0 12px 26px rgba(0,0,0,0.16);
        border-color: {accent_b5};
        z-index: 10;
    }}
    .kpi-icon {{
        display: inline-block;
        font-size: 1.3rem;
        margin-right: 6px;
        transition: transform 0.22s ease;
    }}
    .kpi-card:hover .kpi-icon {{
        transform: scale(1.35);
    }}
    .kpi-label {{
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: {muted_color};
        margin-bottom: 6px;
    }}
    .kpi-value {{
        font-size: 1.65rem;
        font-weight: 800;
        color: {text_color};
        line-height: 1.2;
    }}
    .kpi-sub {{
        font-size: 0.82rem;
        margin-top: 6px;
        font-weight: 600;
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
    /* Plain-English Insight Callout Box */
    .insight-box {{
        background-color: {insight_bg};
        border-left: 5px solid {insight_border};
        border-top: 1px solid {border_color};
        border-right: 1px solid {border_color};
        border-bottom: 1px solid {border_color};
        border-radius: 0 12px 12px 0;
        padding: 13px 18px;
        font-size: 0.92rem;
        line-height: 1.5;
        color: {text_color};
        margin-top: 8px;
        margin-bottom: 18px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}
    .insight-box:hover {{
        transform: scale(1.015);
        box-shadow: 0 6px 16px rgba(0,0,0,0.08);
    }}
    /* Keep sidebar crisp dark with readable white text */
    section[data-testid="stSidebar"] * {{
        color: #f8fafc !important;
    }}
    div[data-testid="stDownloadButton"] > button {{
        transition: transform 0.2s ease !important;
    }}
    div[data-testid="stDownloadButton"] > button:hover {{
        transform: scale(1.06) !important;
    }}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. METADATA & DATA LOADING
# ---------------------------------------------------------
INDICATOR_INFO = {
    "gdp_current_usd": {
        "label": "GDP (Current US$)",
        "unit": "USD",
        "icon": "💰",
        "desc": "The total dollar value of all goods and services a country produces in a year. Higher means a bigger economy."
    },
    "gdp_growth_pct": {
        "label": "GDP Growth (% Annual)",
        "unit": "%",
        "icon": "📈",
        "desc": "How fast a country's economy grew (or shrank) compared to the year before. Positive = growing, Negative = shrinking."
    },
    "trade_pct_gdp": {
        "label": "Trade (% of GDP)",
        "unit": "%",
        "icon": "🚢",
        "desc": "Total exports plus imports compared to the size of the economy. Higher means the country trades more with the world."
    },
    "inflation_cpi_pct": {
        "label": "Inflation (CPI % Annual)",
        "unit": "%",
        "icon": "🛒",
        "desc": "How fast everyday prices (food, fuel, goods) went up compared to last year. Lower and steady is usually healthier."
    },
    "population_total": {
        "label": "Total Population",
        "unit": "People",
        "icon": "👥",
        "desc": "The total number of people living in the country during that year. More people can mean a bigger market and workforce."
    }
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

def style_plotly(fig):
    """Apply crisp high-contrast font & grid colors so charts are always readable."""
    fig.update_layout(
        template=plotly_template,
        paper_bgcolor=card_bg,
        plot_bgcolor=card_bg,
        font=dict(color=plotly_font_color, size=13),
        xaxis=dict(gridcolor=grid_color, tickfont=dict(color=plotly_font_color), title_font=dict(color=plotly_font_color)),
        yaxis=dict(gridcolor=grid_color, tickfont=dict(color=plotly_font_color), title_font=dict(color=plotly_font_color)),
        legend=dict(font=dict(color=plotly_font_color)),
        margin=dict(l=14, r=14, t=28, b=14),
        hovermode="x unified"
    )
    return fig

# ---------------------------------------------------------
# 3. SIDEBAR CONTROLS & PRESET VIEWS
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("#### <span class='zoom-icon'>⚡</span> Quick Presets", unsafe_allow_html=True)
    preset = st.selectbox(
        "Preset View",
        ["Custom", "Latest Snapshot (2025)", "COVID-19 Shock (2020)", "Post-2010 Growth"],
        index=0,
        label_visibility="collapsed"
    )

    st.markdown("#### <span class='zoom-icon'>🎛️</span> Dashboard Controls", unsafe_allow_html=True)
    selected_indicator = st.selectbox(
        "1. Select Indicator",
        options=list(INDICATOR_INFO.keys()),
        format_func=lambda k: f"{INDICATOR_INFO[k]['icon']}  {INDICATOR_INFO[k]['label']}",
        index=4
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
        "2. Snapshot Year (KPIs & Ranking)",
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
        "4. Compare Specific Countries",
        options=all_countries,
        default=["India", "China", "Brazil", "Saudi Arabia", "United Arab Emirates"]
    )

# ---------------------------------------------------------
# 4. HERO HEADER & FILTERED DATA
# ---------------------------------------------------------
st.markdown(f"""
<div class="hero-banner">
    <div class="hero-title"><span class="zoom-icon">🌍</span> BRICS+ Macro-Economic &amp; Trade Intelligence Lakehouse</div>
    <p class="hero-sub">
        Easy-to-understand comparison of <strong>BRICS-5 (Original)</strong> vs. <strong>BRICS+ (2024 Expansion)</strong>
        using World Bank Open Data (2000–2025) &nbsp;|&nbsp; Hover over any card or icon to zoom!
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="insight-box">
    <span class="zoom-icon">{info['icon']}</span> &nbsp;<strong>What is {info['label']}?</strong><br>
    {info['desc']}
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
# 5. FOUR EXECUTIVE KPI CARDS (ZOOM ON HOVER)
# ---------------------------------------------------------
b5_row = bloc_year[bloc_year["bloc_tier"] == "BRICS-5 (Original)"]
bp_row = bloc_year[bloc_year["bloc_tier"] == "BRICS+ (2024 Expansion)"]

b5_val = b5_row["avg_value"].values[0] if not b5_row.empty else None
bp_val = bp_row["avg_value"].values[0] if not bp_row.empty else None
b5_cnt = int(b5_row["country_count"].values[0]) if not b5_row.empty else 0
bp_cnt = int(bp_row["country_count"].values[0]) if not bp_row.empty else 0

top_country = wide_year.iloc[0]["country_name"] if not wide_year.empty else "N/A"
top_val = wide_year.iloc[0][selected_indicator] if not wide_year.empty else None

gap_str = "N/A"
gap_color = muted_color
if b5_val is not None and bp_val is not None:
    diff = bp_val - b5_val
    if info["unit"] == "%":
        gap_str = f"{diff:+,.2f}%"
    else:
        gap_str = fmt_val(abs(diff), info["unit"]) + (" higher" if diff > 0 else " lower")
    gap_color = "#10b981" if diff >= 0 else "#ef4444"

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label"><span class="kpi-icon">🔵</span><span class="pill-b5">BRICS-5</span> Avg ({selected_year})</div>
        <div class="kpi-value">{fmt_val(b5_val, info['unit'])}</div>
        <div class="kpi-sub" style="color:{muted_color};">Average across {b5_cnt} original countries</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label"><span class="kpi-icon">🟣</span><span class="pill-bp">BRICS+</span> Avg ({selected_year})</div>
        <div class="kpi-value">{fmt_val(bp_val, info['unit'])}</div>
        <div class="kpi-sub" style="color:{muted_color};">Average across {bp_cnt} new 2024 members</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label"><span class="kpi-icon">⚖️</span>Gap (BRICS+ vs BRICS-5)</div>
        <div class="kpi-value" style="color:{gap_color};">{gap_str}</div>
        <div class="kpi-sub" style="color:{muted_color};">How far apart the two groups are</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label"><span class="kpi-icon">🏆</span>#1 Country ({selected_year})</div>
        <div class="kpi-value">{top_country}</div>
        <div class="kpi-sub" style="color:#10b981;">Value: {fmt_val(top_val, info['unit'])}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------
# 6. FOUR INTERACTIVE TABS WITH SIMPLE-ENGLISH INSIGHTS
# ---------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview (Bloc Comparison)",
    "🔎 Country Deep Dive",
    "💱 Currency vs. USD",
    "📋 Gold Data Table & CSV"
])

with tab1:
    c_left, c_right = st.columns([1.2, 1])

    with c_left:
        st.markdown(f"#### Bloc Trend ({year_range[0]}–{year_range[1]})")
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

        # Auto-generated plain-English takeaway
        b5_t = bloc_trend[bloc_trend["bloc_tier"] == "BRICS-5 (Original)"].sort_values("year")
        if len(b5_t) >= 2:
            start_v, end_v = b5_t["avg_value"].iloc[0], b5_t["avg_value"].iloc[-1]
            direction = "went UP" if end_v > start_v else "went DOWN"
            st.markdown(f"""
            <div class="insight-box">
                <strong>💡 Simple Takeaway (Line Chart):</strong><br>
                Each line shows the average for a whole group over time. From <strong>{year_range[0]} to {year_range[1]}</strong>,
                the original <strong>BRICS-5</strong> average <strong>{direction}</strong> from
                <strong>{fmt_val(start_v, info['unit'])}</strong> to <strong>{fmt_val(end_v, info['unit'])}</strong>.
                Hover over any dot to see the exact yearly number.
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
            labels={"country_name": "", selected_indicator: info["label"], "bloc_tier": "Group"}
        )
        fig_bar = style_plotly(fig_bar)
        fig_bar.update_traces(textposition="outside", textfont=dict(color=plotly_font_color))
        fig_bar.update_layout(yaxis=dict(categoryorder="total ascending"), showlegend=False, hovermode="y")
        st.plotly_chart(fig_bar, width="stretch")

        if len(wide_year) >= 2:
            low_country = wide_year.iloc[-1]["country_name"]
            low_val = wide_year.iloc[-1][selected_indicator]
            st.markdown(f"""
            <div class="insight-box">
                <strong>💡 Simple Takeaway (Bar Chart):</strong><br>
                In <strong>{selected_year}</strong>, <strong>{top_country}</strong> is #1 with
                <strong>{fmt_val(top_val, info['unit'])}</strong>, while <strong>{low_country}</strong> is the lowest with
                <strong>{fmt_val(low_val, info['unit'])}</strong>.
                Blue bars = original BRICS-5; Purple bars = new 2024 BRICS+ members.
            </div>
            """, unsafe_allow_html=True)

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"#### Compare Specific Countries ({year_range[0]}–{year_range[1]})")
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
                <strong>💡 How to Read This Chart:</strong><br>
                Compare the exact countries you picked in the sidebar side by side.
                A line climbing up means that country is increasing in <strong>{info['label']}</strong>.
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("Select at least one country from the left sidebar.")

    with c2:
        st.markdown(f"#### Growth vs. Inflation Map ({selected_year})")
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
                    "gdp_growth_pct": "GDP Growth (%)",
                    "inflation_cpi_pct": "Inflation CPI (%)",
                    "bloc_tier": "Group"
                }
            )
            fig_quad = style_plotly(fig_quad)
            fig_quad.update_traces(textposition="top center", textfont=dict(color=plotly_font_color))
            fig_quad.add_vline(x=quad_df["gdp_growth_pct"].median(), line_dash="dash", line_color=muted_color, opacity=0.6)
            fig_quad.add_hline(y=quad_df["inflation_cpi_pct"].median(), line_dash="dash", line_color=muted_color, opacity=0.6)
            fig_quad.update_layout(hovermode="closest")
            st.plotly_chart(fig_quad, width="stretch")
            st.markdown("""
            <div class="insight-box">
                <strong>💡 How to Read This Bubble Chart:</strong><br>
                • <strong>Bottom-Right (Best Zone):</strong> Fast economic growth + low price rise (inflation).<br>
                • <strong>Top-Left (Caution Zone):</strong> Slower growth + high price rise.<br>
                • <strong>Bubble Size:</strong> Bigger bubble = larger population.
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("Not enough data for this year's Growth vs. Inflation map.")

with tab3:
    fx_c1, fx_c2 = st.columns([2, 1])
    with fx_c1:
        st.markdown("#### 💱 Local Currency vs. 1 US Dollar (USD)")
    with fx_c2:
        fx_mode = st.radio(
            "View Mode",
            ["Raw (LCU per 1 USD)", "Indexed (Start Year = 100)"],
            horizontal=True
        )

    fx_years = sorted(df_fx["year"].unique(), reverse=True)
    fx_year_sel = st.selectbox("Select Snapshot Year for Currency Bar Chart", fx_years, index=0)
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
        fig_fx_bar = style_plotly(fig_fx_bar)
        fig_fx_bar.update_layout(showlegend=False, hovermode="x")
        st.plotly_chart(fig_fx_bar, width="stretch")

    with f2:
        if selected_countries:
            fx_trend = df_fx[
                (df_fx["country_name"].isin(selected_countries)) &
                (df_fx["year"].between(year_range[0], year_range[1]))
            ].sort_values("year").copy()

            y_col = "fx_per_usd"
            y_label = "Units per 1 USD"
            if fx_mode == "Indexed (Start Year = 100)" and not fx_trend.empty:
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
        else:
            st.warning("Select at least one country from the left sidebar.")

    st.markdown("""
    <div class="insight-box">
        <strong>💡 Simple Takeaway (Currency vs. USD):</strong><br>
        This shows how many units of a country's own money are needed to buy <strong>$1 US Dollar</strong>.
        If the line goes <strong>UP</strong>, that country's currency got <strong>weaker</strong> against the US Dollar.
        Switch to <strong>Indexed (Start Year = 100)</strong> to compare every country fairly from the same starting point!
    </div>
    """, unsafe_allow_html=True)

with tab4:
    st.markdown(f"#### Cleaned Gold Table — {selected_year}")
    search_q = st.text_input("Search by country name or ISO code:", "")
    table_df = wide_year.drop(columns=["pretty_label"], errors="ignore").copy()
    if search_q:
        table_df = table_df[
            table_df["country_name"].str.contains(search_q, case=False, na=False) |
            table_df["country_iso"].str.contains(search_q, case=False, na=False)
        ]

    st.dataframe(table_df, width="stretch", hide_index=True)

    csv_data = table_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=f"⬇️ Download {selected_year} Gold Data as CSV",
        data=csv_data,
        file_name=f"brics_gold_{selected_year}.csv",
        mime="text/csv"
    )