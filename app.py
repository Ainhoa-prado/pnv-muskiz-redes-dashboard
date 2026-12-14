"""Dashboard de redes sociales · EAJ-PNV Muskiz (Instagram y Facebook).

Lee la fuente única (fuente_unica/csv) a través de nucleo/datos.py; los gráficos salen de
nucleo/figuras.py, que también usa el informe PDF (informe/generar.py). Cada mes basta con sustituir los ficheros
por los nuevos (mismas columnas) y volver a desplegar o recargar la página.
Ninguna métrica sale de fuera de esos ficheros.
"""
import os

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Streamlit no recarga los módulos propios ya importados cuando se actualiza el repositorio: sin esto, un app.py
# nuevo puede convivir con un nucleo/datos.py o un estilo/tema.py antiguos y fallar al importar o verse a medias.
import importlib
import sys
for _mod in ("nucleo.datos", "nucleo.figuras", "estilo.tema", "estilo.graficos", "estilo.componentes"):
    if _mod in sys.modules:
        importlib.reload(sys.modules[_mod])

from estilo import tema
from estilo.componentes import banner, rotulo, titulo_pagina, panel, reiniciar, delta_txt, fmt_n, leerlo, tile, titular_vista
from estilo.graficos import grafico_barras, grafico_kpi, nombre_mes
from estilo.tema import AMBAR, DOWN, FB, FB_CLARO, FB_L, GREY, IG, IG_CLARO, IG_L, NAVY, UP
from nucleo import figuras as FIG
from nucleo.datos import RED_N, Modelo, cargar, frase_posicion, indicadores_publicacion

st.set_page_config(page_title="Redes PNV Muskiz", layout="wide")
tema.aplicar()


@st.cache_data
def _datos():
    return cargar()


M = Modelo(_datos())
D, mens, dia, cont, cruz = M.D, M.mens, M.dia, M.cont, M.cruz
muro, pubs, ultimo, anterior, PERIODO = M.muro, M.pubs, M.ultimo, M.anterior, M.periodo
serie = M.serie
SIN_BARRA = {"displayModeBar": False}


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
    sg = M.seguidores()
    pm = nombre_mes(prev_m).lower()

    def pill(n, txt):
        cls, fl = ("up", "▲") if n > 0 else ("down", "▼") if n < 0 else ("neu", "•")
        return f"<span class='pill {cls}'>{fl} {n:+d}</span> <span style='font-size:.78rem'>{txt}</span>"
    banner(PERIODO)
    cols = st.columns(4)
    tiles = [
        tile("Instagram · alcance", "ig", fmt_n(ig_r[mes]), delta_txt(ig_r[mes], ig_r[prev_m], pm), "ojo", IG),
        tile("Facebook · alcance", "fb", fmt_n(fb_r[mes]), delta_txt(fb_r[mes], fb_r[prev_m], pm), "ojo", FB),
        tile("Seguidores Instagram", "ig", fmt_n(sg["ig"]), pill(sg["ig_dif"], "desde dic. 2025"), "usuarios", IG),
        tile("Seguidores Facebook", "fb", fmt_n(sg["fb"]), pill(sg["fb_netos"], "netos ene–nov"), "usuarios", FB),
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
        x.metric("Instagram · seguidores nuevos", fmt_n(sn[mes]), f"mes anterior: {fmt_n(sn.shift(1)[mes])}" if mes != meses[0] else None, delta_color="off", delta_arrow="off", border=True)
        sf = D["seguidores_fb"].set_index("mes")
        y.metric("Facebook · altas / bajas", f"{sf.loc[mes, 'fb_altas']} / {sf.loc[mes, 'fb_bajas']}", f"netos {sf.loc[mes, 'fb_netos']:+d}", delta_color="off", delta_arrow="off", border=True)
        por_sem = pubs.get(mes, 0) / (pd.Period(mes).days_in_month / 7)
        z.metric("Publicaciones en el muro", int(pubs.get(mes, 0)), f"{por_sem:.1f} por semana · meta propuesta: 1 propia y más historias".replace(".", ","),
                 delta_color="off", delta_arrow="off", border=True)
    st.subheader("Visualizaciones, visitas y clics")
    with st.container():
        rows = []
        for r_, n_ in (("IG", "Instagram"), ("FB", "Facebook")):
            m_ = mens[(mens["red"] == r_) & (mens["mes"] == mes)].iloc[0]
            rows.append({"Red": n_, "Visualizaciones": m_["visualizaciones"], "Visitas al perfil": m_["visitas"], "Clics en el enlace": m_["clics_enlace"]})
        st.dataframe(pd.DataFrame(rows).set_index("Red"), width="stretch")
    with st.expander("Alcance medio y engagement por publicación"):
        b = indicadores_publicacion(M, mes)
        filas = []
        for r_, n_ in (("IG", "Instagram"), ("FB", "Facebook")):
            x_ = b[r_]
            filas.append({"Red": n_, "Publicaciones en el muro": x_["publicaciones"],
                          "Por semana": f"{x_['por_semana']:.1f}".replace(".", ","),
                          "Alcance medio por publicación": fmt_n(x_["alcance_medio"]) if x_["alcance_medio"] is not None else "—",
                          "Interacciones de las publicaciones": fmt_n(x_["interacciones"]),
                          "Engagement": f"{x_['engagement'] * 100:.1f} %".replace(".", ",") if x_["engagement"] is not None else "—"})
        st.dataframe(pd.DataFrame(filas).set_index("Red"), width="stretch")
        st.caption("Engagement: interacciones de las publicaciones ÷ suma de su alcance. Solo cuentan las publicaciones "
                   "con alcance en la exportación (las colaboraciones de otras cuentas no lo traen). En Facebook, el alcance es «espectadores». "
                   "Con 1 o 2 publicaciones al mes, estas cifras varían mucho: úsense como referencia, no como objetivo.")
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
        "Interacciones": [(serie("IG", "interacciones"), "Instagram · interacciones", IG, IG_CLARO, False),
                       (serie("FB", "interacciones"), "Facebook · interacciones", FB, FB_CLARO, False)],
        "Seguidores": [(serie("IG", "seguidores_nuevos"), "Instagram · seguidores nuevos", IG, IG_CLARO, False),
                       (fb_net, "Facebook · seguidores netos (altas menos bajas)", FB, FB_CLARO, True)],
    }
    t1, t2, t3, t4 = st.tabs(["Alcance", "Interacciones", "Seguidores", "Otros indicadores"])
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
        dibujar(pares["Interacciones"], "rea")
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


def ritmo():
    banner(PERIODO)
    titulo_pagina("Ritmo de publicación")
    r = M.ritmo()
    st.caption(f"¿Se nota publicar en las visualizaciones? Días completos del {r['desde']:%d/%m} al {r['hasta']:%d/%m/%Y} "
               "(el 10 de diciembre se excluye de los cálculos porque es un día parcial).")
    titular_vista(f"Los días con publicación en el muro (o el siguiente) son el <b>{r['parte_dias']:.0%}</b> del año, "
                  f"pero reúnen el <b>{r['parte_vis']:.0%}</b> de las visualizaciones.".replace("%", " %"))
    with panel():
        rotulo("Visualizaciones por semana", NAVY)
        st.plotly_chart(FIG.ritmo_semanal(M, r), width="stretch", config=SIN_BARRA)
        st.caption("Cada barra es una semana, de lunes a domingo (la primera y la última están incompletas). Punto ámbar: día en que se publicó en el muro. Los números marcan las cuatro semanas con más visualizaciones: pasa el ratón por encima para ver la publicación más vista de cada una y el total de la semana.")
    c1, c2 = st.columns(2)
    with c1:
        with panel():
            rotulo("Un día con publicación frente a uno sin ella", NAVY)
            st.plotly_chart(FIG.con_sin_publicacion(M, r), width="stretch", config=SIN_BARRA)
            st.caption("Visualizaciones de un día típico (mediana de los días de cada tipo).")
    with c2:
        with panel():
            rotulo("Los 20 días con más visualizaciones", NAVY)
            st.plotly_chart(FIG.top20_dias(M, r), width="stretch", config=SIN_BARRA)
            st.caption("De los 20 mejores días, cuántos coinciden con una publicación en el muro.")

    st.subheader("¿Más publicaciones, más interacciones?")
    c3, c4 = st.columns(2)
    with c3:
        with panel():
            rotulo("Publicaciones en el muro, por mes", "#B7801A")
            st.plotly_chart(FIG.pubs_mensuales(M, r), width="stretch", config=SIN_BARRA, key="r_pub")
    with c4:
        with panel():
            rotulo("Interacciones en Instagram, por mes", IG)
            st.plotly_chart(FIG.serie_mensual(M, "IG", "interacciones", 320), width="stretch", config=SIN_BARRA, key="r_int")
    rho = f"{r['rho']:.2f}".replace(".", ",")
    leerlo(f"los meses con más publicaciones tienden a tener más interacciones en Instagram (correlación de rangos {rho}, "
           f"con solo {len(r['int_ig'])} meses). Es una asociación: no demuestra que publicar más las genere.")


def contenido_vista():
    banner(PERIODO)
    titulo_pagina("Qué contenido funciona")
    st.caption(f"Publicaciones de enero a {nombre_mes(ultimo).lower()} de 2026. Las compartidas en Instagram y Facebook "
               "se cuentan una vez como publicación, pero en la comparación por formato cada red aporta solo sus propias cifras.")
    per = cont[cont["mes"] <= ultimo]
    muro_p = per[per["lugar"] == "Muro"]
    hist = per[per["lugar"] == "Historia"]
    c = M.cruzadas()

    modo = st.segmented_control("Ver", ["Llegan a más gente", "Generan más interacciones"], default="Llegan a más gente", label_visibility="collapsed") or "Llegan a más gente"
    col = "visualizaciones" if modo.startswith("Llegan") else "interacciones"
    g, ok = M.formatos(col)

    # Fila 1 · cuatro cifras
    k = st.columns(4)
    k[0].metric("Publicaciones analizadas", fmt_n(len(per)), f"{len(muro_p)} en el muro · {len(hist)} historias", delta_arrow="off", delta_color="off", border=True)
    k[1].metric(f"Mejor formato en {col}", fmt_n(ok.iloc[0]["median"]), f"{ok.index[0]} (mediana)", delta_arrow="off", delta_color="off", border=True)
    k[2].metric("Historias de Instagram", f"{len(hist) / len(per):.0%}".replace("%", " %"), f"{len(hist)} de {len(per)} publicaciones", delta_arrow="off", delta_color="off", border=True)
    k[3].metric("Publicadas en las dos redes", f"{c['n']}", f"{'Facebook' if c['p_vis_fb'] > .5 else 'Instagram'} suma más visualizaciones", delta_arrow="off", delta_color="off", border=True)

    # Fila 2 · formato (grande) + reparto entre redes
    c1, c2 = st.columns([3, 2])
    with panel(c1):
        st.plotly_chart(FIG.formatos(M, col), width="stretch", config=SIN_BARRA)
        st.caption("Entre paréntesis, el número de publicaciones. Verde: Instagram. Azul: Facebook. «Habitual» es el valor central: la mitad consigue más y la otra mitad menos. "
                   "Solo se nombra «mejor formato» entre los que tienen al menos 5 publicaciones."
                   + (" Las interacciones de Instagram suman me gusta, comentarios, compartidos, guardados y respuestas a historias." if col == "interacciones" else ""))
    with panel(c2):
        st.markdown("**Publicar lo mismo en las dos redes**")
        st.plotly_chart(FIG.reparto_redes(M), width="stretch", config=SIN_BARRA)
        st.caption(f"Reparto entre redes del total de las {c['n']} publicaciones compartidas. Son pocos casos con temas distintos: "
                   "indica qué aporta cada red, no que publicar en las dos rinda más o menos.")
        h = M.historias()
        st.markdown(f"<div class='nota'>Una historia típica tiene <b>{fmt_n(h['med_hist'])}</b> visualizaciones; "
                    f"una publicación típica en el muro de Instagram, <b>{fmt_n(h['med_muro'])}</b>.</div>", unsafe_allow_html=True)

    # Fila 3 · mejores publicaciones
    with panel():
        st.markdown("**Las 5 publicaciones que más se vieron**")
        top = M.top(5)
        top = top[["fecha", "titulo", "Red", "visualizaciones"]]
        top.columns = ["Fecha", "Publicación", "Red", "Visualizaciones"]
        st.dataframe(top, hide_index=True, width="stretch",
                     column_config={"Fecha": st.column_config.DateColumn(format="DD/MM/YYYY", width="small"),
                                    "Publicación": st.column_config.TextColumn(width="large"),
                                    "Visualizaciones": st.column_config.ProgressColumn(format="%d", min_value=0, max_value=int(top["Visualizaciones"].max()))})
        st.caption("En las publicaciones compartidas en Instagram y Facebook, la cifra suma las dos redes (Meta las agrupa así). "
                   "El reparto por red está en «Publicar lo mismo en las dos redes».")
    with st.expander("Ver todas las publicaciones del muro"):
        c1, c2 = st.columns(2)
        forms = sorted(muro["formato"].unique())
        fsel = c1.multiselect("Formato", forms, default=forms)
        aut = c2.multiselect("Autoría", ["Propia", "Colaboración"], default=["Propia", "Colaboración"])
        t = muro[muro["formato"].isin(fsel) & muro["autoria"].isin(aut)].copy()
        t["Red"] = t["cruzada"].map({"sí": "Instagram + Facebook"}).fillna(t["red_medida"].map(RED_N))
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
    au, sg = M.audiencia(), M.seguidores()
    por_red, ci, top1 = au["edad"], au["ciudad"], au["top1"]
    tot_mid = {r: por_red[r].loc[["45-54", "55-64"]].sum() for r in por_red}

    # Fila 1 · cuatro cifras clave
    k = st.columns(4)
    with panel(k[0], "ig"):
        st.metric("Seguidores en Instagram", fmt_n(sg["ig"]), f"{sg['ig_dif']:+d} desde dic. 2025")
    with panel(k[1], "fb"):
        st.metric("Seguidores en Facebook", fmt_n(sg["fb"]), f"{sg['fb_netos']:+d} netos ene–nov")
    k[2].metric("Seguidores de 45 a 64 años", f"{tot_mid['IG']:.0f} % · {tot_mid['FB']:.0f} %", "Instagram · Facebook", delta_arrow="off", delta_color="off", border=True)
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
        st.plotly_chart(FIG.edad(M), width="stretch", config=SIN_BARRA)
        st.caption(f"Algo más de la mitad tiene entre 45 y 64 años ({tot_mid['IG']:.0f} % en Instagram y {tot_mid['FB']:.0f} % en Facebook); "
                   f"en Facebook, además, el {por_red['FB']['65+']:.0f} % supera los 65.")
    with panel(c2):
        st.markdown("**Hombres y mujeres**")
        st.plotly_chart(FIG.sexo(M), width="stretch", config=SIN_BARRA)
        st.caption(f"Hay más hombres: {au['hombres']['IG']:.0f} % en Instagram y {au['hombres']['FB']:.0f} % en Facebook.")
    with panel(c3):
        st.markdown("**Facebook: seguidores netos cada mes**")
        st.plotly_chart(FIG.fb_netos(M), width="stretch", config=SIN_BARRA)
        st.caption(f"Altas {sg['fb_altas']}, bajas {sg['fb_bajas']}: {sg['fb_netos']:+d} entre enero y noviembre. Instagram pasó de {sg['ig_inicio']} a {sg['ig']} "
                   "(Meta no da sus bajas; el dato inicial es del informe de diciembre de 2025).")
    leerlo(f"el total de Facebook a 31-12-2025 era {sg['fb_inicio']} según el informe de diciembre de 2025; hoy es {sg['fb']} ({sg['fb'] - sg['fb_inicio']:+d}), algo menos que las "
           f"{sg['fb_netos']:+d} altas netas que suma Meta mes a mes. Meta no explica la diferencia (por ejemplo, cuentas eliminadas).")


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
