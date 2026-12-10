"""Dashboard de redes sociales · EAJ-PNV Muskiz (Instagram y Facebook).

Lee los CSV de la carpeta data/. Cada mes basta con sustituir los ficheros
por los nuevos (mismas columnas) y volver a desplegar o recargar la página.
Ninguna métrica sale de fuera de esos ficheros.
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent / "data"
IG, FB = "#2E8B5E", "#4F86C6"
IG_L, FB_L = "#A9D6BF", "#B9D0EA"
UP, DOWN, NAVY, GREY = "#6BA43A", "#D9534F", "#1B2A4A", "#6E7A8C"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov"]

st.set_page_config(page_title="Redes PNV Muskiz", page_icon="📊", layout="wide")
st.markdown(
    f"""<style>
    .block-container {{ max-width: 1200px; padding-top: 4.5rem; }}
    h1, h2, h3 {{ color: {NAVY}; letter-spacing: -0.01em; }}
    [data-testid="stHeaderActionElements"] {{ display: none; }}
    div[data-testid="stMetric"] {{ border-radius: 8px; }}
    .nota {{ background:#F6F7F9; border-left:3px solid #E2A63A; padding:8px 12px;
        font-size:0.9rem; border-radius:4px; }}
    .titular {{ font-size:1.15rem; line-height:1.5; color:{NAVY}; margin:0.2rem 0 1.2rem; }}
    .titular b.ig {{ color:{IG}; }} .titular b.fb {{ color:{FB}; }}
    .aviso {{ border:1px solid #E3E6EB; border-left:3px solid #E2A63A; border-radius:6px;
        padding:10px 14px; margin-bottom:8px; color:{NAVY}; font-size:0.95rem; }}
    .rango {{ font-size:0.78rem; color:{GREY}; margin:-6px 0 14px; }}
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def cargar():
    d = {f.stem: pd.read_csv(f) for f in DATA.glob("*.csv")}
    d["diario"]["fecha"] = pd.to_datetime(d["diario"]["fecha"])
    c = d["contenido"]
    c["fecha"] = pd.to_datetime(c["fecha"])
    for col in ("visualizaciones", "espectadores", "interacciones"):
        c[col] = pd.to_numeric(c[col], errors="coerce")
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
    fig.add_hrect(y0=q1, y1=q3, fillcolor="#EEF0F4", line_width=0, layer="below")
    fig.add_hline(y=med, line=dict(color="#B7BEC9", width=1, dash="dot"), layer="below")
    fig.add_scatter(x=xs, y=s.values, mode="lines", line=dict(color=color, width=2.5),
                    hovertemplate="%{x}: %{y:,.0f}<extra></extra>", showlegend=False)
    fig.add_scatter(x=[nombre_mes(mes)], y=[s[mes]], mode="markers",
                    marker=dict(color=color, size=11, line=dict(color="white", width=2)), hoverinfo="skip", showlegend=False)
    fig.update_xaxes(showgrid=False, tickfont=dict(size=10, color=GREY), fixedrange=True)
    fig.update_yaxes(visible=False, range=[-float(s.max()) * 0.06, float(s.max()) * 1.15], fixedrange=True)
    fig.update_layout(height=150, margin=dict(l=0, r=0, t=6, b=0), plot_bgcolor="white", paper_bgcolor="white")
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

    with st.expander("Segundo nivel · seguidores y publicaciones"):
        x, y, z = st.columns(3)
        sn = serie("IG", "seguidores_nuevos")
        x.metric("Instagram · seguidores nuevos", fmt_n(sn[mes]), f"mes anterior: {fmt_n(sn.shift(1)[mes])}" if mes != meses[0] else None, delta_color="off")
        sf = D["seguidores_fb"].set_index("mes")
        y.metric("Facebook · altas / bajas", f"{sf.loc[mes, 'fb_altas']} / {sf.loc[mes, 'fb_bajas']}", f"netos {sf.loc[mes, 'fb_netos']:+d}", delta_color="off")
        z.metric("Publicaciones en el muro", int(pubs.get(mes, 0)))
    with st.expander("Detalle · visualizaciones, visitas y clics"):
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
    fig.update_layout(height=alto, margin=dict(l=4, r=4, t=6, b=0), plot_bgcolor="white", paper_bgcolor="white")
    return fig


def rotulo(txt, color):
    st.markdown(f"<div style='font-weight:600;color:{color};margin:6px 0 -4px'>{txt}</div>", unsafe_allow_html=True)


def tendencia():
    st.title("Tendencia del año")
    st.caption("Cada gráfico tiene su propia escala. Banda gris: rango habitual (percentiles 25 a 75 de los 11 meses). "
               "Línea punteada: mes típico. El punto marca el último mes.")
    fb_net = D["seguidores_fb"].set_index("mes")["fb_netos"].astype(float)
    filas = [
        ("¿A cuánta gente llegamos?", serie("IG", "alcance_mes"), "Instagram · cuentas alcanzadas",
         serie("FB", "alcance_mes"), "Facebook · espectadores"),
        ("¿Cómo reaccionan?", serie("IG", "interacciones"), "Instagram · interacciones",
         serie("FB", "interacciones"), "Facebook · interacciones"),
        ("¿Crece la audiencia?", serie("IG", "seguidores_nuevos"), "Instagram · seguidores nuevos",
         fb_net, "Facebook · seguidores netos (altas menos bajas)"),
    ]
    for titulo, si, ti, sf, tf in filas:
        st.subheader(titulo)
        c1, c2 = st.columns(2)
        with c1:
            rotulo(ti, IG)
            st.plotly_chart(grafico_serie(si, IG, resaltar=ultimo), width="stretch", config={"displayModeBar": False})
        with c2:
            rotulo(tf, FB)
            st.plotly_chart(grafico_serie(sf, FB, resaltar=ultimo), width="stretch", config={"displayModeBar": False})
    leerlo("cuentas alcanzadas (Instagram) y espectadores (Facebook) no son la misma métrica y no se suman entre meses ni entre redes. "
           "Mayo y julio de Facebook son cifras que Meta muestra redondeadas. Meta no da las bajas de Instagram.")
    with st.expander("Más indicadores · visualizaciones, visitas y clics"):
        for campo, nombre in (("visualizaciones", "Visualizaciones"), ("visitas", "Visitas al perfil"), ("clics_enlace", "Clics en el enlace")):
            c1, c2 = st.columns(2)
            with c1:
                rotulo(f"Instagram · {nombre.lower()}", IG)
                st.plotly_chart(grafico_serie(serie("IG", campo), IG, 150), width="stretch", config={"displayModeBar": False}, key=f"ig_{campo}")
            with c2:
                rotulo(f"Facebook · {nombre.lower()}", FB)
                st.plotly_chart(grafico_serie(serie("FB", campo), FB, 150), width="stretch", config={"displayModeBar": False}, key=f"fb_{campo}")


def ritmo():
    st.title("Ritmo de publicación")
    st.caption("¿Qué días se concentra la actividad y cuánto tiene que ver con publicar?")
    f = dia.copy()
    f["total"] = f["ig_visualizaciones"] + f["fb_visualizaciones"]
    f["lunes"] = f["fecha"] - pd.to_timedelta(f["fecha"].dt.dayofweek, unit="D")
    f["dsem"] = f["fecha"].dt.dayofweek
    dias = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    z = f.pivot(index="dsem", columns="lunes", values="total").reindex(range(7))
    pub = muro.drop_duplicates("fecha").copy()
    pub["lunes"] = pub["fecha"] - pd.to_timedelta(pub["fecha"].dt.dayofweek, unit="D")
    pub["dsem"] = pub["fecha"].dt.dayofweek
    tope = float(f["total"].quantile(0.95))
    fig = go.Figure(go.Heatmap(
        z=z.values, x=z.columns, y=[dias[i] for i in z.index], zmin=0, zmax=tope, xgap=2, ygap=2,
        colorscale=[[0, "#F1F3F6"], [1, NAVY]], showscale=False, hovertemplate="%{x|%d %b}: %{z:,.0f} visualizaciones<extra></extra>"))
    fig.add_scatter(x=pub["lunes"], y=[dias[i] for i in pub["dsem"]], mode="markers", name="Publicación en el muro",
                    marker=dict(symbol="circle", size=7, color="#E2A63A", line=dict(color="white", width=1)),
                    hovertemplate="%{x|%d %b}: publicación<extra></extra>")
    fig.update_yaxes(autorange="reversed", fixedrange=True)
    ms = pd.date_range("2026-01-01", "2026-11-01", freq="MS")
    fig.update_xaxes(tickvals=ms, ticktext=[MESES[m.month - 1].capitalize() for m in ms], fixedrange=True)
    st.plotly_chart(layout(fig, "Calendario de actividad: visualizaciones por día (Instagram + Facebook)", 300), width="stretch")
    st.caption("Cuanto más oscuro, más visualizaciones; el color se satura en el percentil 95 para que los picos no borren el resto. "
               "Punto ámbar: día con publicación en el muro.")

    tot = f["total"]
    dias_pub = set(muro["fecha"]) | {x + pd.Timedelta(days=1) for x in muro["fecha"]}
    es_pub = f["fecha"].isin(dias_pub)
    c1, c2, c3 = st.columns(3)
    c1.metric("Días con publicación (o el siguiente)", f"{es_pub.sum()} ({es_pub.mean():.0%} del año)", border=True)
    c2.metric("Parte de las visualizaciones", f"{tot[es_pub].sum() / tot.sum():.0%}", border=True)
    c3.metric("Mediana diaria: con / sin publicación", f"{fmt_n(tot[es_pub].median())} / {fmt_n(tot[~es_pub].median())}", border=True)

    orden = tot.sort_values(ascending=False).reset_index(drop=True)
    acum = orden.cumsum() / orden.sum() * 100
    x = (orden.index + 1) / len(orden) * 100
    fig = go.Figure()
    fig.add_scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color="#B7BEC9", dash="dot"), name="Reparto uniforme", hoverinfo="skip")
    fig.add_scatter(x=x, y=acum, mode="lines", line=dict(color=NAVY, width=3), name="Reparto real",
                    hovertemplate="El %{x:.0f} % de los días reúne el %{y:.0f} % de las visualizaciones<extra></extra>")
    fig.update_xaxes(title="% de los días, de más a menos visualizaciones", ticksuffix=" %", fixedrange=True)
    fig.update_yaxes(title="% acumulado de visualizaciones", ticksuffix=" %", fixedrange=True, gridcolor="#E9ECF0")
    cA, cB = st.columns([3, 2])
    with cA:
        st.plotly_chart(layout(fig, "¿Cuánta actividad concentran los mejores días?", 360), width="stretch")
    with cB:
        p10 = acum[int(len(orden) * 0.10) - 1]
        p20 = acum[int(len(orden) * 0.20) - 1]
        top20 = f.nlargest(20, "total")
        st.metric("Visualizaciones que reúne el 10 % de los días con más actividad", f"{p10:.0f} %", border=True)
        st.metric("Visualizaciones que reúne el 20 % de los días con más actividad", f"{p20:.0f} %", border=True)
        st.caption(f"De los 20 días con más visualizaciones, {top20['fecha'].isin(dias_pub).sum()} coinciden con una publicación en el muro (o el día siguiente).")

    ia = serie("IG", "interacciones")
    xs = pubs.reindex(ia.index, fill_value=0)
    fig = go.Figure()
    fig.add_scatter(x=xs.values, y=ia.values, mode="markers+text", text=[nombre_mes(m) for m in ia.index], textposition="top center",
                    marker=dict(color=IG, size=12, line=dict(color="white", width=2)), hovertemplate="%{text}: %{x} publicaciones, %{y} interacciones<extra></extra>")
    fig.update_xaxes(title="Publicaciones en el muro del mes", dtick=1, fixedrange=True)
    fig.update_yaxes(title="Interacciones en Instagram", fixedrange=True, gridcolor="#E9ECF0")
    st.plotly_chart(layout(fig, "¿Más publicaciones, más interacciones?", 380), width="stretch")
    rho = pd.Series(xs.values).corr(pd.Series(ia.values), method="spearman")
    leerlo(f"cada punto es un mes (n = {len(ia)}). La correlación de rangos es {f'{rho:.2f}'.replace('.', ',')}: los meses con más publicaciones "
           "tienden a tener más interacciones. Es una asociación con pocos meses; por sí sola no demuestra que publicar más las genere.")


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
    fig.update_layout(title=dict(text=titulo, x=0, font=dict(size=16, color=NAVY)), height=alto,
                      margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="white", bargap=0.35)
    return fig


def titular_vista(txt):
    st.markdown(f"<div class='titular'>{txt}</div>", unsafe_allow_html=True)


def contenido_vista():
    st.title("Qué contenido funciona")
    d = cont[cont["formato"] != "Sin dato"].copy()
    d["grupo"] = d["formato"].map(PLURAL) + " en " + d["red_medida"].map(RED_N)
    n_total = len(d)
    hist = d[d["formato"] == "Historia"]

    # 1 · Qué formato funciona mejor
    modo = st.segmented_control("Ver", ["Llegan a más gente", "Generan más reacciones"], default="Llegan a más gente", label_visibility="collapsed") or "Llegan a más gente"
    col, unidad = ("visualizaciones", "visualizaciones") if modo.startswith("Llegan") else ("interacciones", "reacciones")
    g = d.dropna(subset=[col]).groupby("grupo")[col].agg(["count", "median"]).sort_values("median", ascending=False)
    ok = g[g["count"] >= 5]
    mejor = ok.index[0]
    titular_vista(f"<b>{mejor}</b> es lo que {'más gente alcanza' if col == 'visualizaciones' else 'más reacciones genera'}: "
                  f"una publicación habitual consigue unas <b>{fmt_n(ok.iloc[0]['median'])}</b> {unidad}.")
    colores = [IG if x.endswith("Instagram") else FB for x in g.index]
    etiquetas = [f"{x}  ({int(c)})" for x, c in zip(g.index, g["count"])]
    st.plotly_chart(barras(etiquetas, g["median"].values, colores, [fmt_n(v) for v in g["median"]],
                           f"{unidad.capitalize()} de una publicación habitual, por formato"), width="stretch", config={"displayModeBar": False})
    st.caption("Entre paréntesis, el número de publicaciones de cada formato. Verde: Instagram. Azul: Facebook. "
               "«Habitual» es el valor central: la mitad de las publicaciones consigue más y la otra mitad menos.")
    if len(hist):
        st.markdown(f"<div class='nota'>Las historias de Instagram son <b>{len(hist)} de las {n_total} publicaciones ({len(hist) / n_total:.0%})</b>, "
                    f"pero cada una se ve unas {fmt_n(hist['visualizaciones'].median())} veces.</div>", unsafe_allow_html=True)

    # 2 · Mejores publicaciones
    st.subheader("Las 5 publicaciones que más se vieron")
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

    # 3 · Publicar lo mismo en las dos redes
    st.subheader("Publicar lo mismo en las dos redes")
    tv, ti = cruz[["vis_ig", "vis_fb"]].sum(), cruz[["int_ig", "int_fb"]].sum()
    pv_fb, pi_ig = tv.vis_fb / tv.sum(), ti.int_ig / ti.sum()
    titular_vista(f"En las {len(cruz)} publicaciones compartidas, <b>{'Facebook' if pv_fb > .5 else 'Instagram'}</b> suma más visualizaciones "
                  f"({max(pv_fb, 1 - pv_fb):.0%}) y <b>{'Instagram' if pi_ig > .5 else 'Facebook'}</b> más reacciones ({max(pi_ig, 1 - pi_ig):.0%}).")
    fig = go.Figure()
    cats = ["Reacciones", "Visualizaciones"]
    vals_ig = [ti.int_ig / ti.sum() * 100, tv.vis_ig / tv.sum() * 100]
    vals_fb = [ti.int_fb / ti.sum() * 100, tv.vis_fb / tv.sum() * 100]
    fig.add_bar(y=cats, x=vals_ig, orientation="h", name="Instagram", marker_color=IG, text=[f"Instagram {v:.0f} %" for v in vals_ig],
                textposition="inside", insidetextanchor="middle", textfont=dict(color="white", size=15), hoverinfo="skip")
    fig.add_bar(y=cats, x=vals_fb, orientation="h", name="Facebook", marker_color=FB, text=[f"Facebook {v:.0f} %" for v in vals_fb],
                textposition="inside", insidetextanchor="middle", textfont=dict(color="white", size=15), hoverinfo="skip")
    fig.update_layout(barmode="stack", showlegend=False, height=230, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white", bargap=0.3)
    fig.update_xaxes(visible=False, range=[0, 100], fixedrange=True)
    fig.update_yaxes(fixedrange=True, tickfont=dict(size=14, color=NAVY))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.caption(f"Reparto entre redes del total de las {len(cruz)} publicaciones compartidas. Son pocos casos con temas distintos: "
               "indica qué aporta cada red, no que publicar en las dos rinda más o menos.")


def audiencia_vista():
    st.title("Audiencia")
    st.caption("Foto a 10 de diciembre de 2026. Meta no permite ver la audiencia de fechas anteriores.")
    a = D["audiencia"]
    seg = a[a["dimension"] == "Seguidores totales"].set_index("red")["valor"]
    si = D["seguidores_ig"].sort_values("fecha")
    sf = D["seguidores_fb"]
    c1, c2 = st.columns(2)
    c1.metric("Seguidores en Instagram", fmt_n(seg["IG"]), f"{si['seguidores'].iloc[-1] - si['seguidores'].iloc[0]:+d} en lo que va de año", border=True)
    c2.metric("Seguidores en Facebook", fmt_n(seg["FB"]), f"{sf['fb_netos'].sum():+d} en lo que va de año", border=True)

    # 1 · Edad
    cats = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
    ed = a[a["dimension"] == "Edad"]
    por_red = {r: ed[ed["red"] == r].set_index("categoria")["valor"].reindex(cats) for r in ("IG", "FB")}
    tot_mid = {r: por_red[r].loc[["45-54", "55-64"]].sum() for r in por_red}
    st.subheader("¿Qué edad tienen?")
    titular_vista(f"La mayoría tiene <b>entre 45 y 64 años</b>: el {tot_mid['IG']:.0f} % en Instagram y el {tot_mid['FB']:.0f} % en Facebook. "
                  f"En Facebook, además, el {por_red['FB']['65+']:.0f} % tiene 65 años o más.")
    cA, cB = st.columns(2)
    for col_, red, color, claro in ((cA, "IG", IG, IG_L), (cB, "FB", FB, FB_L)):
        v = por_red[red]
        resaltar = {"45-54", "55-64"}
        with col_:
            st.plotly_chart(barras(cats, v.values, [color if c in resaltar else claro for c in cats], [f"{x:.0f} %" for x in v],
                                   RED_N[red], 300, orient="v"), width="stretch", config={"displayModeBar": False}, key=f"edad_{red}")
    st.caption("Porcentaje de seguidores de cada red por tramo de edad. Color fuerte: de 45 a 64 años.")

    # 2 · Sexo
    st.subheader("¿Hombres o mujeres?")
    sx = a[a["dimension"] == "Sexo"]
    sh = sx[sx["categoria"] == "Hombres"].set_index("red")["valor"]
    sm = sx[sx["categoria"] == "Mujeres"].set_index("red")["valor"]
    titular_vista(f"Hay más hombres que mujeres en las dos redes: <b>{sh['IG']:.0f} % frente a {sm['IG']:.0f} %</b> en Instagram "
                  f"y <b>{sh['FB']:.0f} % frente a {sm['FB']:.0f} %</b> en Facebook.")
    fig = go.Figure()
    reds = ["IG", "FB"]
    fig.add_bar(y=[RED_N[r] for r in reds], x=[sm[r] for r in reds], orientation="h", marker_color=NAVY, name="Mujeres",
                text=[f"Mujeres {sm[r]:.0f} %" for r in reds], textposition="inside", insidetextanchor="middle", textfont=dict(color="white", size=15), hoverinfo="skip")
    fig.add_bar(y=[RED_N[r] for r in reds], x=[sh[r] for r in reds], orientation="h", marker_color="#9AA7BA", name="Hombres",
                text=[f"Hombres {sh[r]:.0f} %" for r in reds], textposition="inside", insidetextanchor="middle", textfont=dict(color=NAVY, size=15), hoverinfo="skip")
    fig.update_layout(barmode="stack", showlegend=False, height=200, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="white", bargap=0.3)
    fig.update_xaxes(visible=False, range=[0, 100], fixedrange=True)
    fig.update_yaxes(autorange="reversed", fixedrange=True, tickfont=dict(size=14, color=NAVY))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    # 3 · Ciudades
    st.subheader("¿Dónde viven?")
    ci = a[a["dimension"] == "Ciudad"]
    top2 = {r: ci[ci["red"] == r].nlargest(2, "valor") for r in ("IG", "FB")}
    frase = lambda r: " y ".join(f"{c} ({v:.0f} %)" for c, v in zip(top2[r]["categoria"], top2[r]["valor"]))
    titular_vista(f"En Instagram destacan {frase('IG')}. En Facebook, {frase('FB')}.")
    cA, cB = st.columns(2)
    for col_, red, color in ((cA, "IG", IG), (cB, "FB", FB)):
        x = ci[ci["red"] == red].sort_values("valor", ascending=False)
        with col_:
            st.plotly_chart(barras(list(x["categoria"]), x["valor"].values, [color] * len(x), [f"{v:.0f} %" for v in x["valor"]],
                                   RED_N[red], 70 + 52 * len(x)), width="stretch", config={"displayModeBar": False}, key=f"ciudad_{red}")
    st.caption("Porcentaje de seguidores de cada red. Meta solo da las ciudades principales.")

    # 4 · Crecimiento
    st.subheader("¿Cuánto crecemos?")
    ganados, perdidos = sf["fb_altas"].sum(), sf["fb_bajas"].sum()
    titular_vista(f"<b>Facebook</b> ganó {ganados} seguidores y perdió {perdidos} este año: <b>{sf['fb_netos'].sum():+d}</b> en total. "
                  f"<b>Instagram</b> pasó de {si['seguidores'].iloc[0]} a {si['seguidores'].iloc[-1]}: <b>{si['seguidores'].iloc[-1] - si['seguidores'].iloc[0]:+d}</b>.")
    net = sf["fb_netos"].astype(float)
    fig = barras([nombre_mes(m) for m in sf["mes"]], net.abs().values, [UP if v >= 0 else DOWN for v in net],
                 [("0" if v == 0 else f"{v:+.0f}") for v in net], "Facebook: seguidores que ganamos cada mes (altas menos bajas)", 320, orient="v")
    fig.update_traces(y=net.values)
    fig.update_yaxes(range=[min(net.min() * 1.6, -2), net.max() * 1.35], visible=False)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.caption("Verde: el mes se ganaron más seguidores de los que se perdieron. Rojo: al revés. Meta no da las bajas de Instagram; "
               "el dato inicial de Instagram (31 dic 2025) es del informe de BIOK.")


pg = st.navigation([
    st.Page(estado_mes, title="Estado del mes", url_path="estado", default=True),
    st.Page(tendencia, title="Tendencia", url_path="tendencia"),
    st.Page(ritmo, title="Ritmo", url_path="ritmo"),
    st.Page(contenido_vista, title="Contenido", url_path="contenido"),
    st.Page(audiencia_vista, title="Audiencia", url_path="audiencia"),
], position="top")
pg.run()
st.caption("Fuente: Meta Business Suite, solo lectura. Datos hasta el 30 de noviembre de 2026 (audiencia a 10 de diciembre).")
