"""Dashboard de redes sociales · EAJ-PNV Muskiz (Instagram y Facebook).

Lee los CSV de la carpeta data/. Cada mes basta con sustituir los ficheros
por los nuevos (mismas columnas) y volver a desplegar o recargar la página.
Ninguna métrica sale de fuera de esos ficheros.
"""
from pathlib import Path

import re
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent / "fuente_unica" / "csv"   # fuente única (informe previo + exportaciones de Meta)
IG, FB = "#2E8B5E", "#4F86C6"
IG_L, FB_L = "#A9D6BF", "#B9D0EA"
UP, DOWN, NAVY, GREY = "#6BA43A", "#D9534F", "#1B2A4A", "#6E7A8C"
MESES_L = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov"]

st.set_page_config(page_title="Redes PNV Muskiz", layout="wide")
st.markdown(
    f"""<style>
    [data-testid="stApp"] {{ background:
        radial-gradient(1000px 520px at 6% -8%, rgba(46,139,94,.075), transparent 62%),
        radial-gradient(900px 480px at 100% -4%, rgba(79,134,198,.09), transparent 60%),
        radial-gradient(700px 400px at 50% 110%, rgba(226,166,58,.06), transparent 60%),
        linear-gradient(180deg, #F5F7FA 0%, #ECF0F5 100%); background-attachment: fixed; }}
    [data-testid="stHeader"] {{ background: rgba(245,247,250,.72); backdrop-filter: none; border-bottom: 1px solid rgba(27,42,74,.06); }}
    .block-container {{ max-width: 1480px; padding-top: 4rem; }}
    h1, h2, h3 {{ color: {NAVY}; letter-spacing: -0.015em; font-weight: 600; line-height: 1.2; }}
    h1 {{ font-size: 2.1rem; letter-spacing: -0.02em; margin-bottom: .15rem; }}
    h2, h3 {{ font-size: 1.2rem; margin-top: 1.4rem; }}
    [data-testid="stCaptionContainer"] {{ color: #6B778A; font-size: .875rem; line-height: 1.5; }}
    [data-testid="stMetricValue"], [data-testid="stDataFrame"], .tile-n {{ font-variant-numeric: tabular-nums; font-feature-settings: "tnum"; }}
    [data-testid="stMetricValue"] {{ font-weight: 500; letter-spacing: -0.02em; }}
    [data-testid="stMetricLabel"] {{ color: #5B677A; font-weight: 500; }}
    [data-testid="stHeaderActionElements"] {{ display: none; }}
    [data-testid="stVerticalBlockBorderWrapper"] {{ background: linear-gradient(180deg, #FFFFFF 0%, #FBFCFD 100%);
        border: 1px solid rgba(27,42,74,.075); border-radius: 16px;
        box-shadow: inset 0 1px 0 rgba(255,255,255,.95), 0 1px 1px rgba(27,42,74,.035),
                    0 4px 12px -2px rgba(27,42,74,.045), 0 20px 36px -16px rgba(27,42,74,.07); }}
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlockBorderWrapper"] {{ box-shadow: none; background: transparent; border-radius: 12px; }}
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
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def cargar():
    d = {f.stem: pd.read_csv(f, dtype={"id_publicacion": str}) for f in DATA.glob("*.csv")}
    d["seguidores_ig"] = d.pop("seguidores_ig_puntos")
    d["seguidores_fb"] = d.pop("seguidores_fb_mensual")
    d["diario"]["fecha"] = pd.to_datetime(d["diario"]["fecha"])
    # Contenido: Instagram sale de la exportación de Meta (ID real); Facebook, del informe previo.
    i = d["contenido_ig"].copy()
    i = i[i["copia_de_publicacion_compartida"] != "sí"]   # ya cuentan dentro de la fila compartida de Facebook
    suma = ["me_gusta", "comentarios", "compartidos", "guardados", "respuestas"]
    ig = pd.DataFrame({
        "id": i["id_publicacion"], "fecha": i["fecha_meta"], "mes": i["mes"],
        "lugar": i["formato"].map(lambda f: "Historia" if f == "Historia" else "Muro"),
        "formato": i["formato"], "red_medida": "IG", "cruzada": "no",
        "autoria": i["cuenta"].map(lambda c: "Propia" if c == "eajpnvmuskiz" else "Colaboración"),
        "cuenta": i["cuenta"],
        "titulo": i["titulo"].fillna("").replace("", "Esta publicación no tiene texto"),
        "visualizaciones": i["visualizaciones"], "alcance": i["alcance"], "espectadores": float("nan"),
        "interacciones": i[suma].fillna(0).sum(axis=1), "compartidos": i["compartidos"],
        "seguidores": i["seguidores_ganados"],
    })
    c = pd.concat([ig, d["contenido_fb"].drop(columns=["origen"], errors="ignore")], ignore_index=True)
    c["fecha"] = pd.to_datetime(c["fecha"])
    for col in ("visualizaciones", "espectadores", "interacciones"):
        c[col] = pd.to_numeric(c[col], errors="coerce")
    d["contenido"] = c
    d["cruzadas"]["fecha"] = pd.to_datetime(d["cruzadas"]["fecha"])
    return d


D = cargar()
mens, dia, cont, cruz = D["mensual"], D["diario"], D["contenido"], D["cruzadas"]
muro = cont[cont["lugar"] == "Muro"]
pubs = muro.groupby("mes").size().reindex(sorted(mens["mes"].unique()), fill_value=0)
ultimo = sorted(mens["mes"].unique())[-1]
anterior = sorted(mens["mes"].unique())[-2]


def serie(red, col):
    s = mens[mens["red"] == red].set_index("mes")[col]
    return s.sort_index()


def nombre_mes(m):
    return MESES[int(m[-2:]) - 1].capitalize()


def tarjeta(titulo, s, color):
    """Valor del último mes, variación frente al anterior y al mes típico (mediana)."""
    v, prev, tip = s.iloc[-1], s.iloc[-2], s.median()
    c1, c2 = st.columns(2)
    st.metric(titulo, f"{v:,.0f}".replace(",", "."), None)
    def fmt(a, b, pct=True):
        if b == 0:
            return "—"
        d = a - b
        if d == 0:
            return "igual"
        txt = f"{d / b * 100:+.0f} %" if pct else f"{d:+.0f}"
        return ("▲ " if d > 0 else "▼ ") + txt
    col = lambda t: f"<span style='color:{UP if t.startswith('▲') else DOWN if t.startswith('▼') else GREY}'>{t}</span>"
    st.markdown(
        f"<small>vs {nombre_mes(anterior)}: {col(fmt(v, prev))}<br>"
        f"vs mes típico: {col(fmt(v, tip))}</small>",
        unsafe_allow_html=True,
    )


def layout(fig, titulo, alto=380):
    fig.update_layout(
        title=dict(text=titulo, x=0, font=dict(size=16, color=NAVY)),
        height=alto, margin=dict(l=10, r=10, t=60, b=10),
        plot_bgcolor="white", legend=dict(orientation="h", y=1.1, x=1, xanchor="right"),
        font=dict(color=GREY),
    )
    fig.update_yaxes(gridcolor="#E9ECF0")
    return fig


def leerlo(txt):
    st.markdown(f"<div class='nota'><b>Cómo leerlo:</b> {txt}</div>", unsafe_allow_html=True)


def fmt_n(x):
    return f"{x:,.0f}".replace(",", ".")


def grafico_kpi(s, color, mes):
    """Serie mensual en el color de la red, banda del rango habitual (percentiles 25-75), mes típico y mes elegido."""
    q1, q3, med = s.quantile(0.25), s.quantile(0.75), s.median()
    xs = [nombre_mes(m) for m in s.index]
    fig = go.Figure()
    fig.add_hrect(y0=q1, y1=q3, fillcolor="rgba(27,42,74,.045)", line_width=0, layer="below")
    fig.add_hline(y=med, line=dict(color="rgba(27,42,74,.28)", width=1, dash="dot"), layer="below")
    rgb = ",".join(str(int(color[i:i + 2], 16)) for i in (1, 3, 5))
    fig.add_scatter(x=xs, y=s.values, mode="lines", line=dict(color=color, width=3),
                    fill="tozeroy", fillgradient=dict(type="vertical", colorscale=[[0, f"rgba({rgb},0)"], [1, f"rgba({rgb},0.20)"]]),
                    hovertemplate="%{x}: %{y:,.0f}<extra></extra>", showlegend=False)
    fig.add_scatter(x=[nombre_mes(mes)], y=[s[mes]], mode="markers",
                    marker=dict(color=f"rgba({rgb},0.18)", size=24), hoverinfo="skip", showlegend=False)
    fig.add_scatter(x=[nombre_mes(mes)], y=[s[mes]], mode="markers",
                    marker=dict(color=color, size=11, line=dict(color="white", width=2.5)), hoverinfo="skip", showlegend=False)
    fig.update_xaxes(showgrid=False, tickfont=dict(size=10, color=GREY), fixedrange=True)
    fig.update_yaxes(visible=False, range=[-float(s.max()) * 0.06, float(s.max()) * 1.15], fixedrange=True)
    fig.update_layout(height=150, margin=dict(l=0, r=0, t=6, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


def frase_posicion(s, mes):
    """Texto de contexto con reglas simples sobre los meses disponibles."""
    v, med = s[mes], s.median()
    if len(s) > 2 and v == s.min():
        return "el valor más bajo en lo que va de año"
    if len(s) > 2 and v == s.max():
        return "el valor más alto en lo que va de año"
    if med == 0:
        return "sin referencia"
    d = (v - med) / med
    if abs(d) < 0.05:
        return "en línea con el mes típico"
    return f"un {abs(d):.0%} {'por debajo' if d < 0 else 'por encima'} del mes típico"


def kpi(titulo, s, color, mes, ayuda):
    """Tarjeta principal: valor, comparación con el mes anterior, serie del año con su banda habitual y contexto."""
    ss = s.loc[:mes]
    v = ss[mes]
    idx = list(ss.index).index(mes)
    if idx > 0:
        prev, pm = ss.iloc[idx - 1], nombre_mes(ss.index[idx - 1]).lower()
        if prev >= 20:
            d = (v - prev) / prev
            col = UP if d > 0 else DOWN if d < 0 else GREY
            flecha = "▲" if d > 0 else "▼" if d < 0 else "•"
            comp = f"vs {pm}: {fmt_n(prev)} · <span style='color:{col}'>{flecha} {d:+.0%}</span>"
        else:
            comp = f"vs {pm}: {fmt_n(prev)} · base pequeña, sin porcentaje"
    else:
        comp = "primer mes con datos"
    with st.container(border=True):
        st.metric(titulo, fmt_n(v), help=ayuda)
        st.markdown(f"<div class='rango' style='margin:-10px 0 4px'>{comp}</div>", unsafe_allow_html=True)
        st.plotly_chart(grafico_kpi(ss, color, mes), width="stretch", config={"displayModeBar": False})
        st.markdown(
            f"<div class='rango'>{frase_posicion(ss, mes)}<br>rango del año {fmt_n(ss.min())}–{fmt_n(ss.max())} · "
            f"mes típico {fmt_n(ss.median())} · banda gris: rango habitual</div>", unsafe_allow_html=True)


def avisos(items, mes):
    """Hasta 3 avisos cuando un indicador sale de su rango habitual (percentiles 25–75) o marca un extremo."""
    out = []
    for nombre, s in items:
        ss = s.loc[:mes]
        if len(ss) < 6:
            continue
        v, q1, q3 = ss[mes], ss.quantile(0.25), ss.quantile(0.75)
        if v == ss.min():
            out.append((abs(v - ss.median()) / max(ss.median(), 1), f"<b>{nombre}</b>: {fmt_n(v)}, el valor más bajo en lo que va de año."))
        elif v == ss.max():
            out.append((abs(v - ss.median()) / max(ss.median(), 1), f"<b>{nombre}</b>: {fmt_n(v)}, el valor más alto en lo que va de año."))
        elif v < q1 or v > q3:
            lado = "por debajo" if v < q1 else "por encima"
            out.append((abs(v - ss.median()) / max(ss.median(), 1), f"<b>{nombre}</b>: {fmt_n(v)}, {lado} del rango habitual ({fmt_n(q1)}–{fmt_n(q3)})."))
    return [t for _, t in sorted(out, reverse=True)[:3]]


ICONOS = {
    "ojo": '<svg viewBox="0 0 24 24"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg>',
    "usuarios": '<svg viewBox="0 0 24 24"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "corazon": '<svg viewBox="0 0 24 24"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/></svg>',
    "grafico": '<svg viewBox="0 0 24 24"><path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/></svg>',
    "calendario": '<svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
    "imagen": '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>',
}
PAGES = {}


def tile(rotulo, red, numero, delta, icono, color):
    return (f"<div class='tile'><div class='tile-h {red}'>{rotulo}</div><div class='tile-b'><div>"
            f"<div class='tile-n'>{numero}</div><div class='tile-d'>{delta}</div></div>"
            f"<div class='ico' style='background:{color}'>{ICONOS[icono]}</div></div></div>")


def delta_txt(v, prev, mes_prev):
    if prev is None or prev < 20:
        return f"mes anterior ({mes_prev}): {fmt_n(prev)}" if prev is not None else "&nbsp;"
    d = (v - prev) / prev
    col = UP if d > 0 else DOWN if d < 0 else GREY
    return f"<span style='color:{col};font-weight:600'>{'▲' if d > 0 else '▼' if d < 0 else '•'} {d:+.0%}</span> vs {mes_prev}"


def inicio():
    meses = sorted(mens["mes"].unique())
    mes, prev_m = meses[-1], meses[-2]
    ig_r, fb_r = serie("IG", "alcance_mes"), serie("FB", "alcance_mes")
    ig_i, fb_i = serie("IG", "interacciones"), serie("FB", "interacciones")
    a = D["audiencia"]
    seg = a[a["dimension"] == "Seguidores totales"].set_index("red")["valor"]
    si, sf = D["seguidores_ig"].sort_values("fecha"), D["seguidores_fb"]
    pm = nombre_mes(prev_m).lower()
    st.markdown(
        f"<div class='banner'><div class='fila'><div class='logo'>PNV</div><div>"
        f"<h1>Redes sociales</h1><div class='sub'>EAJ-PNV Muskiz · Instagram y Facebook</div></div>"
        f"<div class='fecha'><span class='chip ambar'>{nombre_mes(mes)} 2026</span><br>"
        f"<span class='chip' style='margin-top:8px'>Datos de Meta Business Suite</span></div></div></div>",
        unsafe_allow_html=True)
    cols = st.columns(4)
    tiles = [
        tile("Instagram · alcance", "ig", fmt_n(ig_r[mes]), delta_txt(ig_r[mes], ig_r[prev_m], pm), "ojo", IG),
        tile("Facebook · alcance", "fb", fmt_n(fb_r[mes]), delta_txt(fb_r[mes], fb_r[prev_m], pm), "ojo", FB),
        tile("Seguidores Instagram", "ig", fmt_n(seg["IG"]), f"<span style='color:{UP};font-weight:600'>▲ {si['seguidores'].iloc[-1] - si['seguidores'].iloc[0]:+d}</span> en lo que va de año", "usuarios", IG),
        tile("Seguidores Facebook", "fb", fmt_n(seg["FB"]), f"<span style='color:{UP};font-weight:600'>▲ {sf['fb_netos'].sum():+d}</span> en lo que va de año", "usuarios", FB),
    ]
    for c, t in zip(cols, tiles):
        c.markdown(t, unsafe_allow_html=True)
    st.write("")
    with st.container(border=True):
        st.markdown("<div class='tarjeta-nav'>El mes en una frase<small>Se calcula con los datos de cada mes</small></div>", unsafe_allow_html=True)
        titular_vista(f"<b class='ig'>Instagram</b>: {fmt_n(ig_r[mes])} cuentas alcanzadas, {frase_posicion(ig_r, mes)}.<br>"
                      f"<b class='fb'>Facebook</b>: {fmt_n(fb_r[mes])} espectadores, {frase_posicion(fb_r, mes)}.")
    st.subheader("Alcance mes a mes")
    c1, c2 = st.columns(2)
    for c_, s_, col_, claro_, tit_, k_ in ((c1, ig_r, IG, IG_CLARO, "Instagram · cuentas alcanzadas", "i_ig"),
                                           (c2, fb_r, FB, FB_CLARO, "Facebook · espectadores", "i_fb")):
        with c_:
            with st.container(border=True):
                rotulo(tit_, col_)
                st.plotly_chart(grafico_barras(s_, col_, claro_, 340, resaltar=mes), width="stretch",
                                config={"displayModeBar": False}, key=k_)
                st.caption(f"Línea punteada: mes típico ({fmt_n(s_.median())}).")
    st.caption("Barra en color pleno: el último mes. Cuentas alcanzadas (Instagram) y espectadores (Facebook) no son la misma métrica y no se suman.")
    st.subheader("Explorar")
    accesos = [("estado", "grafico", "Estado del mes", "¿Cómo vamos este mes?"),
               ("tendencia", "ojo", "Tendencia", "¿Es normal lo que pasó?"),
               ("ritmo", "calendario", "Ritmo", "¿Cuándo publicamos y qué efecto tiene?"),
               ("contenido", "imagen", "Contenido", "¿Qué publicaciones funcionan?"),
               ("audiencia", "usuarios", "Audiencia", "¿Quién nos sigue?")]
    cols = st.columns(len(accesos))
    for c, (clave, ico, tit, preg) in zip(cols, accesos):
        with c.container(border=True):
            st.markdown(f"<div class='tarjeta-nav'>{tit}<small>{preg}</small></div>", unsafe_allow_html=True)
            if clave in PAGES:
                st.page_link(PAGES[clave], label="Abrir →")


def estado_mes():
    meses = sorted(mens["mes"].unique())
    c1, c2, _ = st.columns([1, 1.4, 2])
    mes = c1.selectbox("Mes", meses[::-1], format_func=lambda m: f"{nombre_mes(m)} 2026", label_visibility="collapsed")
    red = c2.segmented_control("Red", ["Ambas", "Instagram", "Facebook"], default="Ambas", label_visibility="collapsed") or "Ambas"
    st.title(f"Estado del mes · {nombre_mes(mes)} 2026")

    ig_r, ig_i = serie("IG", "alcance_mes"), serie("IG", "interacciones")
    fb_r, fb_i = serie("FB", "alcance_mes"), serie("FB", "interacciones")
    partes = []
    if red in ("Ambas", "Instagram"):
        partes.append(f"<b class='ig'>Instagram</b>: {fmt_n(ig_r[mes])} cuentas alcanzadas, {frase_posicion(ig_r.loc[:mes], mes)}.")
    if red in ("Ambas", "Facebook"):
        partes.append(f"<b class='fb'>Facebook</b>: {fmt_n(fb_r[mes])} espectadores, {frase_posicion(fb_r.loc[:mes], mes)}.")
    st.markdown(f"<div class='titular'>{'<br>'.join(partes)}</div>", unsafe_allow_html=True)

    ayuda_ig = "Cuentas distintas que vieron contenido de Instagram en el mes. No se suman entre meses."
    ayuda_fb = "Personas distintas que vieron contenido de Facebook en el mes. No se suman entre meses."
    if red == "Ambas":
        a, b = st.columns(2)
        with a:
            kpi("Instagram · cuentas alcanzadas", ig_r, IG, mes, ayuda_ig)
            kpi("Instagram · interacciones", ig_i, IG, mes, "Interacciones en Instagram durante el mes.")
        with b:
            kpi("Facebook · espectadores", fb_r, FB, mes, ayuda_fb)
            kpi("Facebook · interacciones", fb_i, FB, mes, "Interacciones en Facebook durante el mes.")
    else:
        a, b = st.columns(2)
        r, i, col, ay = (ig_r, ig_i, IG, ayuda_ig) if red == "Instagram" else (fb_r, fb_i, FB, ayuda_fb)
        with a: kpi(f"{red} · {'cuentas alcanzadas' if red == 'Instagram' else 'espectadores'}", r, col, mes, ay)
        with b: kpi(f"{red} · interacciones", i, col, mes, f"Interacciones en {red} durante el mes.")

    items = []
    if red in ("Ambas", "Instagram"):
        items += [("Instagram · cuentas alcanzadas", ig_r), ("Instagram · interacciones", ig_i)]
    if red in ("Ambas", "Facebook"):
        items += [("Facebook · espectadores", fb_r), ("Facebook · interacciones", fb_i)]
    av = avisos(items, mes)
    st.subheader("Qué merece atención")
    if av:
        for t in av:
            st.markdown(f"<div class='aviso'>{t}</div>", unsafe_allow_html=True)
    else:
        st.caption("Ningún indicador principal sale de su rango habitual este mes.")

    st.subheader("Seguidores y publicaciones")
    with st.container():
        x, y, z = st.columns(3)
        sn = serie("IG", "seguidores_nuevos")
        x.metric("Instagram · seguidores nuevos", fmt_n(sn[mes]), f"mes anterior: {fmt_n(sn.shift(1)[mes])}" if mes != meses[0] else None, delta_color="off", border=True)
        sf = D["seguidores_fb"].set_index("mes")
        y.metric("Facebook · altas / bajas", f"{sf.loc[mes, 'fb_altas']} / {sf.loc[mes, 'fb_bajas']}", f"netos {sf.loc[mes, 'fb_netos']:+d}", delta_color="off", border=True)
        z.metric("Publicaciones en el muro", int(pubs.get(mes, 0)), border=True)
    st.subheader("Visualizaciones, visitas y clics")
    with st.container():
        rows = []
        for r_, n_ in (("IG", "Instagram"), ("FB", "Facebook")):
            m_ = mens[(mens["red"] == r_) & (mens["mes"] == mes)].iloc[0]
            rows.append({"Red": n_, "Visualizaciones": m_["visualizaciones"], "Visitas al perfil": m_["visitas"], "Clics en el enlace": m_["clics_enlace"]})
        st.dataframe(pd.DataFrame(rows).set_index("Red"), width="stretch")
    with st.popover("Definiciones y avisos"):
        st.markdown("**Mes típico:** mediana de los meses disponibles hasta el seleccionado.  \n"
                    "**Rango habitual:** de los percentiles 25 a 75 de esos meses.  \n"
                    "**Variación:** solo se muestra si el mes anterior tiene al menos 20 unidades, para no dar porcentajes engañosos.  \n"
                    "**Alcance:** cuentas (Instagram) y espectadores (Facebook) no son la misma métrica y no se suman.  \n"
                    "**Mayo y julio de Facebook:** Meta muestra esas cifras redondeadas.")


def grafico_serie(s, color, alto=190, resaltar=None):
    """Serie mensual con banda del rango habitual, mes típico y etiquetas en máximo y mínimo."""
    q1, q3, med = s.quantile(0.25), s.quantile(0.75), s.median()
    xs = [nombre_mes(m) for m in s.index]
    top = float(max(s.max(), 1))
    fig = go.Figure()
    fig.add_hrect(y0=q1, y1=q3, fillcolor="#EEF0F4", line_width=0, layer="below")
    fig.add_hline(y=med, line=dict(color="#B7BEC9", width=1, dash="dot"), layer="below")
    fig.add_scatter(x=xs, y=s.values, mode="lines", line=dict(color=color, width=2.5),
                    hovertemplate="%{x}: %{y:,.0f}<extra></extra>", showlegend=False)
    marcas = {s.idxmax(): "arriba", s.idxmin(): "abajo"}
    if resaltar is not None:
        marcas[resaltar] = marcas.get(resaltar, "derecha")
    for m, pos in marcas.items():
        fig.add_scatter(x=[nombre_mes(m)], y=[s[m]], mode="markers+text", text=[fmt_n(s[m])],
                        textposition={"arriba": "top center", "abajo": "bottom center", "derecha": "middle right"}[pos],
                        textfont=dict(size=11, color=NAVY), marker=dict(color=color, size=9, line=dict(color="white", width=2)),
                        hoverinfo="skip", showlegend=False, cliponaxis=False)
    fig.update_xaxes(showgrid=False, tickfont=dict(size=10, color=GREY), fixedrange=True)
    fig.update_yaxes(visible=False, range=[-top * 0.16, top * 1.2], fixedrange=True)
    fig.update_layout(height=alto, margin=dict(l=4, r=4, t=6, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


IG_CLARO, FB_CLARO = "#A9D6BF", "#B9D0EA"


def grafico_barras(s, color, claro, alto=360, resaltar=None, con_signo=False):
    """Barras mensuales: valor sobre cada barra, último mes en color pleno y línea del mes típico."""
    xs = [nombre_mes(m) for m in s.index]
    med = float(s.median())
    colores = [(DOWN if (con_signo and v < 0) else color) if (resaltar is None or m == resaltar)
               else (("#EAB5B3" if (con_signo and v < 0) else claro)) for m, v in zip(s.index, s.values)]
    fig = go.Figure(go.Bar(x=xs, y=s.values, marker=dict(color=colores), text=[fmt_n(v) if not con_signo else f"{v:+.0f}" if v else "0" for v in s.values],
                           textposition="outside", textfont=dict(size=12, color=NAVY), cliponaxis=False,
                           hovertemplate="%{x}: %{y:,.0f}<extra></extra>", showlegend=False))
    fig.update_traces(marker_cornerradius=7, marker_line_width=0)
    fig.add_hline(y=med, line=dict(color="rgba(27,42,74,.35)", width=1.2, dash="dot"))
    top, low = float(max(s.max(), 1)), float(min(s.min(), 0))
    fig.update_xaxes(showgrid=False, tickfont=dict(size=12, color=GREY), fixedrange=True, linecolor="#CBD2DA")
    fig.update_yaxes(gridcolor="rgba(27,42,74,.07)", zeroline=False, tickfont=dict(size=11, color="#8A94A3"), fixedrange=True,
                     tickformat=",.0f", range=[low * 1.9 if low < 0 else 0, top * 1.16])
    fig.update_layout(height=alto, margin=dict(l=4, r=8, t=14, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      bargap=0.28, font=dict(color=GREY), separators=",.")
    return fig


def rotulo(txt, color):
    st.markdown(f"<div style='font-weight:600;color:{color};margin:6px 0 -4px'>{txt}</div>", unsafe_allow_html=True)


def tendencia():
    st.title("Tendencia del año")
    st.caption("Barra en color pleno: el último mes. Línea punteada: el mes típico (la mediana de los 11 meses). "
               "Cada gráfico tiene su propia escala.")
    fb_net = D["seguidores_fb"].set_index("mes")["fb_netos"].astype(float)
    pares = {
        "Alcance": [(serie("IG", "alcance_mes"), "Instagram · cuentas alcanzadas", IG, IG_CLARO, False),
                    (serie("FB", "alcance_mes"), "Facebook · espectadores", FB, FB_CLARO, False)],
        "Reacciones": [(serie("IG", "interacciones"), "Instagram · interacciones", IG, IG_CLARO, False),
                       (serie("FB", "interacciones"), "Facebook · interacciones", FB, FB_CLARO, False)],
        "Seguidores": [(serie("IG", "seguidores_nuevos"), "Instagram · seguidores nuevos", IG, IG_CLARO, False),
                       (fb_net, "Facebook · seguidores netos (altas menos bajas)", FB, FB_CLARO, True)],
    }
    t1, t2, t3, t4 = st.tabs(["Alcance", "Reacciones", "Seguidores", "Otros indicadores"])
    def dibujar(pareja, clave):
        c1, c2 = st.columns(2)
        for c, (sr, tit, col, claro, signo), k in zip((c1, c2), pareja, ("ig", "fb")):
            with c:
                with st.container(border=True):
                    rotulo(tit, col)
                    st.plotly_chart(grafico_barras(sr, col, claro, 380, resaltar=ultimo, con_signo=signo),
                                    width="stretch", config={"displayModeBar": False}, key=f"t_{clave}_{k}")
                    st.caption(f"Línea punteada: mes típico ({fmt_n(sr.median())}).")
    with t1:
        titular_vista("¿A cuánta gente llegamos cada mes?")
        dibujar(pares["Alcance"], "alc")
        leerlo("cuentas alcanzadas (Instagram) y espectadores (Facebook) no son la misma métrica y no se suman entre meses ni entre redes. "
               "Mayo y julio de Facebook son cifras que Meta muestra redondeadas.")
    with t2:
        titular_vista("¿Cómo reaccionan cuando nos ven?")
        dibujar(pares["Reacciones"], "rea")
    with t3:
        titular_vista("¿Crece la audiencia?")
        dibujar(pares["Seguidores"], "seg")
        leerlo("Meta no da las bajas de Instagram, así que ahí solo se ven los seguidores nuevos. En Facebook, las barras rojas son meses con más bajas que altas.")
    with t4:
        campo_sel = st.segmented_control("Indicador", ["Visualizaciones", "Visitas al perfil", "Clics en el enlace"],
                                        default="Visualizaciones", label_visibility="collapsed") or "Visualizaciones"
        campo = {"Visualizaciones": "visualizaciones", "Visitas al perfil": "visitas", "Clics en el enlace": "clics_enlace"}[campo_sel]
        dibujar([(serie("IG", campo), f"Instagram · {campo_sel.lower()}", IG, IG_CLARO, False),
                 (serie("FB", campo), f"Facebook · {campo_sel.lower()}", FB, FB_CLARO, False)], f"otros_{campo}")


def _limpio(t, n=26):
    t = re.sub(r"[^\w\s.,;:¿?¡!()%€/-]", "", str(t)).strip()
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def ritmo():
    st.title("Ritmo de publicación")
    st.caption("¿Se nota publicar en las visualizaciones? Del 1 de enero al 10 de diciembre de 2026.")
    f = dia.copy()
    f["total"] = f["ig_visualizaciones"] + f["fb_visualizaciones"]
    tot = f["total"]
    dias_pub = set(muro["fecha"]) | {x + pd.Timedelta(days=1) for x in muro["fecha"]}
    es_pub = f["fecha"].isin(dias_pub)
    parte = tot[es_pub].sum() / tot.sum()
    titular_vista(f"Los días con publicación en el muro (o el siguiente) son el <b>{es_pub.mean():.0%}</b> del año, "
                  f"pero reúnen el <b>{parte:.0%}</b> de las visualizaciones.")

    # Gráfico principal: visualizaciones por día, con las publicaciones marcadas
    top = float(tot.max())
    fig = go.Figure()
    fig.add_bar(x=f["fecha"], y=f["ig_visualizaciones"], name="Instagram", marker_color=IG,
                hovertemplate="%{x|%d %b}: %{y:,.0f} en Instagram<extra></extra>")
    fig.add_bar(x=f["fecha"], y=f["fb_visualizaciones"], name="Facebook", marker_color=FB,
                hovertemplate="%{x|%d %b}: %{y:,.0f} en Facebook<extra></extra>")
    pub = muro.drop_duplicates("fecha")
    fig.add_scatter(x=pub["fecha"], y=[-top * 0.045] * len(pub), mode="markers", name="Publicación en el muro",
                    marker=dict(symbol="diamond", size=9, color="#E2A63A", line=dict(color="white", width=1)),
                    hovertemplate="%{x|%d %b}: publicación en el muro<extra></extra>")
    vistos = set()
    for _, r in f.nlargest(8, "total").iterrows():
        if len(vistos) >= 4:
            break
        cand = muro[muro["fecha"].isin([r["fecha"], r["fecha"] - pd.Timedelta(days=1)])].sort_values("visualizaciones", ascending=False)
        if len(cand) and cand.iloc[0]["titulo"] not in vistos:
            vistos.add(cand.iloc[0]["titulo"])
            fig.add_annotation(x=r["fecha"], y=r["total"], text=_limpio(cand.iloc[0]["titulo"]), showarrow=True, arrowhead=0,
                               arrowcolor="#9AA5B5", ax=0, ay=-26, font=dict(size=11, color=NAVY), bgcolor="white", borderpad=2)
    ms = pd.date_range(f["fecha"].min().replace(day=1), f["fecha"].max(), freq="MS")
    fig.update_xaxes(tickvals=ms, ticktext=[MESES_L[m.month - 1] for m in ms], tickfont=dict(size=12, color=GREY), fixedrange=True, linecolor="#CBD2DA")
    fig.update_yaxes(gridcolor="#E7EBF0", tickformat=",.0f", tickfont=dict(size=11, color="#8A94A3"), fixedrange=True, zeroline=False,
                     range=[-top * 0.09, top * 1.2])
    fig.update_layout(barmode="stack", bargap=0.15, height=430, margin=dict(l=4, r=8, t=40, b=0), plot_bgcolor="rgba(0,0,0,0)",
                      paper_bgcolor="rgba(0,0,0,0)", separators=",.", font=dict(color=GREY),
                      legend=dict(orientation="h", y=1.1, x=0, font=dict(size=12)))
    with st.container(border=True):
        rotulo("Visualizaciones por día", NAVY)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption("Rombo ámbar: día en que se publicó en el muro. Los rótulos nombran la publicación de los cuatro días con más visualizaciones.")

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            rotulo("Un día con publicación frente a uno sin ella", NAVY)
            valores = [float(tot[es_pub].median()), float(tot[~es_pub].median())]
            fb_ = go.Figure(go.Bar(x=["Con publicación (o el día siguiente)", "Sin publicación"], y=valores,
                                   marker_color=[NAVY, "#C2C9D1"], text=[fmt_n(v) for v in valores], textposition="outside",
                                   textfont=dict(size=14, color=NAVY), cliponaxis=False, hoverinfo="skip"))
            fb_.update_xaxes(tickfont=dict(size=12, color=GREY), fixedrange=True, linecolor="#CBD2DA")
            fb_.update_yaxes(visible=False, range=[0, max(valores) * 1.2], fixedrange=True)
            fb_.update_layout(height=320, margin=dict(l=4, r=4, t=10, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                              bargap=0.45, separators=",.")
            st.plotly_chart(fb_, width="stretch", config={"displayModeBar": False})
            st.caption("Visualizaciones de un día típico (mediana de los días de cada tipo).")
    with c2:
        top20 = f.nlargest(20, "total")
        with st.container(border=True):
            rotulo("Los 20 días con más visualizaciones", NAVY)
            n_ = int(top20["fecha"].isin(dias_pub).sum())
            fc = go.Figure(go.Bar(x=["Con publicación (o el día siguiente)", "Sin publicación"], y=[n_, 20 - n_],
                                  marker_color=[NAVY, "#C2C9D1"], text=[n_, 20 - n_], textposition="outside",
                                  textfont=dict(size=14, color=NAVY), cliponaxis=False, hoverinfo="skip"))
            fc.update_xaxes(tickfont=dict(size=12, color=GREY), fixedrange=True, linecolor="#CBD2DA")
            fc.update_yaxes(visible=False, range=[0, 22], fixedrange=True)
            fc.update_layout(height=320, margin=dict(l=4, r=4, t=10, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                             bargap=0.45)
            st.plotly_chart(fc, width="stretch", config={"displayModeBar": False})
            st.caption("De los 20 mejores días, cuántos coinciden con una publicación en el muro.")

    ia = serie("IG", "interacciones")
    xs = pubs.reindex(ia.index, fill_value=0).astype(float)
    st.subheader("¿Más publicaciones, más reacciones?")
    c3, c4 = st.columns(2)
    for c, sr, tit, col, claro, k in ((c3, xs, "Publicaciones en el muro, por mes", "#E2A63A", "#F1D9A0", "r_pub"),
                                      (c4, ia, "Reacciones en Instagram, por mes", IG, IG_CLARO, "r_int")):
        with c:
            with st.container(border=True):
                rotulo(tit, col if col != "#E2A63A" else "#B7801A")
                st.plotly_chart(grafico_barras(sr, col, claro, 320, resaltar=ultimo), width="stretch",
                                config={"displayModeBar": False}, key=k)
    rho = xs.corr(ia, method="spearman")
    leerlo(f"los meses con más publicaciones tienden a tener más reacciones en Instagram (correlación de rangos {f'{rho:.2f}'.replace('.', ',')}, "
           f"con solo {len(ia)} meses). Es una asociación: no demuestra que publicar más las genere.")


PLURAL = {"Foto": "Fotos", "Reel": "Reels", "Multimedia": "Publicaciones multimedia", "Secuencia": "Secuencias", "Historia": "Historias"}
RED_N = {"IG": "Instagram", "FB": "Facebook"}


def barras(etiquetas, valores, colores, textos, titulo, alto=None, orient="h"):
    """Barras simples con la cifra escrita en cada barra: se lee sin eje ni leyenda."""
    alto = alto or (70 + 52 * len(etiquetas))
    fig = go.Figure(go.Bar(y=etiquetas, x=valores, orientation="h", marker_color=colores, text=textos,
                           textposition="outside", textfont=dict(size=15, color=NAVY), cliponaxis=False,
                           hoverinfo="skip")) if orient == "h" else go.Figure(go.Bar(
        x=etiquetas, y=valores, marker_color=colores, text=textos, textposition="outside",
        textfont=dict(size=15, color=NAVY), cliponaxis=False, hoverinfo="skip"))
    if orient == "h":
        fig.update_xaxes(visible=False, range=[0, max(valores) * 1.25], fixedrange=True)
        fig.update_yaxes(autorange="reversed", fixedrange=True, tickfont=dict(size=14, color=NAVY))
    else:
        fig.update_yaxes(visible=False, range=[0, max(valores) * 1.25], fixedrange=True)
        fig.update_xaxes(fixedrange=True, tickfont=dict(size=14, color=NAVY))
    fig.update_traces(marker_cornerradius=6, marker_line_width=0)
    fig.update_layout(title=dict(text=titulo, x=0, font=dict(size=16, color=NAVY)), height=alto,
                      margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", bargap=0.38,
                      separators=",.")
    return fig


def titular_vista(txt):
    st.markdown(f"<div class='titular'>{txt}</div>", unsafe_allow_html=True)


def contenido_vista():
    st.title("Qué contenido funciona")
    d = cont[cont["formato"] != "Sin dato"].copy()
    d["grupo"] = d["formato"].map(PLURAL) + " en " + d["red_medida"].map(RED_N)
    n_total = len(d)
    hist = d[d["formato"] == "Historia"]
    tv, ti = cruz[["vis_ig", "vis_fb"]].sum(), cruz[["int_ig", "int_fb"]].sum()
    pv_fb, pi_ig = tv.vis_fb / tv.sum(), ti.int_ig / ti.sum()

    modo = st.segmented_control("Ver", ["Llegan a más gente", "Generan más reacciones"], default="Llegan a más gente", label_visibility="collapsed") or "Llegan a más gente"
    col, unidad = ("visualizaciones", "visualizaciones") if modo.startswith("Llegan") else ("interacciones", "reacciones")
    g = d.dropna(subset=[col]).groupby("grupo")[col].agg(["count", "median"]).sort_values("median", ascending=False)
    ok = g[g["count"] >= 5]
    mejor = ok.index[0]

    # Fila 1 · cuatro cifras
    k = st.columns(4)
    k[0].metric("Publicaciones analizadas", fmt_n(n_total), f"{len(muro)} en el muro", delta_arrow="off", delta_color="off", border=True)
    k[1].metric(f"Mejor formato en {unidad}", fmt_n(ok.iloc[0]["median"]), f"{mejor}", delta_arrow="off", delta_color="off", border=True)
    k[2].metric("Historias de Instagram", f"{len(hist) / n_total:.0%}", f"{len(hist)} de {n_total} publicaciones", delta_arrow="off", delta_color="off", border=True)
    k[3].metric("Publicadas en las dos redes", f"{len(cruz)}", f"{'Facebook' if pv_fb > .5 else 'Instagram'} suma más visualizaciones", delta_arrow="off", delta_color="off", border=True)

    # Fila 2 · formato (grande) + reparto entre redes
    c1, c2 = st.columns([3, 2])
    with c1.container(border=True):
        colores = [IG if x.endswith("Instagram") else FB for x in g.index]
        etiquetas = [f"{x}  ({int(c)})" for x, c in zip(g.index, g["count"])]
        st.plotly_chart(barras(etiquetas, g["median"].values, colores, [fmt_n(v) for v in g["median"]],
                               f"{unidad.capitalize()} de una publicación habitual, por formato", 330), width="stretch", config={"displayModeBar": False})
        st.caption("Entre paréntesis, el número de publicaciones. Verde: Instagram. Azul: Facebook. «Habitual» es el valor central: la mitad consigue más y la otra mitad menos."
                   + (" Las reacciones de Instagram suman me gusta, comentarios, compartidos, guardados y respuestas a historias." if col == "interacciones" else ""))
    with c2.container(border=True):
        st.markdown("**Publicar lo mismo en las dos redes**")
        fig = go.Figure()
        cats = ["Reacciones", "Visualizaciones"]
        vals_ig = [ti.int_ig / ti.sum() * 100, tv.vis_ig / tv.sum() * 100]
        vals_fb = [ti.int_fb / ti.sum() * 100, tv.vis_fb / tv.sum() * 100]
        fig.add_bar(y=cats, x=vals_ig, orientation="h", name="Instagram", marker_color=IG, text=[f"Instagram {v:.0f} %" for v in vals_ig],
                    textposition="inside", insidetextanchor="middle", textfont=dict(color="white", size=14), hoverinfo="skip")
        fig.add_bar(y=cats, x=vals_fb, orientation="h", name="Facebook", marker_color=FB, text=[f"Facebook {v:.0f} %" for v in vals_fb],
                    textposition="inside", insidetextanchor="middle", textfont=dict(color="white", size=14), hoverinfo="skip")
        fig.update_layout(barmode="stack", showlegend=False, height=240, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", bargap=0.3)
        fig.update_xaxes(visible=False, range=[0, 100], fixedrange=True)
        fig.update_yaxes(fixedrange=True, tickfont=dict(size=14, color=NAVY))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption(f"Reparto entre redes del total de las {len(cruz)} publicaciones compartidas. Son pocos casos con temas distintos: "
                   "indica qué aporta cada red, no que publicar en las dos rinda más o menos.")
        if len(hist):
            st.markdown(f"<div class='nota'>Cada historia se ve unas <b>{fmt_n(hist['visualizaciones'].median())}</b> veces.</div>", unsafe_allow_html=True)

    # Fila 3 · mejores publicaciones
    with st.container(border=True):
        st.markdown("**Las 5 publicaciones que más se vieron**")
        top = muro.dropna(subset=["visualizaciones"]).nlargest(5, "visualizaciones").copy()
        top["Red"] = top["cruzada"].map({"sí": "Instagram y Facebook"}).fillna(top["red_medida"].map(RED_N))
        top = top[["fecha", "titulo", "Red", "visualizaciones"]]
        top.columns = ["Fecha", "Publicación", "Red", "Visualizaciones"]
        st.dataframe(top, hide_index=True, width="stretch",
                     column_config={"Fecha": st.column_config.DateColumn(format="DD/MM/YYYY", width="small"),
                                    "Publicación": st.column_config.TextColumn(width="large"),
                                    "Visualizaciones": st.column_config.ProgressColumn(format="%d", min_value=0, max_value=int(top["Visualizaciones"].max()))})
    with st.expander("Ver todas las publicaciones del muro"):
        c1, c2 = st.columns(2)
        forms = sorted(muro["formato"].unique())
        fsel = c1.multiselect("Formato", forms, default=forms)
        aut = c2.multiselect("Autoría", ["Propia", "Colaboración"], default=["Propia", "Colaboración"])
        t = muro[muro["formato"].isin(fsel) & muro["autoria"].isin(aut)].copy()
        t["Red"] = t["cruzada"].map({"sí": "Instagram y Facebook"}).fillna(t["red_medida"].map(RED_N))
        t = t.sort_values("visualizaciones", ascending=False)[["fecha", "titulo", "formato", "autoria", "Red", "visualizaciones", "interacciones"]]
        t.columns = ["Fecha", "Publicación", "Formato", "Autoría", "Red", "Visualizaciones", "Interacciones"]
        st.dataframe(t, hide_index=True, width="stretch", height=380,
                     column_config={"Fecha": st.column_config.DateColumn(format="DD/MM/YYYY", width="small"),
                                    "Publicación": st.column_config.TextColumn(width="large"),
                                    "Visualizaciones": st.column_config.ProgressColumn(format="%d", min_value=0, max_value=int(muro["visualizaciones"].max())),
                                    "Interacciones": st.column_config.ProgressColumn(format="%d", min_value=0, max_value=int(muro["interacciones"].max()))})


def audiencia_vista():
    import os
    import plotly.express as px
    st.title("Audiencia")
    st.caption("Foto a 10 de diciembre de 2026. Meta no permite ver la audiencia de fechas anteriores.")
    a = D["audiencia"]
    seg = a[a["dimension"] == "Seguidores totales"].set_index("red")["valor"]
    si = D["seguidores_ig"].sort_values("fecha")
    sf = D["seguidores_fb"]
    cats = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
    ed = a[a["dimension"] == "Edad"]
    por_red = {r: ed[ed["red"] == r].set_index("categoria")["valor"].reindex(cats) for r in ("IG", "FB")}
    tot_mid = {r: por_red[r].loc[["45-54", "55-64"]].sum() for r in por_red}
    ci = a[a["dimension"] == "Ciudad"]
    top1 = {r: ci[ci["red"] == r].nlargest(1, "valor").iloc[0] for r in ("IG", "FB")}

    # Fila 1 · cuatro cifras clave
    k = st.columns(4)
    k[0].metric("Seguidores en Instagram", fmt_n(seg["IG"]), f"{si['seguidores'].iloc[-1] - si['seguidores'].iloc[0]:+d} en lo que va de año", border=True)
    k[1].metric("Seguidores en Facebook", fmt_n(seg["FB"]), f"{sf['fb_netos'].sum():+d} en lo que va de año", border=True)
    k[2].metric("Edad más habitual: 45 a 64 años", f"{tot_mid['IG']:.0f} % · {tot_mid['FB']:.0f} %", "Instagram · Facebook", delta_arrow="off", delta_color="off", border=True)
    k[3].metric("Ciudad con más seguidores", f"{top1['IG']['categoria']} · {top1['FB']['categoria']}",
                f"{top1['IG']['valor']:.0f} % en Instagram · {top1['FB']['valor']:.0f} % en Facebook", delta_arrow="off", delta_color="off", border=True)

    # Fila 2 · ranking + mapa
    red_mapa = st.segmented_control("Red", ["Instagram", "Facebook"], default="Instagram", key="mapa_red", label_visibility="collapsed") or "Instagram"
    rm = "IG" if red_mapa == "Instagram" else "FB"
    color, claro = (IG, IG_L) if rm == "IG" else (FB, FB_L)
    COORD = {"Muskiz": (43.3167, -3.1000), "Bilbao": (43.2630, -2.9350), "Vitoria-Gasteiz": (42.8467, -2.6716),
             "Santurtzi": (43.3283, -3.0322), "Barakaldo": (43.2956, -2.9856), "Ortuella": (43.3128, -3.0592),
             "Portugalete": (43.3206, -3.0197), "Basauri": (43.2400, -2.8883), "Eibar": (43.1842, -2.4730),
             "Galdakao": (43.2306, -2.8417), "Gallarta": (43.3118, -3.0711), "Castro Urdiales": (43.3833, -3.2167),
             "Sestao": (43.3086, -3.0069)}
    todas = ci[ci["red"] == rm].sort_values("valor", ascending=False)
    m = todas[todas["categoria"].isin(COORD)].copy()
    m["lat"] = m["categoria"].map(lambda c: COORD[c][0]); m["lon"] = m["categoria"].map(lambda c: COORD[c][1])
    m["etiqueta"] = m.apply(lambda r: f"{r['categoria']} {r['valor']:.0f} %" if r["valor"] >= 5 else "", axis=1)
    fuera = todas[~todas["categoria"].isin(COORD)]

    cl, cm = st.columns([2, 3.4])
    with cl.container(border=True):
        st.markdown(f"**Ciudades con más seguidores · {red_mapa}**")
        t = todas[["categoria", "valor"]].rename(columns={"categoria": "Ciudad", "valor": "Seguidores"})
        st.dataframe(t, hide_index=True, width="stretch", height=38 + 35 * len(t),
                     column_config={"Seguidores": st.column_config.ProgressColumn("% de seguidores", format="%.1f %%", min_value=0, max_value=float(t["Seguidores"].max()))})
        st.caption("Meta solo da las ciudades principales.")
    with cm.container(border=True):
        st.markdown(f"**Mapa de seguidores · {red_mapa}**")
        fig = px.scatter_map(m, lat="lat", lon="lon", size="valor", color="valor", text="etiqueta", hover_name="categoria",
                             hover_data={"lat": False, "lon": False, "valor": ":.1f", "etiqueta": False},
                             color_continuous_scale=[claro, color], size_max=34, zoom=9.0, center={"lat": 43.1, "lon": -2.85},
                             map_style="white-bg" if os.environ.get("SIN_MAPA_BASE") else "carto-positron", height=max(430, 38 + 35 * len(todas)))
        fig.update_traces(marker=dict(opacity=0.82), textposition="top center", textfont=dict(size=13, color=NAVY))
        fig.update_layout(coloraxis_showscale=False, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False, "scrollZoom": True})
        st.caption("Tamaño y color de cada círculo: porcentaje de seguidores de la red en esa ciudad."
                   + (" Fuera del mapa: " + ", ".join(f"{c} ({v:.0f} %)" for c, v in zip(fuera["categoria"], fuera["valor"])) + "." if len(fuera) else ""))

    # Fila 3 · edad, sexo y crecimiento
    c1, c2, c3 = st.columns([4, 3, 4])
    with c1.container(border=True):
        st.markdown("**Edad de los seguidores**")
        fig = go.Figure()
        for r, col in (("IG", IG), ("FB", FB)):
            v = por_red[r]
            fig.add_bar(y=cats, x=v.values, orientation="h", name=RED_N[r], marker_color=col, text=[f"{x:.0f} %" for x in v],
                        textposition="outside", textfont=dict(size=12, color=NAVY), cliponaxis=False, hoverinfo="skip")
        fig.update_layout(barmode="group", height=330, margin=dict(l=10, r=30, t=10, b=10), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          bargap=0.25, legend=dict(orientation="h", y=1.08, x=0, font=dict(size=13)))
        fig.update_xaxes(visible=False, range=[0, max(por_red["IG"].max(), por_red["FB"].max()) * 1.25], fixedrange=True)
        fig.update_yaxes(autorange="reversed", fixedrange=True, tickfont=dict(size=13, color=NAVY))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption("La mayoría tiene entre 45 y 64 años; en Facebook, además, el " f"{por_red['FB']['65+']:.0f} % supera los 65.")
    with c2.container(border=True):
        st.markdown("**Hombres y mujeres**")
        sx = a[a["dimension"] == "Sexo"]
        sh = sx[sx["categoria"] == "Hombres"].set_index("red")["valor"]
        sm = sx[sx["categoria"] == "Mujeres"].set_index("red")["valor"]
        fig = go.Figure()
        for r, col in (("IG", IG), ("FB", FB)):
            fig.add_trace(go.Pie(values=[sm[r], sh[r]], labels=["Mujeres", "Hombres"], hole=0.62, sort=False, direction="clockwise",
                                 marker=dict(colors=[col, "#D5DCE6"]), textinfo="none", hoverinfo="skip", showlegend=False,
                                 domain=dict(x=[0, 0.48] if r == "IG" else [0.52, 1], y=[0.05, 1]),
                                 title=dict(text=f"{sm[r]:.0f} %<br>mujeres", font=dict(size=15, color=NAVY), position="middle center")))
        fig.update_layout(height=330, margin=dict(l=0, r=0, t=10, b=30), paper_bgcolor="rgba(0,0,0,0)",
                          annotations=[dict(x=0.24, y=-0.02, text="Instagram", showarrow=False, font=dict(size=14, color=NAVY)),
                                       dict(x=0.76, y=-0.02, text="Facebook", showarrow=False, font=dict(size=14, color=NAVY))])
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption(f"Hay más hombres: {sh['IG']:.0f} % en Instagram y {sh['FB']:.0f} % en Facebook.")
    with c3.container(border=True):
        st.markdown("**Facebook: seguidores ganados cada mes**")
        net = sf["fb_netos"].astype(float)
        fig = barras([nombre_mes(m) for m in sf["mes"]], net.abs().values, [UP if v >= 0 else DOWN for v in net],
                     [("0" if v == 0 else f"{v:+.0f}") for v in net], "", 330, orient="v")
        fig.update_traces(y=net.values)
        fig.update_yaxes(range=[min(net.min() * 1.6, -2), net.max() * 1.35], visible=False)
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption(f"Altas {sf['fb_altas'].sum()}, bajas {sf['fb_bajas'].sum()}: {sf['fb_netos'].sum():+d}. Instagram pasó de {si['seguidores'].iloc[0]} a {si['seguidores'].iloc[-1]} "
                   "(Meta no da sus bajas; el dato inicial es del informe de BIOK).")


PAGES.update({
    "inicio": st.Page(inicio, title="Inicio", url_path="inicio", default=True),
    "estado": st.Page(estado_mes, title="Estado del mes", url_path="estado"),
    "tendencia": st.Page(tendencia, title="Tendencia", url_path="tendencia"),
    "ritmo": st.Page(ritmo, title="Ritmo", url_path="ritmo"),
    "contenido": st.Page(contenido_vista, title="Contenido", url_path="contenido"),
    "audiencia": st.Page(audiencia_vista, title="Audiencia", url_path="audiencia"),
})
pg = st.navigation(list(PAGES.values()), position="top")
pg.run()
st.caption("Fuente: Meta Business Suite, solo lectura. Resúmenes mensuales hasta el 30 de noviembre de 2026; actividad diaria y contenido hasta el 10 de diciembre (día parcial); audiencia a 10 de diciembre.")
