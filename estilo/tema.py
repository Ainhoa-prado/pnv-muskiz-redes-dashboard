"""Tema visual: paleta, superficies, tipografía y CSS encapsulado.

El CSS usa solo selectores de Streamlit estables (data-testid) y clases propias
(.titular, .nota, .aviso, .tile, .banner...). Para cambiar la identidad basta
con tocar las constantes de este fichero.
"""
import streamlit as st

# Paleta: verde = Instagram, azul = Facebook, ámbar = acento y avisos.
IG, FB = "#2E8B5E", "#4F86C6"
IG_L, FB_L = "#A9D6BF", "#B9D0EA"
IG_CLARO, FB_CLARO = IG_L, FB_L
AMBAR = "#E2A63A"
UP, DOWN, NAVY, GREY = "#6BA43A", "#D9534F", "#1B2A4A", "#6E7A8C"
MESES_L = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov"]


def css():
    return f"""<style>
    [data-testid="stApp"] {{ background:
        radial-gradient(1000px 520px at 6% -8%, rgba(46,139,94,.075), transparent 62%),
        radial-gradient(900px 480px at 100% -4%, rgba(79,134,198,.09), transparent 60%),
        radial-gradient(700px 400px at 50% 110%, rgba(226,166,58,.06), transparent 60%),
        linear-gradient(180deg, #F5F7FA 0%, #ECF0F5 100%); background-attachment: fixed; }}
    [data-testid="stHeader"] {{ background: rgba(245,247,250,.72); backdrop-filter: none; border-bottom: 1px solid rgba(27,42,74,.06); }}
    .block-container {{ max-width: 1480px; padding-top: 3.6rem; }}
    h1, h2, h3 {{ color: {NAVY}; letter-spacing: -0.015em; font-weight: 600; line-height: 1.2; }}
    h1 {{ font-size: 2.1rem; letter-spacing: -0.02em; margin-bottom: .15rem; }}
    h2, h3 {{ font-size: 1.2rem; margin-top: 1.4rem; }}
    [data-testid="stCaptionContainer"] {{ color: #6B778A; font-size: .875rem; line-height: 1.5; }}
    [data-testid="stMetricValue"], [data-testid="stDataFrame"], .tile-n {{ font-variant-numeric: tabular-nums; font-feature-settings: "tnum"; }}
    [data-testid="stMetricValue"] {{ font-weight: 500; letter-spacing: -0.02em; }}
    [data-testid="stMetricLabel"] {{ color: #5B677A; font-weight: 500; }}
    [data-testid="stHeaderActionElements"] {{ display: none; }}
    [class*="st-key-card_"], [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] > [data-testid="stMetric"]):not([class*="st-key-card_"] *) {{ background: linear-gradient(180deg, #FFFFFF 0%, #FBFCFD 100%);
        border: 1px solid rgba(27,42,74,.075); border-radius: 16px;
        box-shadow: inset 0 1px 0 rgba(255,255,255,.95), 0 1px 1px rgba(27,42,74,.035),
                    0 4px 12px -2px rgba(27,42,74,.045), 0 20px 36px -16px rgba(27,42,74,.07); }}
        background: radial-gradient(circle at 1px 1px, rgba(255,255,255,.06) 1px, transparent 1.5px) 0 0/18px 18px,
                    linear-gradient(120deg, #0F1A30 0%, #1B2A4A 58%, #2A436E 100%);
        box-shadow: inset 0 1px 0 rgba(255,255,255,.08), 0 18px 36px -18px rgba(15,26,48,.45); }}
    h3 {{ font-size: 1.25rem !important; font-weight: 600; color: {NAVY}; letter-spacing: -0.015em; margin-top: 1.6rem; }}
    .pag-tit {{ font-size: 2rem; font-weight: 600; color: {NAVY}; letter-spacing: -0.02em; line-height: 1.15; margin: 6px 0 4px; }}
    .pag-sub {{ color: #5B677A; font-size: 1rem; margin-bottom: 14px; }}
    /* Tarjetas de una misma fila con la misma altura */
    [data-testid="stHorizontalBlock"] {{ align-items: stretch; }}
    [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {{ height: 100%; }}
    [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:has(> [class*="st-key-card_"]) {{ flex: 1 1 auto; }}
    [data-testid="stLayoutWrapper"] > [class*="st-key-card_"] {{ height: 100%; }}
    [class*="st-key-card_ig_"], [class*="st-key-card_fb_"] {{ position: relative; }}
    [class*="st-key-card_ig_"] {{ border-top: 3px solid {IG} !important; }}
    [class*="st-key-card_fb_"] {{ border-top: 3px solid {FB} !important; }}
    [class*="st-key-card_ig_"]::after, [class*="st-key-card_fb_"]::after {{ content: ""; position: absolute; top: 16px; right: 16px; width: 36px; height: 36px; border-radius: 10px; background-repeat: no-repeat; background-position: center; background-size: 20px; }}
    [class*="st-key-card_ig_"]::after {{ background-color: #E6F3EC; background-image: url("data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%2024%2024%27%20fill%3D%27none%27%20stroke%3D%27%232E8B5E%27%20stroke-width%3D%272%27%20stroke-linecap%3D%27round%27%20stroke-linejoin%3D%27round%27%3E%3Crect%20x%3D%273%27%20y%3D%273%27%20width%3D%2718%27%20height%3D%2718%27%20rx%3D%275%27/%3E%3Ccircle%20cx%3D%2712%27%20cy%3D%2712%27%20r%3D%274%27/%3E%3Ccircle%20cx%3D%2717.5%27%20cy%3D%276.5%27%20r%3D%27.6%27/%3E%3C/svg%3E"); }}
    [class*="st-key-card_fb_"]::after {{ background-color: #E8F0FA; background-image: url("data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20viewBox%3D%270%200%2024%2024%27%20fill%3D%27none%27%20stroke%3D%27%234F86C6%27%20stroke-width%3D%272%27%20stroke-linecap%3D%27round%27%20stroke-linejoin%3D%27round%27%3E%3Cpath%20d%3D%27M17%2021v-2a4%204%200%200%200-4-4H5a4%204%200%200%200-4%204v2%27/%3E%3Ccircle%20cx%3D%279%27%20cy%3D%277%27%20r%3D%274%27/%3E%3Cpath%20d%3D%27M23%2021v-2a4%204%200%200%200-3-3.87M16%203.13a4%204%200%200%201%200%207.75%27/%3E%3C/svg%3E"); }}
    [class*="st-key-card_narr_"] {{ border-left: 4px solid {NAVY} !important; }}
    [data-testid="stMetricLabel"] p {{ font-size: .8rem; text-transform: uppercase; letter-spacing: .06em; font-weight: 600; color: #5B677A; }}
    [data-testid="stMetricValue"] {{ font-weight: 600 !important; }}
    .stTabs [data-baseweb="tab-list"] {{ gap: 8px; border-bottom: 1px solid rgba(27,42,74,.1); padding-bottom: 10px; }}
    .stTabs [data-baseweb="tab"] {{ border: 1px solid rgba(27,42,74,.14); border-radius: 999px; padding: 6px 16px; background: #fff; height: auto; }}
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{ background: {NAVY}; border-color: {NAVY}; }}
    .stTabs [data-baseweb="tab"][aria-selected="true"] p {{ color: #fff; }}
    [role="tablist"] {{ gap: 8px; border: 0 !important; }}
    [data-testid="stTab"]::after {{ display: none; }}
    [data-testid="stTab"] {{ border: 1px solid rgba(27,42,74,.14) !important; border-radius: 999px !important; padding: 6px 16px !important; background: #fff !important; }}
    [data-testid="stTab"][aria-selected="true"] {{ background: {NAVY} !important; border-color: {NAVY} !important; }}
    [data-testid="stTab"][aria-selected="true"] p {{ color: #fff !important; }}
    .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}
    .pill {{ display:inline-block; border-radius:999px; padding:2px 10px; font-size:.8rem; font-weight:600; font-variant-numeric: tabular-nums; }}
    .pill.up {{ background:#E7F5EC; color:#15803D; }} .pill.down {{ background:#FDECEC; color:#B91C1C; }} .pill.neu {{ background:#EEF1F5; color:#475569; }}
    .nota {{ background:#FFFBEB; border:1px solid rgba(245,158,11,.28); border-left:4px solid #D97706; border-radius:12px;
        padding:12px 16px; font-size:.95rem; color:#451A03; margin:10px 0; }}
    .titular {{ font-size:1.3rem; line-height:1.45; color:{NAVY}; margin:0.3rem 0 1.4rem; max-width:64ch; font-weight:500; letter-spacing:-0.01em; }}
    .titular b {{ font-weight:600; }}
    .titular b.ig {{ color:{IG}; }} .titular b.fb {{ color:{FB}; }}
    .aviso {{ background:#FFFBEB; border:1px solid rgba(245,158,11,.28); border-left:4px solid #D97706; border-radius:12px;
        padding:12px 16px; margin-bottom:8px; color:#451A03; font-size:.95rem; }}
    .rango {{ font-size:0.78rem; color:{GREY}; margin:-6px 0 14px; }}
    .banner {{ position:relative; overflow:hidden; border-radius:18px; padding:34px 38px; margin-bottom:22px; color:#fff;
        background: radial-gradient(circle at 1px 1px, rgba(255,255,255,.07) 1px, transparent 1.5px) 0 0/18px 18px,
                    linear-gradient(135deg, #121D36 0%, #1B2A4A 55%, #27406B 100%);
        box-shadow: 0 14px 32px rgba(27,42,74,.22); }}
    .banner::before {{ content:""; position:absolute; right:-70px; top:-90px; width:320px; height:320px; border-radius:50%;
        background: rgba(226,166,58,.12); }}
    .banner::after {{ content:""; position:absolute; right:150px; bottom:-130px; width:260px; height:260px; border-radius:50%;
        background: rgba(255,255,255,.06); }}
    .banner .fila {{ position:relative; z-index:1; display:flex; align-items:center; gap:22px; }}
    .logo {{ width:64px; height:64px; border-radius:50%; background:#E2A63A; color:{NAVY}; display:flex; align-items:center;
        justify-content:center; font-weight:600; font-size:1.15rem; letter-spacing:.02em; box-shadow:0 0 0 6px rgba(226,166,58,.25); }}
    .banner h1 {{ color:#fff; font-weight:600; font-size:2.15rem; margin:0; line-height:1.1; padding:0; }}
    .banner .sub {{ color:#C9D3E3; font-size:1rem; margin-top:6px; }}
    .banner .fecha {{ margin-left:auto; text-align:right; }}
    .chip {{ display:inline-block; border:1px solid rgba(255,255,255,.35); border-radius:999px; padding:5px 14px; font-size:.85rem; color:#fff; }}
    .chip.ambar {{ background:#E2A63A; border-color:#E2A63A; color:{NAVY}; font-weight:600; }}
    @media (max-width: 640px) {{ .banner {{ padding:24px 20px; }} .banner .fila {{ flex-wrap:wrap; gap:14px; }}
        .banner .fecha {{ margin-left:0; text-align:left; }} .banner h1 {{ font-size:1.6rem; }} }}
    .logo {{ flex:none; }}
    .tile {{ background: linear-gradient(180deg,#fff,#FBFCFD); border-radius:16px; overflow:hidden; border:1px solid rgba(27,42,74,.075);
        box-shadow: inset 0 1px 0 rgba(255,255,255,.95), 0 1px 1px rgba(27,42,74,.035), 0 4px 12px -2px rgba(27,42,74,.045), 0 20px 36px -16px rgba(27,42,74,.07); height:100%; }}
    .tile-h {{ color:#5B677A; font-size:.78rem; font-weight:600; letter-spacing:.06em; text-transform:uppercase; padding:16px 16px 0; }}
    .tile.ig {{ border-top:3px solid {IG}; }} .tile.fb {{ border-top:3px solid {FB}; }}
    .tile-b {{ display:flex; align-items:center; justify-content:space-between; padding:6px 16px 16px; gap:10px; }}
    .tile-n {{ font-size:2.1rem; font-weight:600; color:{NAVY}; line-height:1.1; font-variant-numeric: tabular-nums; }}
    .tile-d {{ font-size:.85rem; margin-top:6px; color:{GREY}; }}
    .ico {{ width:42px; height:42px; border-radius:50%; display:flex; align-items:center; justify-content:center; flex:none; }}
    .ico svg {{ width:21px; height:21px; stroke:currentColor; fill:none; stroke-width:2; stroke-linecap:round; stroke-linejoin:round; }}
    .tarjeta-nav {{ font-weight:600; color:{NAVY}; font-size:1.05rem; margin-bottom:2px; }}
    .tarjeta-nav small {{ display:block; font-weight:400; color:{GREY}; font-size:.88rem; margin-top:2px; min-height:2.7em; }}
    </style>"""


def aplicar():
    """Inyecta el CSS una vez, al principio de la app."""
    st.markdown(css(), unsafe_allow_html=True)
