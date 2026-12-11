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
from estilo import tema
from estilo.componentes import ICONOS, banner, rotulo, titulo_pagina, panel, reiniciar, delta_txt, fmt_n, leerlo, tile, titular_vista
from estilo.graficos import barras, grafico_barras, grafico_kpi, grafico_serie, layout, nombre_mes
from estilo.tema import AMBAR, DOWN, FB, FB_CLARO, FB_L, GREY, IG, IG_CLARO, IG_L, MESES, MESES_L, NAVY, UP

st.set_page_config(page_title="Redes PNV Muskiz", layout="wide")
tema.aplicar()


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
PERIODO = f"{MESES[int(max(mens['mes'])[-2:]) - 1].capitalize()} 2026"
muro = cont[cont["lugar"] == "Muro"]
pubs = muro.groupby("mes").size().reindex(sorted(mens["mes"].unique()), fill_value=0)
ultimo = sorted(mens["mes"].unique())[-1]
anterior = sorted(mens["mes"].unique())[-2]


def serie(red, col):
    s = mens[mens["red"] == red].set_index("mes")[col]
    return s.sort_index()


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


def kpi(titulo, s, color, mes, ayuda, tono="claro"):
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
    with panel(tono=tono):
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


PAGES = {}


def inicio():
    meses = sorted(mens["mes"].unique())
    mes, prev_m = meses[-1], meses[-2]
    ig_r, fb_r = serie("IG", "alcance_mes"), serie("FB", "alcance_mes")
    ig_i, fb_i = serie("IG", "interacciones"), serie("FB", "interacciones")
    a = D["audiencia"]
    seg = a[a["dimension"] == "Seguidores totales"].set_index("red")["valor"]
    si, sf = D["seguidores_ig"].sort_values("fecha"), D["seguidores_fb"]
    pm = nombre_mes(prev_m).lower()
    banner(PERIODO)
    cols = st.columns(4)
    tiles = [
        tile("Instagram · alcance", "ig", fmt_n(ig_r[mes]), delta_txt(ig_r[mes], ig_r[prev_m], pm), "ojo", IG),
        tile("Facebook · alcance", "fb", fmt_n(fb_r[mes]), delta_txt(fb_r[mes], fb_r[prev_m], pm), "ojo", FB),
        tile("Seguidores Instagram", "ig", fmt_n(seg["IG"]), f"<span class='pill up'>▲ {si['seguidores'].iloc[-1] - si['seguidores'].iloc[0]:+d} en lo que va de año</span>", "usuarios", IG),
        tile("Seguidores Facebook", "fb", fmt_n(seg["FB"]), f"<span class='pill up'>▲ {sf['fb_netos'].sum():+d} en lo que va de año</span>", "usuarios", FB),
    ]
    for c, t in zip(cols, tiles):
        c.markdown(t, unsafe_allow_html=True)
    st.write("")
    with panel(tono="narr"):
        st.markdown("<div class='tarjeta-nav'>El mes en una frase<small>Se calcula con los datos de cada mes</small></div>", unsafe_allow_html=True)
        titular_vista(f"<b class='ig'>Instagram</b>: {fmt_n(ig_r[mes])} cuentas alcanzadas, {frase_posicion(ig_r, mes)}.<br>"
                      f"<b class='fb'>Facebook</b>: {fmt_n(fb_r[mes])} espectadores, {frase_posicion(fb_r, mes)}.")
    st.subheader("Alcance mes a mes")
    c1, c2 = st.columns(2)
    for c_, s_, col_, claro_, tit_, k_ in ((c1, ig_r, IG, IG_CLARO, "Instagram · cuentas alcanzadas", "i_ig"),
                                           (c2, fb_r, FB, FB_CLARO, "Facebook · espectadores", "i_fb")):
        with c_:
            with panel():
                rotulo(tit_, col_, "instagram" if col_ == IG else "usuarios")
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
        with panel(c):
            st.markdown(f"<div class='tarjeta-nav'>{tit}<small>{preg}</small></div>", unsafe_allow_html=True)
            if clave in PAGES:
                st.page_link(PAGES[clave], label="Abrir →")


def estado_mes():
    meses = sorted(mens["mes"].unique())
    banner(PERIODO)
    c1, c2, _ = st.columns([1, 1.4, 2])
    mes = c1.selectbox("Mes", meses[::-1], format_func=lambda m: f"{nombre_mes(m)} 2026", label_visibility="collapsed")
    red = c2.segmented_control("Red", ["Ambas", "Instagram", "Facebook"], default="Ambas", label_visibility="collapsed") or "Ambas"
    titulo_pagina(f"Estado del mes · {nombre_mes(mes)} 2026")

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
            kpi("Instagram · cuentas alcanzadas", ig_r, IG, mes, ayuda_ig, tono="ig")
            kpi("Instagram · interacciones", ig_i, IG, mes, "Interacciones en Instagram durante el mes.", tono="ig")
        with b:
            kpi("Facebook · espectadores", fb_r, FB, mes, ayuda_fb, tono="fb")
            kpi("Facebook · interacciones", fb_i, FB, mes, "Interacciones en Facebook durante el mes.", tono="fb")
    else:
        a, b = st.columns(2)
        r, i, col, ay = (ig_r, ig_i, IG, ayuda_ig) if red == "Instagram" else (fb_r, fb_i, FB, ayuda_fb)
        with a: kpi(f"{red} · {'cuentas alcanzadas' if red == 'Instagram' else 'espectadores'}", r, col, mes, ay, tono="ig" if red == "Instagram" else "fb")
        with b: kpi(f"{red} · interacciones", i, col, mes, f"Interacciones en {red} durante el mes.", tono="ig" if red == "Instagram" else "fb")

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


def tendencia():
    banner(PERIODO)
    titulo_pagina("Tendencia del año")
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
                with panel():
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
    banner(PERIODO)
    titulo_pagina("Ritmo de publicación")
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
    with panel():
        rotulo("Visualizaciones por día", NAVY)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption("Rombo ámbar: día en que se publicó en el muro. Los rótulos nombran la publicación de los cuatro días con más visualizaciones.")

    c1, c2 = st.columns(2)
    with c1:
        with panel():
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
        with panel():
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
            with panel():
                rotulo(tit, col if col != "#E2A63A" else "#B7801A")
                st.plotly_chart(grafico_barras(sr, col, claro, 320, resaltar=ultimo), width="stretch",
                                config={"displayModeBar": False}, key=k)
    rho = xs.corr(ia, method="spearman")
    leerlo(f"los meses con más publicaciones tienden a tener más reacciones en Instagram (correlación de rangos {f'{rho:.2f}'.replace('.', ',')}, "
           f"con solo {len(ia)} meses). Es una asociación: no demuestra que publicar más las genere.")


PLURAL = {"Foto": "Fotos", "Reel": "Reels", "Multimedia": "Publicaciones multimedia", "Secuencia": "Secuencias", "Historia": "Historias"}
RED_N = {"IG": "Instagram", "FB": "Facebook"}


def contenido_vista():
    banner(PERIODO)
    titulo_pagina("Qué contenido funciona")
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
    with panel(c1):
        colores = [IG if x.endswith("Instagram") else FB for x in g.index]
        etiquetas = [f"{x}  ({int(c)})" for x, c in zip(g.index, g["count"])]
        st.plotly_chart(barras(etiquetas, g["median"].values, colores, [fmt_n(v) for v in g["median"]],
                               f"{unidad.capitalize()} de una publicación habitual, por formato", 330), width="stretch", config={"displayModeBar": False})
        st.caption("Entre paréntesis, el número de publicaciones. Verde: Instagram. Azul: Facebook. «Habitual» es el valor central: la mitad consigue más y la otra mitad menos."
                   + (" Las reacciones de Instagram suman me gusta, comentarios, compartidos, guardados y respuestas a historias." if col == "interacciones" else ""))
    with panel(c2):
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
    with panel():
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
    banner(PERIODO)
    titulo_pagina("Audiencia")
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
    with panel(k[0], "ig"):
        st.metric("Seguidores en Instagram", fmt_n(seg["IG"]), f"{si['seguidores'].iloc[-1] - si['seguidores'].iloc[0]:+d} en lo que va de año")
    with panel(k[1], "fb"):
        st.metric("Seguidores en Facebook", fmt_n(seg["FB"]), f"{sf['fb_netos'].sum():+d} en lo que va de año")
    k[2].metric("Edad más habitual: 45 a 64 años", f"{tot_mid['IG']:.0f} % · {tot_mid['FB']:.0f} %", "Instagram · Facebook", delta_arrow="off", delta_color="off", border=True)
    k[3].metric("Ciudad nº 1 en Instagram", top1['IG']['categoria'], f"{top1['IG']['valor']:.0f} % · en Facebook: {top1['FB']['categoria']} ({top1['FB']['valor']:.0f} %)", delta_arrow="off", delta_color="off", border=True)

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
    with panel(cl):
        st.markdown(f"**Ciudades con más seguidores · {red_mapa}**")
        t = todas[["categoria", "valor"]].rename(columns={"categoria": "Ciudad", "valor": "Seguidores"})
        st.dataframe(t, hide_index=True, width="stretch", height=38 + 35 * len(t),
                     column_config={"Seguidores": st.column_config.ProgressColumn("% de seguidores", format="%.1f %%", min_value=0, max_value=float(t["Seguidores"].max()))})
        st.caption("Meta solo da las ciudades principales.")
    with panel(cm):
        st.markdown(f"**Mapa de seguidores · {red_mapa}**")
        # Encuadre automático: centra y acerca el mapa a las ciudades con datos.
        import math
        alto_m = max(430, 38 + 35 * len(todas))
        la0, la1, lo0, lo1 = m["lat"].min(), m["lat"].max(), m["lon"].min(), m["lon"].max()
        centro_m = {"lat": (la0 + la1) / 2, "lon": (lo0 + lo1) / 2}
        d_lon = max(lo1 - lo0, 0.05) * 1.3
        d_lat = max(la1 - la0, 0.05) * 1.3 / math.cos(math.radians(centro_m["lat"]))
        zoom_m = min(math.log2(620 * 360 / (512 * d_lon)), math.log2(alto_m * 360 / (512 * d_lat)), 11.5)
        fig = px.scatter_map(m, lat="lat", lon="lon", size="valor", color="valor", text="etiqueta", hover_name="categoria",
                             hover_data={"lat": False, "lon": False, "valor": ":.1f", "etiqueta": False},
                             color_continuous_scale=[claro, color], size_max=34, zoom=zoom_m, center=centro_m,
                             map_style="white-bg" if os.environ.get("SIN_MAPA_BASE") else "carto-positron", height=alto_m)
        fig.update_traces(marker=dict(opacity=0.82), textposition="top center", textfont=dict(size=13, color=NAVY))
        fig.update_layout(coloraxis_showscale=False, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False, "scrollZoom": True})
        st.caption("Tamaño y color de cada círculo: porcentaje de seguidores de la red en esa ciudad."
                   + (" Fuera del mapa: " + ", ".join(f"{c} ({v:.0f} %)" for c, v in zip(fuera["categoria"], fuera["valor"])) + "." if len(fuera) else ""))

    # Fila 3 · edad, sexo y crecimiento
    c1, c2, c3 = st.columns([4, 3, 4])
    with panel(c1):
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
    with panel(c2):
        st.markdown("**Hombres y mujeres**")
        sx = a[a["dimension"] == "Sexo"]
        sh = sx[sx["categoria"] == "Hombres"].set_index("red")["valor"]
        sm = sx[sx["categoria"] == "Mujeres"].set_index("red")["valor"]
        fig = go.Figure()
        for r, col in (("IG", IG), ("FB", FB)):
            fig.add_trace(go.Pie(values=[sm[r], sh[r]], labels=["Mujeres", "Hombres"], hole=0.62, sort=False, direction="clockwise",
                                 marker=dict(colors=[col, "#D5DCE6"]), textinfo="none", hoverinfo="skip", showlegend=False,
                                 domain=dict(x=[0, 0.48] if r == "IG" else [0.52, 1], y=[0.05, 1]),
                                 title=dict(text=f"<b>{sm[r]:.0f} %</b><br>mujeres<br><span style='font-size:12px'>{RED_N[r]}</span>", font=dict(size=15, color=NAVY), position="middle center")))
        fig.update_layout(height=330, margin=dict(l=0, r=0, t=10, b=30), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption(f"Hay más hombres: {sh['IG']:.0f} % en Instagram y {sh['FB']:.0f} % en Facebook.")
    with panel(c3):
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
reiniciar()
pg.run()
st.caption("Fuente: Meta Business Suite, solo lectura. Resúmenes mensuales hasta el 30 de noviembre de 2026; actividad diaria y contenido hasta el 10 de diciembre (día parcial); audiencia a 10 de diciembre.")
