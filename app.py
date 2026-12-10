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
    h1, h2, h3 {{ color: {NAVY}; }}
    div[data-testid="stMetric"] {{ background:#F4F6F9; border-top:4px solid {NAVY};
        border-radius:6px; padding:12px 14px; }}
    .nota {{ background:#F4F6F9; border-left:4px solid #E2A63A; padding:8px 12px;
        font-size:0.9rem; border-radius:4px; }}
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


st.sidebar.title("Redes sociales\nEAJ-PNV Muskiz")
pagina = st.sidebar.radio(
    "Página",
    ["1. Resumen", "2. Evolución", "3. Actividad", "4. Instagram", "5. Facebook",
     "6. Contenido", "7. Audiencia"],
)
st.sidebar.caption("Fuente: Meta Business Suite, solo lectura. Datos hasta el 10 de diciembre de 2026.")

# ───────────────────────── 1. Resumen
if pagina.startswith("1"):
    st.title(f"Resumen · {nombre_mes(ultimo)} 2026")
    st.caption("Cada tarjeta compara con el mes anterior y con el mes típico (mediana de enero a noviembre).")
    cols = st.columns(3)
    with cols[0]: tarjeta("Instagram · cuentas alcanzadas", serie("IG", "alcance_mes"), IG)
    with cols[1]: tarjeta("Instagram · interacciones", serie("IG", "interacciones"), IG)
    with cols[2]: tarjeta("Instagram · seguidores nuevos", serie("IG", "seguidores_nuevos"), IG)
    cols = st.columns(3)
    with cols[0]: tarjeta("Facebook · espectadores", serie("FB", "alcance_mes"), FB)
    with cols[1]: tarjeta("Facebook · interacciones", serie("FB", "interacciones"), FB)
    with cols[2]: tarjeta("IG + FB · publicaciones en el muro", pubs.astype(float), GREY)
    fig = go.Figure()
    for red, color, n in (("IG", IG, "Instagram"), ("FB", FB, "Facebook")):
        s = serie(red, "alcance_mes")
        fig.add_scatter(x=[nombre_mes(m) for m in s.index], y=s.values, name=n,
                        line=dict(color=color, width=3), mode="lines+markers")
    st.plotly_chart(layout(fig, "¿A cuántas personas llegamos cada mes?"), width="stretch")
    leerlo("cuentas alcanzadas (Instagram) y espectadores (Facebook) son personas distintas en el mes. "
           "No se suman entre meses ni entre redes. Mayo y julio de Facebook son cifras que Meta muestra redondeadas.")

# ───────────────────────── 2. Evolución
elif pagina.startswith("2"):
    st.title("Evolución del año")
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

# ───────────────────────── 3. Actividad
elif pagina.startswith("3"):
    st.title("Actividad y respuesta")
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

# ───────────────────────── 4. Instagram
elif pagina.startswith("4"):
    st.title("Instagram")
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

# ───────────────────────── 5. Facebook
elif pagina.startswith("5"):
    st.title("Facebook")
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

# ───────────────────────── 6. Contenido
elif pagina.startswith("6"):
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

# ───────────────────────── 7. Audiencia
else:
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
