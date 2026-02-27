"""
Jeep Grand Cherokee — CY26 Price Positioning Simulator
Per-trim price & volume controls · Streamlit Cloud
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
  .stApp { background-color: #0d0d0d; color: #e8e8e8; }
  [data-testid="stSidebar"] {
    background-color: #0f0f0f;
    border-right: 1px solid #1e1e1e;
  }
  [data-testid="stSidebar"] * { color: #e8e8e8 !important; }

  .trim-header {
    border-left: 3px solid #E31837;
    border-radius: 0 6px 6px 0;
    padding: 5px 10px;
    margin: 14px 0 4px 0;
    font-family: Arial;
    font-weight: 700;
    font-size: 0.88em;
    letter-spacing: 0.5px;
    background: #1a1a1a;
  }
  .ref-text {
    color: #555 !important;
    font-size: 0.70em !important;
    font-family: Arial !important;
    margin: 1px 0 1px 2px;
  }
  .kpi-card {
    background: #161616;
    border: 1px solid #2a2a2a;
    border-radius: 10px;
    padding: 14px 18px;
    text-align: center;
  }
  .kpi-label { color: #555; font-size: 0.68em; text-transform: uppercase;
                letter-spacing: 1.5px; margin-bottom: 4px; }
  .kpi-value { font-size: 1.5em; font-weight: 700; line-height: 1.1; }
  .kpi-delta { font-size: 0.78em; color: #555; margin-top: 3px; }
  .kpi-up    { color: #4ade80; }
  .kpi-down  { color: #f87171; }
  .kpi-hero  { border-color: #E3183755 !important; background: #1a0505 !important; }
  .section-title {
    color: #555; font-size: 0.72em; text-transform: uppercase;
    letter-spacing: 2px; margin: 16px 0 4px 0; font-family: Arial;
  }
  footer { display: none; }
  #MainMenu { display: none; }
</style>
""", unsafe_allow_html=True)

# ─── CONSTANTES ───────────────────────────────────────────────────────────────
AED_USD  = 3.6725
DARK_BG  = "#0d0d0d"
PANEL_BG = "#161616"
GRID_CLR = "#2a2a2a"
TEXT_CLR = "#e8e8e8"
JEEP_RED = "#E31837"
JEEP_GREY= "#8c8c8c"
GOLD     = "#F0B429"

BRAND_COLORS = {
    "LC Prado":   "#F0B429",
    "Highlander": "#60A5FA",
    "Everest":    "#34D399",
    "CX-90":      "#A78BFA",
    "Teramont":   "#FB923C",
    "Pathfinder": "#F472B6",
}

TRIM_COLORS = {
    "LAREDO":           "#60A5FA",
    "LIMITED PLUS":     "#34D399",
    "LIMITED PLUS 7S":  "#A78BFA",
    "OVERLAND":         "#FB923C",
    "SUMMIT":           "#F0B429",
}

# ─── DATOS BASE CY25 ──────────────────────────────────────────────────────────
GC25_TRIMS = [
    ("LAREDO",            189_999,   140,     3_000),
    ("LIMITED PLUS",      239_999,   490,     4_700),
    ("LIMITED PLUS 7S",   249_999,   210,     5_100),
    ("OVERLAND",          279_999,   350,     6_100),
    ("SUMMIT",            334_999,   210,     8_000),
]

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

# ─── HELPERS ──────────────────────────────────────────────────────────────────

@st.cache_data
def get_base_data():
    gc25 = pd.DataFrame(GC25_TRIMS, columns=["trim","price","volume","margin_usd"])
    comp = pd.DataFrame(COMPETITORS, columns=["brand","trim","price","volume"])
    return gc25, comp


def wavg(vals, weights):
    w = np.array(weights, dtype=float)
    if w.sum() == 0: return 0.0
    return float(np.dot(vals, w) / w.sum())


def agg_kpis(prices, volumes, margins):
    return {
        "avg_price":   wavg(prices, volumes),
        "total_vol":   sum(volumes),
        "avg_margin":  wavg(margins, volumes),
        "mass_profit": sum(v * m for v, m in zip(volumes, margins)),
    }


def margin_26(p26, p25, m25, passthrough):
    return m25 + (p26 - p25) / AED_USD * passthrough / 100


def delta_html(new, old):
    if old == 0: return ""
    p = (new - old) / old * 100
    cls   = "kpi-up" if p >= 0 else "kpi-down"
    arrow = "▲" if p >= 0 else "▼"
    sign  = "+" if p >= 0 else ""
    return f"<span class='{cls}'>{arrow} {sign}{p:.0f}%</span> vs CY25"


# ─── CHARTS ───────────────────────────────────────────────────────────────────

def bubble_chart(gc25, gc26_rows, comp):
    brand_x = {"Everest":1,"CX-90":2,"Highlander":3,"Teramont":4,
                "LC Prado":5,"Pathfinder":6}
    fig = go.Figure()

    # Competitors
    for brand, grp in comp.groupby("brand"):
        fig.add_trace(go.Scatter(
            x=[brand_x[brand]]*len(grp), y=grp["price"],
            mode="markers", name=brand,
            marker=dict(size=np.sqrt(grp["volume"])*1.8, color=BRAND_COLORS[brand],
                        opacity=0.72, sizemode="diameter",
                        line=dict(width=1, color="rgba(255,255,255,0.10)")),
            text=[f"<b>{brand}</b> · {r.trim}<br>AED {r.price:,.0f} · {r.volume:,} u"
                  for _, r in grp.iterrows()],
            hoverinfo="text", legendgroup=brand,
        ))

    # GC 2025 per trim
    for _, r in gc25.iterrows():
        fig.add_trace(go.Scatter(
            x=[7], y=[r.price], mode="markers",
            showlegend=False, legendgroup="GC25",
            marker=dict(size=max(np.sqrt(r.volume)*1.8, 8), color=JEEP_GREY,
                        opacity=0.80, sizemode="diameter",
                        line=dict(width=2, color="white")),
            text=[f"<b>GC 2025 · {r.trim}</b><br>"
                  f"AED {r.price:,.0f} · {r.volume} u<br>Margin USD {r.margin_usd:,}"],
            hoverinfo="text",
        ))

    # GC 2026 per trim
    for trim, p26, v26, m26 in gc26_rows:
        fig.add_trace(go.Scatter(
            x=[8], y=[p26], mode="markers",
            showlegend=False, legendgroup="GC26",
            marker=dict(size=max(np.sqrt(v26)*1.8, 8),
                        color=TRIM_COLORS.get(trim, JEEP_RED),
                        opacity=0.95, sizemode="diameter",
                        line=dict(width=2.5, color="white")),
            text=[f"<b>GC 2026 · {trim}</b><br>"
                  f"AED {p26:,.0f} · {v26} u<br>Margin USD {m26:,.0f}"],
            hoverinfo="text",
        ))

    # Legend anchors
    fig.add_trace(go.Scatter(x=[7], y=[None], mode="markers", name="GC 2025",
                             marker=dict(size=12, color=JEEP_GREY, line=dict(width=2,color="white")),
                             legendgroup="GC25", showlegend=True))
    fig.add_trace(go.Scatter(x=[8], y=[None], mode="markers", name="GC 2026",
                             marker=dict(size=12, color=JEEP_RED, line=dict(width=2,color="white")),
                             legendgroup="GC26", showlegend=True))

    # Average lines
    avg25 = wavg(gc25["price"].tolist(), gc25["volume"].tolist())
    avg26 = wavg([r[1] for r in gc26_rows], [r[2] for r in gc26_rows])
    fig.add_hline(y=avg25, line=dict(color=JEEP_GREY, dash="dot", width=1.2),
                  annotation=dict(text=f"CY25 avg  AED {avg25:,.0f}",
                                  font=dict(color=JEEP_GREY, size=10), bgcolor=DARK_BG, x=1))
    fig.add_hline(y=avg26, line=dict(color=JEEP_RED,  dash="dot", width=1.5),
                  annotation=dict(text=f"CY26 avg  AED {avg26:,.0f}",
                                  font=dict(color=JEEP_RED,  size=10), bgcolor=DARK_BG, x=0.85))

    xlabels = ["", "Everest","CX-90","Highlander","Teramont","LC Prado","Pathfinder","GC 2025","GC 2026"]
    fig.update_layout(
        title=dict(text="E-SUV MSRP per Grade · UAE Market · bubble size = volume",
                   font=dict(color=TEXT_CLR, size=15), x=0.5, xanchor="center"),
        plot_bgcolor=PANEL_BG, paper_bgcolor=DARK_BG, font=dict(color=TEXT_CLR, family="Arial"),
        xaxis=dict(ticktext=xlabels, tickvals=list(range(len(xlabels))),
                   range=[0.3, 8.7], showgrid=False, zeroline=False, tickfont=dict(size=12)),
        yaxis=dict(title="MSRP (AED)", tickformat="AED ,.0f",
                   gridcolor=GRID_CLR, zeroline=False, range=[120_000, 390_000]),
        legend=dict(bgcolor="rgba(22,22,22,0.9)", bordercolor=GRID_CLR, borderwidth=1,
                    orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
        height=530, margin=dict(l=70, r=30, t=60, b=100), hovermode="closest",
    )
    return fig


def trim_bar_chart(gc25, gc26_rows):
    trims   = [r[0] for r in gc26_rows]
    p25 = gc25["price"].tolist();   p26 = [r[1] for r in gc26_rows]
    v25 = gc25["volume"].tolist();  v26 = [r[2] for r in gc26_rows]
    m25 = gc25["margin_usd"].tolist()
    mp25 = [v*m/1000 for v,m in zip(v25,m25)]
    mp26 = [v*m[3]/1000 for v,m in zip(v26,gc26_rows)]

    fig = make_subplots(rows=1, cols=3,
                        subplot_titles=["MSRP (AED)","Volume (units)","Mass Profit (USD k)"],
                        horizontal_spacing=0.08)

    for col, (y25, y26, fmt) in enumerate([
        (p25, p26, "AED {:,.0f}"),
        (v25, v26, "{:,.0f} u"),
        (mp25, mp26, "USD {:.0f}k"),
    ], 1):
        fig.add_trace(go.Bar(name="CY25", x=trims, y=y25, marker_color=JEEP_GREY,
                             text=[fmt.format(v) for v in y25], textposition="outside",
                             textfont=dict(size=8, color=JEEP_GREY),
                             showlegend=(col==1), legendgroup="CY25", width=0.35,
                             ), row=1, col=col)
        fig.add_trace(go.Bar(name="CY26", x=trims, y=y26,
                             marker_color=[TRIM_COLORS.get(t, JEEP_RED) for t in trims],
                             text=[fmt.format(v) for v in y26], textposition="outside",
                             textfont=dict(size=8, color=TEXT_CLR),
                             showlegend=(col==1), legendgroup="CY26", width=0.35,
                             ), row=1, col=col)

    fig.update_layout(
        title=dict(text="Per-Trim · CY25 vs CY26",
                   font=dict(color=TEXT_CLR, size=14), x=0.5, xanchor="center"),
        plot_bgcolor=PANEL_BG, paper_bgcolor=DARK_BG, font=dict(color=TEXT_CLR, family="Arial"),
        barmode="group", bargroupgap=0.15,
        legend=dict(bgcolor="rgba(22,22,22,0.9)", bordercolor=GRID_CLR, borderwidth=1,
                    orientation="h", yanchor="bottom", y=-0.35, xanchor="center", x=0.5),
        height=380, margin=dict(l=50, r=30, t=60, b=110),
    )
    for a in ["xaxis","xaxis2","xaxis3"]:
        fig.update_layout(**{a: dict(showgrid=False, zeroline=False, tickfont=dict(size=8))})
    for a in ["yaxis","yaxis2","yaxis3"]:
        fig.update_layout(**{a: dict(gridcolor=GRID_CLR, zeroline=False)})
    return fig


def agg_bar_chart(k25, k26):
    fig = make_subplots(rows=1, cols=3,
                        subplot_titles=["Volume (units)","Avg Unit Margin (USD)","Mass Profit (USD M)"],
                        horizontal_spacing=0.12)
    datasets = [
        (k25["total_vol"],        k26["total_vol"],        "{:,.0f}",     1),
        (k25["avg_margin"],       k26["avg_margin"],       "USD {:,.0f}", 2),
        (k25["mass_profit"]/1e6,  k26["mass_profit"]/1e6,  "USD {:.2f}M", 3),
    ]
    for i, (v25, v26, fmt, col) in enumerate(datasets):
        p = (v26-v25)/v25*100 if v25 else 0
        arrow = "▲" if p >= 0 else "▼"
        clr   = "#4ade80" if p >= 0 else "#f87171"
        for name, val, color, show in [("CY25",v25,JEEP_GREY,i==0),("CY26",v26,JEEP_RED,i==0)]:
            fig.add_trace(go.Bar(name=name, x=[name], y=[val], marker_color=color,
                                 text=[fmt.format(val)], textposition="outside",
                                 textfont=dict(size=11, color=TEXT_CLR),
                                 showlegend=show, legendgroup=name, width=0.38,
                                 ), row=1, col=col)
        fig.add_annotation(
            xref=f"x{col if col>1 else ''}", yref=f"y{col if col>1 else ''}",
            x="CY26", y=max(v25,v26)*1.22,
            text=f"<b>{arrow} {abs(p):.0f}%</b>",
            showarrow=False, font=dict(size=14, color=clr),
        )
    fig.update_layout(
        plot_bgcolor=PANEL_BG, paper_bgcolor=DARK_BG, font=dict(color=TEXT_CLR, family="Arial"),
        barmode="group", bargroupgap=0.2,
        legend=dict(bgcolor="rgba(22,22,22,0.9)", bordercolor=GRID_CLR, borderwidth=1,
                    orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
        height=360, margin=dict(l=50, r=30, t=60, b=80),
    )
    for a in ["xaxis","xaxis2","xaxis3"]: fig.update_layout(**{a: dict(showgrid=False, zeroline=False)})
    for a in ["yaxis","yaxis2","yaxis3"]: fig.update_layout(**{a: dict(gridcolor=GRID_CLR, zeroline=False)})
    return fig


def detail_table(gc25, gc26_rows, k25, k26):
    trims  = [r[0] for r in gc26_rows] + ["⎯ TOTAL / AVG"]
    p25_l  = list(gc25["price"])        + [int(k25["avg_price"])]
    p26_l  = [r[1] for r in gc26_rows]  + [int(k26["avg_price"])]
    v25_l  = list(gc25["volume"])       + [int(k25["total_vol"])]
    v26_l  = [r[2] for r in gc26_rows]  + [int(k26["total_vol"])]
    m25_l  = list(gc25["margin_usd"])   + [int(k25["avg_margin"])]
    m26_l  = [int(r[3]) for r in gc26_rows] + [int(k26["avg_margin"])]
    mp25_l = [v*m for v,m in zip(v25_l[:-1], m25_l[:-1])] + [int(k25["mass_profit"])]
    mp26_l = [v*m for v,m in zip(v26_l[:-1], m26_l[:-1])] + [int(k26["mass_profit"])]

    tv25 = k25["total_vol"]; tv26 = k26["total_vol"]
    mix25 = [f"{v/tv25*100:.0f}%" if tv25>0 else "–" for v in v25_l[:-1]] + ["100%"]
    mix26 = [f"{v/tv26*100:.0f}%" if tv26>0 else "–" for v in v26_l[:-1]] + ["100%"]

    n = len(trims)
    row_bg = [["#1a1a1a" if i%2==0 else "#222222" for i in range(n)] for _ in range(11)]
    for col in row_bg: col[-1] = "#0d0d0d"

    fig = go.Figure(data=[go.Table(
        columnwidth=[120, 92, 92, 52, 68, 52, 68, 80, 80, 82, 82],
        header=dict(
            values=["<b>TRIM</b>",
                    "<b>MSRP 25</b>","<b>MSRP 26</b>",
                    "<b>Mix 25</b>","<b>Vol 25</b>","<b>Mix 26</b>","<b>Vol 26</b>",
                    "<b>Margin 25</b>","<b>Margin 26</b>",
                    "<b>MassProfit 25</b>","<b>MassProfit 26</b>"],
            fill_color="#111",
            font=dict(color=[TEXT_CLR, JEEP_GREY, JEEP_RED,
                              JEEP_GREY, JEEP_GREY, JEEP_RED, JEEP_RED,
                              JEEP_GREY, JEEP_RED, JEEP_GREY, JEEP_RED], size=10),
            align="center", height=30,
        ),
        cells=dict(
            values=[
                trims,
                [f"AED {v:,.0f}" for v in p25_l],
                [f"AED {v:,.0f}" for v in p26_l],
                mix25, [f"{v:,}" for v in v25_l],
                mix26, [f"{v:,}" for v in v26_l],
                [f"USD {v:,}" for v in m25_l],
                [f"USD {v:,}" for v in m26_l],
                [f"USD {v/1000:.1f}k" for v in mp25_l],
                [f"USD {v/1000:.1f}k" for v in mp26_l],
            ],
            fill_color=row_bg,
            font=dict(color=[TEXT_CLR, JEEP_GREY, JEEP_RED,
                              JEEP_GREY, JEEP_GREY, JEEP_RED, JEEP_RED,
                              JEEP_GREY, JEEP_RED, JEEP_GREY, JEEP_RED], size=10),
            align=["left"]+["center"]*10, height=27,
        ),
    )])
    fig.update_layout(
        paper_bgcolor=DARK_BG, font=dict(color=TEXT_CLR, family="Arial"),
        margin=dict(l=0, r=0, t=0, b=0), height=n*29+65,
    )
    return fig


# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    gc25_df, comp_df = get_base_data()
    k25 = agg_kpis(gc25_df["price"].tolist(),
                   gc25_df["volume"].tolist(),
                   gc25_df["margin_usd"].tolist())

    # ── SIDEBAR ───────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown(f"""
        <div style='text-align:center;padding:10px 0 14px'>
          <span style='font-size:1.8em'>🏔️</span><br>
          <span style='color:{JEEP_RED};font-size:1.0em;font-weight:700'>Grand Cherokee CY26</span><br>
          <span style='color:#444;font-size:0.75em'>Price Positioning Simulator</span>
        </div>""", unsafe_allow_html=True)

        # Passthrough global
        st.markdown("<div class='section-title'>⚙️ Price → Margin Passthrough</div>",
                    unsafe_allow_html=True)
        passthrough = st.slider("passthrough", 0, 100, 100, 5, format="%d%%",
                                label_visibility="collapsed",
                                help="% del Δprecio vs CY25 que va a margen unitario")
        st.markdown("---")
        st.markdown("<div class='section-title'>🎚️ Per-Trim · CY26 Controls</div>",
                    unsafe_allow_html=True)

        gc26_rows = []
        for _, row in gc25_df.iterrows():
            trim = row["trim"]
            p25  = int(row["price"])
            v25  = int(row["volume"])
            m25  = row["margin_usd"]
            clr  = TRIM_COLORS.get(trim, JEEP_RED)

            st.markdown(
                f"<div class='trim-header' style='border-color:{clr}'>"
                f"<span style='color:{clr}'>{trim}</span></div>",
                unsafe_allow_html=True)

            # Price slider
            st.markdown(
                f"<div class='ref-text'>MSRP &nbsp;·&nbsp; "
                f"<span style='color:{JEEP_GREY}'>CY25: AED {p25:,}</span></div>",
                unsafe_allow_html=True)
            p26 = st.slider(f"p_{trim}", 150_000, 400_000, p25, 1_000,
                            format="AED %d", label_visibility="collapsed")

            # Volume slider
            st.markdown(
                f"<div class='ref-text'>Volume &nbsp;·&nbsp; "
                f"<span style='color:{JEEP_GREY}'>CY25: {v25} u</span></div>",
                unsafe_allow_html=True)
            v26 = st.slider(f"v_{trim}", 0, 1_500, v25, 10,
                            format="%d u", label_visibility="collapsed")

            m26 = margin_26(p26, p25, m25, passthrough)
            gc26_rows.append((trim, p26, v26, m26))

    # ── CALCULAR KPIs CY26 ────────────────────────────────────────────────────
    k26 = agg_kpis(
        [r[1] for r in gc26_rows],
        [r[2] for r in gc26_rows],
        [r[3] for r in gc26_rows],
    )

    # ── HEADER ────────────────────────────────────────────────────────────────
    st.markdown(f"""
    <div style='padding:10px 0 4px'>
      <span style='color:{JEEP_RED};font-size:1.5em;font-weight:700'>
        Jeep Grand Cherokee · CY26 Price Positioning
      </span><br>
      <span style='color:#444;font-size:0.80em'>
        UAE Market · Adjust each trim independently in the sidebar
      </span>
    </div>""", unsafe_allow_html=True)

    # ── KPI CARDS ─────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    cards = [
        (c1, "Avg MSRP CY26",        k26["avg_price"],        k25["avg_price"],
         f"AED {k26['avg_price']:,.0f}",        f"AED {k25['avg_price']:,.0f}",        ""),
        (c2, "Volume CY26",           k26["total_vol"],         k25["total_vol"],
         f"{k26['total_vol']:,} u",              f"{k25['total_vol']:,} u",              ""),
        (c3, "Avg Unit Margin CY26",  k26["avg_margin"],        k25["avg_margin"],
         f"USD {k26['avg_margin']:,.0f}",        f"USD {k25['avg_margin']:,.0f}",        ""),
        (c4, "💰 Mass Profit CY26",   k26["mass_profit"]/1e6,  k25["mass_profit"]/1e6,
         f"USD {k26['mass_profit']/1e6:.2f}M",  f"USD {k25['mass_profit']/1e6:.2f}M",  "kpi-hero"),
    ]
    for col, label, v26, v25, fmt26, fmt25, extra in cards:
        col.markdown(
            f"<div class='kpi-card {extra}'>"
            f"<div class='kpi-label'>{label}</div>"
            f"<div class='kpi-value' style='color:{JEEP_RED}'>{fmt26}</div>"
            f"<div class='kpi-delta'>{delta_html(v26, v25)}</div>"
            f"<div class='kpi-delta'>CY25: {fmt25}</div>"
            f"</div>", unsafe_allow_html=True)

    st.markdown("<div style='margin:16px 0'></div>", unsafe_allow_html=True)

    # ── BUBBLE CHART ──────────────────────────────────────────────────────────
    st.plotly_chart(bubble_chart(gc25_df, gc26_rows, comp_df),
                    use_container_width=True, config={"displayModeBar": False})

    st.markdown("---")

    # ── PER-TRIM BARS + AGGREGATE BARS ────────────────────────────────────────
    left, right = st.columns([6, 4])
    with left:
        st.markdown("<div class='section-title'>Per-Trim Comparison</div>", unsafe_allow_html=True)
        st.plotly_chart(trim_bar_chart(gc25_df, gc26_rows),
                        use_container_width=True, config={"displayModeBar": False})
    with right:
        st.markdown("<div class='section-title'>Aggregate · CY25 vs CY26</div>", unsafe_allow_html=True)
        st.plotly_chart(agg_bar_chart(k25, k26),
                        use_container_width=True, config={"displayModeBar": False})

    st.markdown("---")

    # ── DETAIL TABLE ──────────────────────────────────────────────────────────
    st.markdown("<div class='section-title'>Grand Cherokee · Full Trim Detail</div>",
                unsafe_allow_html=True)
    st.plotly_chart(detail_table(gc25_df, gc26_rows, k25, k26),
                    use_container_width=True, config={"displayModeBar": False})


if __name__ == "__main__":
    main()
