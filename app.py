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


def tendencia():
    st.title("Tendencia del año")
    c1, c2 = st.columns([1, 2])
    ind = c1.selectbox("Indicador", {
        "alcance_mes": "Cuentas alcanzadas / espectadores", "interacciones": "Interacciones",
        "visitas": "Visitas", "seguidores_nuevos": "Seguidores nuevos", "visualizaciones": "Visualizaciones"}.keys(),
        format_func=lambda k: {"alcance_mes": "Cuentas alcanzadas / espectadores", "interacciones": "Interacciones",
        "visitas": "Visitas", "seguidores_nuevos": "Seguidores nuevos", "visualizaciones": "Visualizaciones"}[k])
    redes = c2.multiselect("Red", ["Instagram", "Facebook"], default=["Instagram", "Facebook"])
    fig = go.Figure()
    for red, color, n in (("IG", IG, "Instagram"), ("FB", FB, "Facebook")):
        if n in redes:
            s = serie(red, ind)
            fig.add_scatter(x=[nombre_mes(m) for m in s.index], y=s.values, name=n,
                            line=dict(color=color, width=3), mode="lines+markers")
    st.plotly_chart(layout(fig, "Evolución mensual"), width="stretch")
    leerlo("cuentas alcanzadas (Instagram) y espectadores (Facebook) son personas distintas en el mes y no se suman entre meses.")

    with st.expander("Instagram · detalle"):
        r, i = serie("IG", "alcance_mes"), serie("IG", "interacciones")
        xs = [nombre_mes(m) for m in r.index]
        fig = go.Figure()
        for s, t, y in ((r, "Cuentas alcanzadas", "y"), (i, "Interacciones", "y2")):
            pass
        fig.add_bar(x=xs, y=r.values, name="Cuentas alcanzadas", marker_color=IG)
        fig.add_scatter(x=xs, y=i.values, name="Interacciones", yaxis="y2", line=dict(color=GREY, width=2), mode="lines+markers")
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False))
        st.plotly_chart(layout(fig, "Alcance e interacciones mensuales de Instagram"), width="stretch")
        cols = st.columns(4)
        seg = D["seguidores_ig"].sort_values("fecha")
        cols[0].metric("Seguidores a 10 dic", f"{seg['seguidores'].iloc[-1]:,.0f}".replace(",", "."), f"{seg['seguidores'].iloc[-1] - seg['seguidores'].iloc[0]:+d} desde el 31 dic 2025")
        for col, (campo, t) in zip(cols[1:], (("visualizaciones", "Visualizaciones"), ("visitas", "Visitas al perfil"), ("clics_enlace", "Clics en el enlace"))):
            s = serie("IG", campo)
            col.metric(f"{t} · {nombre_mes(ultimo)}", f"{s.iloc[-1]:,.0f}".replace(",", "."), f"máx. del año: {s.max():,.0f} ({nombre_mes(s.idxmax())})".replace(",", "."), delta_color="off")
        leerlo("las cuentas alcanzadas son personas distintas dentro de cada mes y no se suman entre meses. Meta no da las bajas de Instagram.")

    with st.expander("Facebook · detalle"):
        s = serie("FB", "alcance_mes")
        sin = [pubs.get(m, 0) == 0 or False for m in s.index]
        fbp = muro[muro["red_medida"] == "FB"].groupby("mes").size()
        sin = [m not in fbp.index for m in s.index]
        top = muro[muro["red_medida"] == "FB"].groupby("mes")["espectadores"].max()
        fig = go.Figure()
        fig.add_bar(x=[nombre_mes(m) for m in s.index], y=s.values, marker_color=[FB_L if x else FB for x in sin],
                    name="Espectadores del mes", text=[f"{v:,.0f}".replace(",", ".") for v in s.values], textposition="outside")
        fig.add_scatter(x=[nombre_mes(m) for m in top.index], y=top.values, mode="markers", name="Publicación más vista",
                        marker=dict(color=NAVY, size=9, line=dict(color="white", width=1)))
        st.plotly_chart(layout(fig, "¿De qué depende el alcance de Facebook?", 440), width="stretch")
        st.caption("Azul claro: meses sin publicaciones propias en el muro de Facebook según el contenido leído.")
        leerlo("los espectadores de una publicación cuentan toda su vida y pueden seguir sumando después de su mes; "
               "por eso en abril la más vista supera al total mensual. Mayo y julio son cifras que Meta muestra redondeadas.")



def ritmo():
    st.title("Ritmo de publicación")
    f = dia.copy()
    fig = go.Figure()
    fig.add_bar(x=f["fecha"], y=f["ig_visualizaciones"], name="Instagram", marker_color=IG)
    fig.add_bar(x=f["fecha"], y=f["fb_visualizaciones"], name="Facebook", marker_color=FB)
    fig.update_layout(barmode="stack", bargap=0)
    for aut, color, n in (("Propia", NAVY, "Publicación propia en el muro"), ("Colaboración", "#E2A63A", "Colaboración en el muro")):
        p = muro[muro["autoria"] == aut].drop_duplicates("fecha")
        fig.add_scatter(x=p["fecha"], y=[-0.03 * f[["ig_visualizaciones", "fb_visualizaciones"]].sum(axis=1).max()] * len(p),
                        mode="markers", name=n, marker=dict(symbol="triangle-up", size=9, color=color))
    st.plotly_chart(layout(fig, "¿Qué días llegamos a más gente?", 460), width="stretch")
    tot = (f["ig_visualizaciones"] + f["fb_visualizaciones"])
    dias_pub = set(muro["fecha"]) | {x + pd.Timedelta(days=1) for x in muro["fecha"]}
    es_pub = f["fecha"].isin(dias_pub)
    c1, c2, c3 = st.columns(3)
    c1.metric("Días con publicación (o el siguiente)", f"{es_pub.sum()} ({es_pub.mean():.0%} del año)")
    c2.metric("Parte de las visualizaciones", f"{tot[es_pub].sum() / tot.sum():.0%}")
    c3.metric("Mediana diaria: con / sin publicación", f"{tot[es_pub].median():,.0f} / {tot[~es_pub].median():,.0f}".replace(",", "."))
    top20 = f.assign(t=tot).nlargest(20, "t")
    st.caption(f"De los 20 días con más visualizaciones, {top20['fecha'].isin(dias_pub).sum()} coinciden con una publicación en el muro (o el día siguiente).")

    mesf = st.multiselect("Meses", list(pubs.index), default=list(pubs.index), format_func=nombre_mes)
    pr = muro.groupby(["mes", "autoria"]).size().unstack(fill_value=0).reindex(pubs.index, fill_value=0)
    ia = serie("IG", "interacciones")
    fig = go.Figure()
    xs = [nombre_mes(m) for m in mesf]
    fig.add_bar(x=xs, y=[pr.loc[m].get("Propia", 0) for m in mesf], name="Propias", marker_color=IG)
    fig.add_bar(x=xs, y=[pr.loc[m].get("Colaboración", 0) for m in mesf], name="En colaboración", marker_color=IG_L)
    fig.add_scatter(x=xs, y=[ia[m] for m in mesf], name="Interacciones IG", yaxis="y2",
                    line=dict(color=GREY, width=2), mode="lines+markers")
    fig.update_layout(barmode="stack", yaxis2=dict(overlaying="y", side="right", showgrid=False))
    st.plotly_chart(layout(fig, "¿Cuánto publicamos y cómo respondió Instagram?"), width="stretch")
    rho = pd.Series(pubs.values).corr(pd.Series(ia.values), method="spearman")
    rho_txt = f"{rho:.2f}".replace(".", ",")
    st.markdown(f"Correlación de rangos entre publicaciones en el muro e interacciones de Instagram: **{rho_txt}** en {len(pubs)} meses. "
                "Es una asociación: no demuestra por sí sola que publicar más genere más interacciones.")

    h = cont[cont["lugar"] == "Historia"]["visualizaciones"].dropna()
    pi = muro[(muro["autoria"] == "Propia") & (muro["red_medida"] == "IG")]["visualizaciones"].dropna()
    ci = muro[(muro["autoria"] != "Propia") & (muro["red_medida"] == "IG")]["visualizaciones"].dropna()
    filas = [("Historias", h), ("Muro (todas)", muro["visualizaciones"].dropna()),
             ("Muro · propias, medidas en IG", pi), ("Muro · colaboraciones, medidas en IG", ci)]
    fig = go.Figure(go.Bar(
        y=[f"{n} ({len(s)} piezas)" for n, s in filas][::-1], x=[s.median() for _, s in filas][::-1],
        orientation="h", marker_color=["#A9D6BF", IG, "#5F7389", "#C3CAD3"],
        text=[f"{s.median():,.0f}".replace(",", ".") for _, s in filas][::-1], textposition="outside"))
    st.plotly_chart(layout(fig, "¿Cuánto rinde una pieza típica de cada tipo?", 300), width="stretch")
    st.caption("Mediana de visualizaciones por pieza, de febrero a noviembre de 2026.")



def contenido_vista():
    st.title("Contenido que mejor funcionó")
    c1, c2 = st.columns(2)
    met = c1.selectbox("Métrica del ranking", ["visualizaciones", "interacciones", "seguidores"], format_func=str.capitalize)
    aut = c2.multiselect("Autoría", ["Propia", "Colaboración"], default=["Propia", "Colaboración"])
    m = muro[muro["autoria"].isin(aut)].dropna(subset=[met]).nlargest(10, met).iloc[::-1]
    etiqueta = m["cruzada"].map({"sí": "IG+FB"}).fillna(m["red_medida"])
    fig = go.Figure(go.Bar(
        y=[f"{d:%d %b} · {t[:48]}" for d, t in zip(m["fecha"], m["titulo"])], x=m[met], orientation="h",
        marker_color=[IG if a == "Propia" else IG_L for a in m["autoria"]],
        text=[f"{v:,.0f} · {e}".replace(",", ".") for v, e in zip(m[met], etiqueta)], textposition="outside"))
    st.plotly_chart(layout(fig, f"Top 10 publicaciones del muro por {met}", 480), width="stretch")
    leerlo("en las publicaciones compartidas en Instagram y Facebook, las visualizaciones y las interacciones suman las dos redes. "
           "Verde oscuro: propia. Verde claro: colaboración.")

    st.subheader("Publicar en las dos redes a la vez")
    cr = cruz.sort_values("fecha")
    et = cr["fecha"].dt.strftime("%d/%m")
    fig = go.Figure()
    fig.add_bar(y=et, x=cr["vis_ig"], name="Instagram", marker_color=IG, orientation="h")
    fig.add_bar(y=et, x=cr["vis_fb"], name="Facebook", marker_color=FB, orientation="h")
    fig.update_yaxes(autorange="reversed", type="category")
    fig.update_layout(barmode="group")
    st.plotly_chart(layout(fig, "Visualizaciones de las 17 publicaciones compartidas, por red", 560), width="stretch")
    fig = go.Figure()
    fig.add_bar(y=et, x=cr["int_ig"], name="Instagram", marker_color=IG, orientation="h")
    fig.add_bar(y=et, x=cr["int_fb"], name="Facebook", marker_color=FB, orientation="h")
    fig.update_yaxes(autorange="reversed", type="category")
    fig.update_layout(barmode="group")
    st.plotly_chart(layout(fig, "Interacciones de las 17 publicaciones compartidas, por red", 560), width="stretch")
    tv, ti = cr[["vis_fb", "vis_ig"]].sum(), cr[["int_fb", "int_ig"]].sum()
    a, b, c = st.columns(3)
    a.metric("Visualizaciones", f"IG {tv.vis_ig / tv.sum():.0%} · FB {tv.vis_fb / tv.sum():.0%}")
    b.metric("Interacciones", f"IG {ti.int_ig / ti.sum():.0%} · FB {ti.int_fb / ti.sum():.0%}")
    c.metric("IG por delante en visualizaciones / interacciones", f"{(cr.vis_ig > cr.vis_fb).sum()} / {(cr.int_ig > cr.int_fb).sum()} de {len(cr)}")
    st.markdown("<div class='nota'>Son 17 casos con temas distintos y Meta no permite saber si una misma persona vio la publicación en las dos redes. "
                "Por eso no cabe decir que compartir en ambas rinda más o menos; sí se puede decir qué aporta cada red.</div>", unsafe_allow_html=True)



def audiencia_vista():
    st.title("Audiencia")
    a = D["audiencia"]
    seg = a[a["dimension"] == "Seguidores totales"].set_index("red")["valor"]
    c1, c2 = st.columns(2)
    c1.metric("Seguidores Instagram", f"{seg['IG']:,.0f}".replace(",", "."))
    c2.metric("Seguidores Facebook", f"{seg['FB']:,.0f}".replace(",", "."))
    ed = a[a["dimension"] == "Edad"]
    fig = go.Figure()
    for red, color, n in (("IG", IG, "Instagram"), ("FB", FB, "Facebook")):
        e = ed[ed["red"] == red]
        fig.add_bar(x=e["categoria"], y=e["valor"], name=n, marker_color=color, text=e["valor"].round(0).astype(int), textposition="outside")
    fig.update_layout(barmode="group")
    st.plotly_chart(layout(fig, "Edad de los seguidores (%)"), width="stretch")
    left, right = st.columns(2)
    ci = a[(a["dimension"] == "Ciudad")]
    with left:
        fig = go.Figure()
        for red, color, n in (("IG", IG, "Instagram"), ("FB", FB, "Facebook")):
            x = ci[ci["red"] == red].sort_values("valor")
            fig.add_bar(y=x["categoria"], x=x["valor"], name=n, marker_color=color, orientation="h")
        fig.update_layout(barmode="group")
        st.plotly_chart(layout(fig, "Ubicación de los seguidores (%)", 420), width="stretch")
    with right:
        sx = a[a["dimension"] == "Sexo"]
        fig = go.Figure()
        for red, color, n in (("IG", IG, "Instagram"), ("FB", FB, "Facebook")):
            x = sx[sx["red"] == red]
            fig.add_bar(x=x["categoria"], y=x["valor"], name=n, marker_color=color)
        fig.update_layout(barmode="group")
        st.plotly_chart(layout(fig, "Sexo de los seguidores (%)", 420), width="stretch")
    leerlo("la ubicación es la que Meta atribuye a cada cuenta. Es la audiencia de hoy: Meta no permite verla a 30 de noviembre.")
    sf = D["seguidores_fb"]
    fig = go.Figure()
    fig.add_bar(x=[nombre_mes(m) for m in sf["mes"]], y=sf["fb_altas"], name="Altas", marker_color=UP)
    fig.add_bar(x=[nombre_mes(m) for m in sf["mes"]], y=-sf["fb_bajas"], name="Bajas", marker_color=DOWN)
    fig.update_layout(barmode="relative")
    st.plotly_chart(layout(fig, "Facebook: altas y bajas de seguidores por mes"), width="stretch")
    si = D["seguidores_ig"].sort_values("fecha")
    st.markdown(f"**Facebook** ganó {sf['fb_altas'].sum()} seguidores y perdió {sf['fb_bajas'].sum()} entre enero y noviembre: **{sf['fb_netos'].sum():+d}** netos. "
                f"**Instagram** pasó de {si['seguidores'].iloc[0]} (31 dic 2025, informe de BIOK) a {si['seguidores'].iloc[-1]} hoy: "
                f"**{si['seguidores'].iloc[-1] - si['seguidores'].iloc[0]:+d}**. Meta no da las bajas de Instagram.")


pg = st.navigation([
    st.Page(estado_mes, title="Estado del mes", url_path="estado", default=True),
    st.Page(tendencia, title="Tendencia", url_path="tendencia"),
    st.Page(ritmo, title="Ritmo", url_path="ritmo"),
    st.Page(contenido_vista, title="Contenido", url_path="contenido"),
    st.Page(audiencia_vista, title="Audiencia", url_path="audiencia"),
], position="top")
pg.run()
st.caption("Fuente: Meta Business Suite, solo lectura. Datos hasta el 30 de noviembre de 2026 (audiencia a 10 de diciembre).")
