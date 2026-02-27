"""
Jeep Grand Cherokee — CY26 Price Positioning Simulator
Streamlit app · deploy en Streamlit Cloud
"""

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

# ─── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Jeep GC · CY26 Pricing Simulator",
    page_icon="🏔️",
    layout="wide",
)

# ─── ESTILOS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Fondo oscuro general */
  .stApp { background-color: #0d0d0d; color: #e8e8e8; }
  [data-testid="stSidebar"] { background-color: #111111; border-right: 1px solid #2a2a2a; }
  [data-testid="stSidebar"] * { color: #e8e8e8 !important; }

  /* Sliders */
  .stSlider > label { color: #F0B429 !important; font-weight: 600 !important; }
  .stSlider [data-baseweb="slider"] { padding: 4px 0; }

  /* KPI cards */
  .kpi-card {
    background: #161616;
    border: 1px solid #2a2a2a;
    border-radius: 10px;
    padding: 16px 20px;
    text-align: center;
    height: 100%;
  }
  .kpi-label { color: #666; font-size: 0.72em; text-transform: uppercase;
                letter-spacing: 1.5px; margin-bottom: 4px; }
  .kpi-value { font-size: 1.6em; font-weight: 700; line-height: 1.1; }
  .kpi-delta { font-size: 0.82em; color: #888; margin-top: 4px; }
  .kpi-up   { color: #4ade80; }
  .kpi-down { color: #f87171; }
  .kpi-hero { border: 1px solid #E31837 !important; background: #1a0505 !important; }

  /* Divider */
  hr { border-color: #2a2a2a !important; }

  /* Hide Streamlit branding */
  footer { display: none; }
  #MainMenu { display: none; }
</style>
""", unsafe_allow_html=True)

# ─── CONSTANTES ───────────────────────────────────────────────────────────────
AED_USD     = 3.6725
DARK_BG     = "#0d0d0d"
PANEL_BG    = "#161616"
GRID_CLR    = "#2a2a2a"
TEXT_CLR    = "#e8e8e8"
JEEP_RED    = "#E31837"
JEEP_GREY   = "#8c8c8c"
GOLD        = "#F0B429"

BRAND_COLORS = {
    "LC Prado":    "#F0B429",
    "Highlander":  "#60A5FA",
    "Everest":     "#34D399",
    "CX-90":       "#A78BFA",
    "Teramont":    "#FB923C",
    "Pathfinder":  "#F472B6",
    "GC 2025":     JEEP_GREY,
    "GC 2026":     JEEP_RED,
}

# ─── DATOS BASE ───────────────────────────────────────────────────────────────
COMPETITORS = [
    ("LC Prado",   "TXR",            199_900,  900),
    ("LC Prado",   "GXR",            219_900, 1800),
    ("LC Prado",   "GXL",            229_900, 2700),
    ("LC Prado",   "ADVENTURE",      254_900, 2700),
    ("LC Prado",   "VXR",            264_900,  900),
    ("Highlander", "TXR",            175_900, 2200),
    ("Highlander", "GXR",            205_900, 2200),
    ("Everest",    "XLS",            160_545,  860),
    ("Everest",    "XLT",            171_045, 2580),
    ("Everest",    "LIMITED",        202_545,  860),
    ("CX-90",      "PREFERRED PLUS", 165_000,  640),
    ("CX-90",      "PREMIUM",        210_000, 1920),
    ("CX-90",      "PREMIUM PLUS",   231_000,  640),
    ("Teramont",   "TXR",            165_500,  280),
    ("Teramont",   "GXR",            206_000,  560),
    ("Teramont",   "GXL",            211_560,  840),
    ("Teramont",   "ADVENTURE",      231_000,  840),
    ("Teramont",   "VXR",            236_771,  280),
    ("Pathfinder", "S",              267_000,  170),
    ("Pathfinder", "SV",             287_000, 1360),
    ("Pathfinder", "SL",             327_000,  170),
]

GC25_TRIMS = [
    ("LAREDO",          189_999,  140,  3_000),
    ("LIMITED PLUS",    239_999,  490,  4_700),
    ("LIMITED PLUS 7S", 249_999,  210,  5_100),
    ("OVERLAND",        279_999,  350,  6_100),
    ("SUMMIT",          334_999,  210,  8_000),
]

# ─── CÁLCULOS ─────────────────────────────────────────────────────────────────
@st.cache_data
def get_base_data():
    gc25 = pd.DataFrame(GC25_TRIMS, columns=["trim","price","volume","margin_usd"])
    gc25["brand"] = "GC 2025"
    gc25["mass_profit"] = gc25["volume"] * gc25["margin_usd"]
    comp = pd.DataFrame(COMPETITORS, columns=["brand","trim","price","volume"])
    return gc25, comp


def kpis(df):
    v = df["volume"].sum()
    return {
        "avg_price": (df["price"] * df["volume"]).sum() / v,
        "total_vol":  v,
        "avg_margin": (df["margin_usd"] * df["volume"]).sum() / v,
        "mass_profit": (df["volume"] * df["margin_usd"]).sum(),
    }


def calc_gc26(new_price_aed, new_volume, passthrough, gc25_df, k25):
    ratio_p = new_price_aed / k25["avg_price"]
    ratio_v = new_volume    / k25["total_vol"]
    df = gc25_df.copy()
    df["brand"]      = "GC 2026"
    df["price"]      = (gc25_df["price"]  * ratio_p).round(0).astype(int)
    df["volume"]     = (gc25_df["volume"] * ratio_v).round(0).astype(int)
    delta_usd        = (df["price"] - gc25_df["price"]) / AED_USD
    df["margin_usd"] = (gc25_df["margin_usd"] + delta_usd * passthrough / 100).round(0).astype(int)
    df["mass_profit"] = df["volume"] * df["margin_usd"]
    return df


# ─── GRÁFICOS ─────────────────────────────────────────────────────────────────

def bubble_chart(gc25, gc26, comp):
    brand_x = {
        "Everest": 1, "CX-90": 2, "Highlander": 3, "Teramont": 4,
        "LC Prado": 5, "Pathfinder": 6, "GC 2025": 7, "GC 2026": 8,
    }
    fig = go.Figure()

    # Competidores
    for brand, grp in comp.groupby("brand"):
        fig.add_trace(go.Scatter(
            x=[brand_x[brand]] * len(grp), y=grp["price"],
            mode="markers", name=brand,
            marker=dict(size=np.sqrt(grp["volume"]) * 1.8, color=BRAND_COLORS[brand],
                        opacity=0.80, sizemode="diameter",
                        line=dict(width=1, color="rgba(255,255,255,0.15)")),
            text=[f"<b>{brand}</b> · {r.trim}<br>AED {r.price:,.0f} · {r.volume:,} u"
                  for _, r in grp.iterrows()],
            hoverinfo="text", legendgroup=brand,
        ))

    # GC 2025
    fig.add_trace(go.Scatter(
        x=[7]*len(gc25), y=gc25["price"], mode="markers", name="GC 2025",
        marker=dict(size=np.sqrt(gc25["volume"]) * 1.8, color=JEEP_GREY,
                    opacity=0.85, sizemode="diameter",
                    line=dict(width=2, color="white")),
        text=[f"<b>GC 2025</b> · {r.trim}<br>AED {r.price:,.0f} · {r.volume} u · Margin USD {r.margin_usd:,}"
              for _, r in gc25.iterrows()],
        hoverinfo="text",
    ))

    # GC 2026
    fig.add_trace(go.Scatter(
        x=[8]*len(gc26), y=gc26["price"], mode="markers", name="GC 2026",
        marker=dict(size=np.sqrt(gc26["volume"]) * 1.8, color=JEEP_RED,
                    opacity=0.95, sizemode="diameter",
                    line=dict(width=2.5, color="white")),
        text=[f"<b>GC 2026</b> · {r.trim}<br>AED {r.price:,.0f} · {r.volume} u · Margin USD {r.margin_usd:,}"
              for _, r in gc26.iterrows()],
        hoverinfo="text",
    ))

    labels = ["", "Everest", "CX-90", "Highlander", "Teramont",
              "LC Prado", "Pathfinder", "GC 2025", "GC 2026"]
    avg25 = (gc25["price"] * gc25["volume"]).sum() / gc25["volume"].sum()
    avg26 = (gc26["price"] * gc26["volume"]).sum() / gc26["volume"].sum()

    fig.add_hline(y=avg25, line=dict(color=JEEP_GREY, dash="dot", width=1.2),
                  annotation=dict(text=f"CY25 avg  AED {avg25:,.0f}",
                                  font=dict(color=JEEP_GREY, size=10), bgcolor=DARK_BG, x=1))
    fig.add_hline(y=avg26, line=dict(color=JEEP_RED,  dash="dot", width=1.5),
                  annotation=dict(text=f"CY26 avg  AED {avg26:,.0f}",
                                  font=dict(color=JEEP_RED,  size=10), bgcolor=DARK_BG, x=0.85))

    fig.update_layout(
        title=dict(text="E-SUV MSRP per Grade · UAE Market · bubble size = volume",
                   font=dict(color=TEXT_CLR, size=15), x=0.5, xanchor="center"),
        plot_bgcolor=PANEL_BG, paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_CLR, family="Arial"),
        xaxis=dict(ticktext=labels, tickvals=list(range(len(labels))),
                   range=[0.3, 8.7], showgrid=False, zeroline=False, tickfont=dict(size=12)),
        yaxis=dict(title="MSRP (AED)", tickformat="AED ,.0f",
                   gridcolor=GRID_CLR, zeroline=False, range=[120_000, 380_000]),
        legend=dict(bgcolor="rgba(22,22,22,0.9)", bordercolor=GRID_CLR, borderwidth=1,
                    orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
        height=520, margin=dict(l=70, r=30, t=60, b=100), hovermode="closest",
    )
    return fig


def kpi_bar_chart(k25, k26):
    fig = make_subplots(rows=1, cols=3,
                        subplot_titles=["Volume (units)", "Avg Unit Margin (USD)", "Mass Profit (USD M)"],
                        horizontal_spacing=0.12)

    def pct(new, old): return (new - old) / old * 100 if old else 0

    datasets = [
        (k25["total_vol"],              k26["total_vol"],              "{:,.0f}",     1),
        (k25["avg_margin"],             k26["avg_margin"],             "USD {:,.0f}", 2),
        (k25["mass_profit"] / 1e6,      k26["mass_profit"] / 1e6,      "USD {:.2f}M", 3),
    ]

    for i, (v25, v26, fmt, col) in enumerate(datasets):
        p = pct(v26, v25)
        arrow = "▲" if p >= 0 else "▼"
        clr   = "#4ade80" if p >= 0 else "#f87171"

        for name, val, color, show in [("CY25", v25, JEEP_GREY, i==0), ("CY26", v26, JEEP_RED, i==0)]:
            fig.add_trace(go.Bar(
                name=name, x=[name], y=[val],
                marker_color=color,
                text=[fmt.format(val)], textposition="outside",
                textfont=dict(size=11, color=TEXT_CLR),
                showlegend=show, legendgroup=name, width=0.38,
            ), row=1, col=col)

        max_v = max(v25, v26)
        fig.add_annotation(
            xref=f"x{col if col>1 else ''}", yref=f"y{col if col>1 else ''}",
            x="CY26", y=max_v * 1.22,
            text=f"<b>{arrow} {abs(p):.0f}%</b>",
            showarrow=False, font=dict(size=14, color=clr),
        )

    fig.update_layout(
        plot_bgcolor=PANEL_BG, paper_bgcolor=DARK_BG,
        font=dict(color=TEXT_CLR, family="Arial"),
        barmode="group", bargroupgap=0.2,
        legend=dict(bgcolor="rgba(22,22,22,0.9)", bordercolor=GRID_CLR, borderwidth=1,
                    orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
        height=360, margin=dict(l=50, r=30, t=60, b=80),
    )
    for a in ["xaxis","xaxis2","xaxis3"]: fig.update_layout(**{a: dict(showgrid=False, zeroline=False)})
    for a in ["yaxis","yaxis2","yaxis3"]: fig.update_layout(**{a: dict(gridcolor=GRID_CLR, zeroline=False)})
    return fig


def trim_table(gc25, gc26, k25, k26):
    trims   = list(gc25["trim"]) + ["⎯ TOTAL / AVG"]
    p25_l   = list(gc25["price"])         + [int(k25["avg_price"])]
    p26_l   = list(gc26["price"])         + [int(k26["avg_price"])]
    v25_l   = list(gc25["volume"])        + [int(k25["total_vol"])]
    v26_l   = list(gc26["volume"])        + [int(k26["total_vol"])]
    m25_l   = list(gc25["margin_usd"])    + [int(k25["avg_margin"])]
    m26_l   = list(gc26["margin_usd"])    + [int(k26["avg_margin"])]
    mp25_l  = list(gc25["mass_profit"])   + [int(k25["mass_profit"])]
    mp26_l  = list(gc26["mass_profit"])   + [int(k26["mass_profit"])]

    n = len(trims)
    row_bg = [["#1a1a1a" if i%2==0 else "#222222"]*n for _ in range(9)]
    for col in row_bg: col[-1] = "#0d0d0d"

    def delta_cell(new, old):
        if old == 0: return "–"
        p = (new - old) / old * 100
        s = "+" if p >= 0 else ""
        return f"{s}{p:.0f}%"

    delta_p  = [delta_cell(p26_l[i], p25_l[i]) for i in range(n)]
    delta_v  = [delta_cell(v26_l[i], v25_l[i]) for i in range(n)]
    delta_mp = [delta_cell(mp26_l[i], mp25_l[i]) for i in range(n)]

    fig = go.Figure(data=[go.Table(
        columnwidth=[130, 100, 100, 60, 75, 70, 95, 95, 90],
        header=dict(
            values=["<b>TRIM</b>",
                    "<b>MSRP 25</b>", "<b>MSRP 26</b>",
                    "<b>Vol 25</b>",  "<b>Vol 26</b>",  "<b>Δ Vol</b>",
                    "<b>Margin 25</b>","<b>Margin 26</b>",
                    "<b>Δ Mass Profit</b>"],
            fill_color="#111111",
            font=dict(color=[TEXT_CLR, JEEP_GREY, JEEP_RED,
                              JEEP_GREY, JEEP_RED, GOLD,
                              JEEP_GREY, JEEP_RED, GOLD], size=11),
            align="center", height=30,
        ),
        cells=dict(
            values=[
                trims,
                [f"AED {v:,.0f}" for v in p25_l],
                [f"AED {v:,.0f}" for v in p26_l],
                [f"{v:,}" for v in v25_l],
                [f"{v:,}" for v in v26_l],
                delta_v,
                [f"USD {v:,}" for v in m25_l],
                [f"USD {v:,}" for v in m26_l],
                delta_mp,
            ],
            fill_color=row_bg,
            font=dict(
                color=[TEXT_CLR, JEEP_GREY, JEEP_RED, JEEP_GREY, JEEP_RED, GOLD,
                       JEEP_GREY, JEEP_RED, GOLD],
                size=11,
            ),
            align=["left"] + ["center"]*8,
            height=27,
        ),
    )])
    fig.update_layout(
        paper_bgcolor=DARK_BG, font=dict(color=TEXT_CLR, family="Arial"),
        margin=dict(l=0, r=0, t=0, b=0),
        height=n * 29 + 60,
    )
    return fig


# ─── UI PRINCIPAL ─────────────────────────────────────────────────────────────

def main():
    gc25_df, comp_df = get_base_data()
    k25 = kpis(gc25_df)

    # ── Sidebar: controles ──
    with st.sidebar:
        st.markdown(f"""
        <div style='text-align:center; padding:10px 0 20px'>
          <span style='font-size:2em'>🏔️</span><br>
          <span style='color:{JEEP_RED}; font-size:1.1em; font-weight:700'>Grand Cherokee</span><br>
          <span style='color:#666; font-size:0.8em'>CY26 Pricing Simulator</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"<span style='color:{GOLD}; font-weight:600'>💰 Avg MSRP CY26 (AED)</span>",
                    unsafe_allow_html=True)
        st.caption(f"Ref CY25: AED {k25['avg_price']:,.0f}")
        new_price = st.slider("avg_price", min_value=180_000, max_value=340_000,
                              value=int(k25["avg_price"]), step=1_000,
                              format="AED %d", label_visibility="collapsed")

        st.markdown("---")

        st.markdown(f"<span style='color:{GOLD}; font-weight:600'>📦 Total Volume CY26 (units)</span>",
                    unsafe_allow_html=True)
        st.caption(f"Ref CY25: {k25['total_vol']:,} u")
        new_volume = st.slider("volume", min_value=500, max_value=5_000,
                               value=int(k25["total_vol"]), step=50,
                               format="%d u", label_visibility="collapsed")

        st.markdown("---")

        st.markdown(f"<span style='color:{GOLD}; font-weight:600'>📊 Price → Margin Passthrough (%)</span>",
                    unsafe_allow_html=True)
        st.caption("Qué % del Δ precio va a margen unitario")
        passthrough = st.slider("passthrough", min_value=0, max_value=100,
                                value=100, step=5, format="%d%%",
                                label_visibility="collapsed")

        st.markdown("---")
        st.markdown(f"""
        <div style='color:#444; font-size:0.72em; line-height:1.5'>
          Los precios de los trims se escalan proporcionalmente al cambio de precio medio.<br>
          El volumen mantiene el mismo mix % que CY25.
        </div>
        """, unsafe_allow_html=True)

    # ── Calcular escenario ──
    gc26_df = calc_gc26(new_price, new_volume, passthrough, gc25_df, k25)
    k26 = kpis(gc26_df)

    # ── Header ──
    st.markdown(f"""
    <div style='padding:10px 0 4px'>
      <span style='color:{JEEP_RED}; font-size:1.6em; font-weight:700'>
        Jeep Grand Cherokee · CY26 Price Positioning
      </span><br>
      <span style='color:#555; font-size:0.85em'>
        UAE Market · Competitive Bubble Chart &amp; Scenario Analysis
      </span>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI Cards ──
    def delta_html(new, old, fmt="{:.0f}"):
        if old == 0: return ""
        p = (new - old) / old * 100
        cls = "kpi-up" if p >= 0 else "kpi-down"
        arrow = "▲" if p >= 0 else "▼"
        sign = "+" if p >= 0 else ""
        return f"<span class='{cls}'>{arrow} {sign}{p:.0f}%</span> vs CY25"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class='kpi-card'>
          <div class='kpi-label'>Avg MSRP CY26</div>
          <div class='kpi-value' style='color:{JEEP_RED}'>AED {k26['avg_price']:,.0f}</div>
          <div class='kpi-delta'>{delta_html(k26['avg_price'], k25['avg_price'])}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class='kpi-card'>
          <div class='kpi-label'>Volume CY26</div>
          <div class='kpi-value' style='color:{JEEP_RED}'>{k26['total_vol']:,} u</div>
          <div class='kpi-delta'>{delta_html(k26['total_vol'], k25['total_vol'])}</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class='kpi-card'>
          <div class='kpi-label'>Avg Unit Margin CY26</div>
          <div class='kpi-value' style='color:{JEEP_RED}'>USD {k26['avg_margin']:,.0f}</div>
          <div class='kpi-delta'>{delta_html(k26['avg_margin'], k25['avg_margin'])}</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        mp26_M = k26["mass_profit"] / 1e6
        mp25_M = k25["mass_profit"] / 1e6
        st.markdown(f"""
        <div class='kpi-card kpi-hero'>
          <div class='kpi-label'>💰 Mass Profit CY26</div>
          <div class='kpi-value' style='color:{JEEP_RED}'>USD {mp26_M:.2f}M</div>
          <div class='kpi-delta'>{delta_html(mp26_M, mp25_M)}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='margin:20px 0'></div>", unsafe_allow_html=True)

    # ── Bubble Chart ──
    st.plotly_chart(bubble_chart(gc25_df, gc26_df, comp_df),
                    use_container_width=True, config={"displayModeBar": False})

    st.markdown("---")

    # ── KPI Bar Chart ──
    st.markdown(f"<span style='color:{TEXT_CLR}; font-size:1em; font-weight:600'>Mass Profit Scenario · CY25 vs CY26</span>",
                unsafe_allow_html=True)
    st.plotly_chart(kpi_bar_chart(k25, k26),
                    use_container_width=True, config={"displayModeBar": False})

    st.markdown("---")

    # ── Trim Detail Table ──
    st.markdown(f"<span style='color:{TEXT_CLR}; font-size:1em; font-weight:600'>Grand Cherokee · Trim Detail</span>",
                unsafe_allow_html=True)
    st.plotly_chart(trim_table(gc25_df, gc26_df, k25, k26),
                    use_container_width=True, config={"displayModeBar": False})


if __name__ == "__main__":
    main()
