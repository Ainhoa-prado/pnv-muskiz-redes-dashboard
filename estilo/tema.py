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
    .cab {{ position:relative; overflow:hidden; border-radius:18px; padding:26px 32px 24px; margin:0 0 20px; color:#fff;
        background: radial-gradient(circle at 1px 1px, rgba(255,255,255,.06) 1px, transparent 1.5px) 0 0/18px 18px,
                    linear-gradient(120deg, #0F1A30 0%, #1B2A4A 58%, #2A436E 100%);
        box-shadow: inset 0 1px 0 rgba(255,255,255,.08), 0 18px 36px -18px rgba(15,26,48,.45); }}
    .cab::after {{ content:""; position:absolute; left:32px; bottom:0; width:64px; height:3px; background:{AMBAR}; border-radius:3px 3px 0 0; }}
    .cab .kick {{ font-size:.75rem; letter-spacing:.14em; text-transform:uppercase; color:#E2B25C; font-weight:600; }}
    .cab .tit {{ font-size:2.05rem; font-weight:600; letter-spacing:-0.02em; line-height:1.15; margin-top:6px; }}
    .cab .sub {{ color:#B9C5D8; font-size:.95rem; margin-top:6px; }}
    .cab .leyenda {{ position:absolute; right:30px; top:26px; font-size:.82rem; color:#D5DDEA; display:flex; gap:16px; }}
    .cab .leyenda i {{ display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:6px; }}
    h3 {{ display:flex; align-items:center; gap:14px; font-size:.8rem !important; text-transform:uppercase; letter-spacing:.13em; color:#5B677A !important; font-weight:600 !important; }}
    h3::after {{ content:""; flex:1; height:1px; background: linear-gradient(90deg, rgba(27,42,74,.16), rgba(27,42,74,0)); }}
    [class*="st-key-card_ig_"], [class*="st-key-card_fb_"] {{ border-color: rgba(255,255,255,.08) !important; color:#fff; }}
    [class*="st-key-card_ig_"] {{ background: radial-gradient(420px 220px at 100% 0%, rgba(120,214,164,.22), transparent 60%), linear-gradient(145deg, #0E2F27 0%, #15513F 100%) !important; }}
    [class*="st-key-card_fb_"] {{ background: radial-gradient(420px 220px at 100% 0%, rgba(140,185,240,.26), transparent 60%), linear-gradient(145deg, #12264A 0%, #1F4A82 100%) !important; }}
    [class*="st-key-card_ig_"] *:not([style*="color"]), [class*="st-key-card_fb_"] *:not([style*="color"]) {{ color:#fff !important; }}
    [class*="st-key-card_ig_"] .rango, [class*="st-key-card_fb_"] .rango {{ color:#C3CFE0 !important; }}
    [class*="st-key-card_ig_"] [data-testid="stMetricLabel"] *, [class*="st-key-card_fb_"] [data-testid="stMetricLabel"] * {{ color:#CFE0F2 !important; font-size:.8rem; letter-spacing:.06em; text-transform:uppercase; }}
    [class*="st-key-card_ig_"] [data-testid="stMetricDelta"], [class*="st-key-card_fb_"] [data-testid="stMetricDelta"] {{ background: rgba(255,255,255,.12) !important; }}
    [class*="st-key-card_ig_"] [data-testid="stMetricDelta"] svg, [class*="st-key-card_fb_"] [data-testid="stMetricDelta"] svg {{ fill:#fff !important; }}
    [class*="st-key-card_ig_"] [data-testid="stMetricValue"], [class*="st-key-card_fb_"] [data-testid="stMetricValue"] {{ font-size:2.6rem; }}
    .nota {{ background: linear-gradient(90deg, rgba(226,166,58,.10), rgba(226,166,58,.02) 60%); border:0; border-left:3px solid #D9A23C;
        padding:10px 14px; font-size:0.95rem; border-radius:4px 10px 10px 4px; color:{NAVY}; }}
    .titular {{ font-size:1.3rem; line-height:1.45; color:{NAVY}; margin:0.3rem 0 1.4rem; max-width:64ch; font-weight:500; letter-spacing:-0.01em; }}
    .titular b {{ font-weight:600; }}
    .titular b.ig {{ color:{IG}; }} .titular b.fb {{ color:{FB}; }}
    .aviso {{ background: linear-gradient(90deg, rgba(226,166,58,.10), rgba(255,255,255,.9) 55%); border:1px solid rgba(27,42,74,.07);
        border-left:3px solid #D9A23C; border-radius:4px 12px 12px 4px; padding:11px 16px; margin-bottom:8px; color:{NAVY}; font-size:0.95rem;
        box-shadow: 0 1px 1px rgba(27,42,74,.03), 0 8px 18px -10px rgba(27,42,74,.06); }}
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
    .tile-h {{ background:{NAVY}; color:#fff; font-size:.8rem; font-weight:600; letter-spacing:.06em; text-transform:uppercase; padding:11px 16px; }}
    .tile-h.ig {{ border-bottom:3px solid {IG}; }} .tile-h.fb {{ border-bottom:3px solid {FB}; }}
    .tile-b {{ display:flex; align-items:center; justify-content:space-between; padding:16px; gap:10px; }}
    .tile-n {{ font-size:2.1rem; font-weight:600; color:{NAVY}; line-height:1.1; font-variant-numeric: tabular-nums; }}
    .tile-d {{ font-size:.85rem; margin-top:6px; color:{GREY}; }}
    .ico {{ width:48px; height:48px; border-radius:50%; display:flex; align-items:center; justify-content:center; flex:none; }}
    .ico svg {{ width:24px; height:24px; stroke:#fff; fill:none; stroke-width:2; stroke-linecap:round; stroke-linejoin:round; }}
    .tarjeta-nav {{ font-weight:600; color:{NAVY}; font-size:1.05rem; margin-bottom:2px; }}
    .tarjeta-nav small {{ display:block; font-weight:400; color:{GREY}; font-size:.88rem; margin-top:2px; min-height:2.7em; }}
    </style>"""


def aplicar():
    """Inyecta el CSS una vez, al principio de la app."""
    st.markdown(css(), unsafe_allow_html=True)
