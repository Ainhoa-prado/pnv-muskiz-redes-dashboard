"""Figuras del dashboard. Cada función devuelve un go.Figure a partir del Modelo de datos.

El dashboard (app.py) las muestra con st.plotly_chart y el informe (informe/generar.py) las
exporta a PDF vectorial con las mismas funciones: mismos datos, colores y criterios.
"""
import math
import re
import textwrap

import pandas as pd
import plotly.graph_objects as go

from estilo.graficos import barras, grafico_barras
from estilo.tema import AMBAR, DOWN, FB, FB_L, GREY, IG, IG_L, MESES_L, NAVY, UP

from .datos import RED_N, fmt_n, nombre_mes

TRANSP = dict(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")


def _limpio(t, n=48, ancho=24):
    """Título sin emojis ni espacios dobles, recortado a n caracteres y partido en líneas de `ancho` (<br>)."""
    t = re.sub(r"\s+", " ", re.sub(r"[^\w\s.,;:¿?¡!()%€/-]", "", str(t))).strip()
    t = t if len(t) <= n else t[: n - 1].rstrip() + "…"
    return "<br>".join(textwrap.wrap(t, ancho)) or t


def _titulo_corto(t, n=44, ancho=22):
    """Título de una publicación para rotular un gráfico: sin paréntesis, hasta la primera coma y en dos líneas como mucho."""
    t = re.sub(r"\s*\([^)]*\)", "", _limpio(t, 200, 10**6).replace("<br>", " "))
    t = textwrap.shorten(t.split(",")[0].strip(), width=n, placeholder="…")   # corta por palabras, no a mitad
    return "<br>".join(textwrap.wrap(t, ancho)) or t


def alcance_mensual(m, red, alto=340, resaltar=None):
    s = m.serie(red, "alcance_mes")
    return grafico_barras(s, IG if red == "IG" else FB, IG_L if red == "IG" else FB_L, alto, resaltar=resaltar or m.ultimo)


def serie_mensual(m, red, col, alto=380, resaltar=None):
    s = m.fb_netos() if (red, col) == ("FB", "netos") else m.serie(red, col)
    return grafico_barras(s, IG if red == "IG" else FB, IG_L if red == "IG" else FB_L, alto,
                          resaltar=resaltar or m.ultimo, con_signo=(col == "netos"))


def ritmo_semanal(m, r=None, alto=430, clave=False):
    """Visualizaciones por semana (lunes a domingo) con los días de publicación y los cuatro picos numerados.
    En pantalla el texto de cada pico sale al pasar el ratón por su número; con clave=True (PDF, que no tiene ratón)
    se escribe en una lista arriba a la izquierda, donde no hay barras.
    Con 343 barras diarias no se distinguía nada; por semanas se ve cuándo hay picos y qué publicación los explica."""
    r = r or m.ritmo()
    f = m.dia[m.dia["fecha"] <= r["hasta"]].copy()          # sin el día parcial
    f["semana"] = f["fecha"] - pd.to_timedelta(f["fecha"].dt.day_of_week, unit="D")
    w = f.groupby("semana")[["ig_visualizaciones", "fb_visualizaciones"]].sum()
    w["total"] = w["ig_visualizaciones"] + w["fb_visualizaciones"]
    x = w.index + pd.Timedelta(days=3.5)
    top = float(w["total"].max())
    muro = m.muro[m.muro["fecha"] <= r["hasta"]]
    ancho = 6 * 86400000                                      # barra de 6 días: deja un hueco entre semanas
    fig = go.Figure()
    fig.add_bar(x=x, y=w["ig_visualizaciones"], name="Instagram", marker_color=IG, width=ancho, marker_line_width=0,
                hovertemplate="Semana del %{customdata|%d %b}: %{y:,.0f} en Instagram<extra></extra>", customdata=w.index)
    fig.add_bar(x=x, y=w["fb_visualizaciones"], name="Facebook", marker_color=FB, width=ancho, marker_line_width=0,
                hovertemplate="Semana del %{customdata|%d %b}: %{y:,.0f} en Facebook<extra></extra>", customdata=w.index)
    pub = muro.drop_duplicates("fecha")
    fig.add_scatter(x=pub["fecha"] + pd.Timedelta(hours=12), y=[-top * 0.06] * len(pub), mode="markers",
                    name="Día con publicación en el muro", marker=dict(symbol="circle", size=6, color=AMBAR),
                    hovertemplate="%{x|%d %b}: publicación en el muro<extra></extra>")
    picos, vistos = [], set()
    for lunes, row in w.nlargest(8, "total").iterrows():
        if len(picos) >= 4:
            break
        cand = muro[(muro["fecha"] >= lunes) & (muro["fecha"] < lunes + pd.Timedelta(days=7))].sort_values("visualizaciones", ascending=False)
        if len(cand) and cand.iloc[0]["titulo"] not in vistos:
            vistos.add(cand.iloc[0]["titulo"])
            picos.append((lunes, row["total"], cand.iloc[0]["titulo"]))
    xs, ys, nums, textos, clave_txt = [], [], [], [], []
    for i, (lunes, total, titulo) in enumerate(sorted(picos), start=1):
        sem = f"{lunes.day} {MESES_L[lunes.month - 1][:3].lower()}"
        xs.append(lunes + pd.Timedelta(days=3.5))
        ys.append(total + top * 0.075)
        nums.append(f"<b>{i}</b>")
        textos.append(f"<b>{_limpio(titulo, 70, 999)}</b><br>{fmt_n(total)} visualizaciones<br>semana del {sem}")
        clave_txt.append(f"<b>{i}</b>  {_titulo_corto(titulo, 46, 999)}: <b>{fmt_n(total)}</b> (semana del {sem})")
    fig.add_scatter(x=xs, y=ys, mode="markers+text", text=nums, textfont=dict(size=11, color="white"), showlegend=False,
                    marker=dict(symbol="square", size=17, color=NAVY), customdata=textos, hovertemplate="%{customdata}<extra></extra>")
    if clave:
        fig.add_annotation(xref="paper", yref="paper", x=0.005, y=0.99, xanchor="left", yanchor="top", showarrow=False,
                           text="<br>".join(clave_txt), align="left", font=dict(size=12, color=NAVY), bgcolor="rgba(255,255,255,.9)", borderpad=4)
    ms = pd.date_range(w.index.min().replace(day=1), w.index.max(), freq="MS")
    raw = top / 3
    mag = 10 ** math.floor(math.log10(raw))
    paso = min((1, 2, 5, 10), key=lambda k: abs(k * mag - raw)) * mag      # marcas del eje solo hasta donde hay datos
    fig.update_xaxes(tickvals=ms, ticktext=[MESES_L[d.month - 1] for d in ms], tickfont=dict(size=12, color=GREY), fixedrange=True,
                     linecolor="#CBD2DA")
    fig.update_yaxes(gridcolor="#E7EBF0", tickformat=",.0f", tickfont=dict(size=11, color="#8A94A3"), fixedrange=True, zeroline=False,
                     range=[-top * 0.12, top * (1.62 if clave else 1.2)], tickvals=[i * paso for i in range(int(top * 1.05 // paso) + 1)])
    fig.update_layout(barmode="stack", bargap=0, height=alto, margin=dict(l=4, r=8, t=40, b=0), separators=",.",
                      font=dict(color=GREY), legend=dict(orientation="h", y=1.1, x=0, font=dict(size=12)), **TRANSP)
    return fig


def _dos_barras(etiquetas, valores, textos, rango, alto=320):
    fig = go.Figure(go.Bar(x=etiquetas, y=valores, marker_color=[NAVY, "#C2C9D1"], text=textos, textposition="outside",
                           textfont=dict(size=14, color=NAVY), cliponaxis=False, hoverinfo="skip"))
    fig.update_xaxes(tickfont=dict(size=12, color=GREY), fixedrange=True, linecolor="#CBD2DA")
    fig.update_yaxes(visible=False, range=rango, fixedrange=True)
    fig.update_layout(height=alto, margin=dict(l=4, r=4, t=10, b=0), bargap=0.45, separators=",.", **TRANSP)
    return fig


def con_sin_publicacion(m, r=None, alto=320):
    r = r or m.ritmo()
    v = [r["med_con"], r["med_sin"]]
    return _dos_barras(["Con publicación (o el día siguiente)", "Sin publicación"], v, [fmt_n(x) for x in v], [0, max(v) * 1.2], alto)


def top20_dias(m, r=None, alto=320):
    r = r or m.ritmo()
    n = r["top20_con"]
    return _dos_barras(["Con publicación (o el día siguiente)", "Sin publicación"], [n, 20 - n], [n, 20 - n], [0, 22], alto)


def pubs_mensuales(m, r=None, alto=320):
    r = r or m.ritmo()
    return grafico_barras(r["pubs"], AMBAR, "#F1D9A0", alto, resaltar=m.ultimo)


def formatos(m, col="visualizaciones", alto=330):
    g, _ = m.formatos(col)
    unidad = "visualizaciones" if col == "visualizaciones" else "interacciones"
    colores = [IG if x.endswith("Instagram") else FB for x in g.index]
    etiquetas = [f"{x}  ({int(c)})" for x, c in zip(g.index, g["count"])]
    return barras(etiquetas, g["median"].values, colores, [fmt_n(v) for v in g["median"]],
                  f"{unidad.capitalize()} de una publicación habitual, por formato y red", alto)


def reparto_redes(m, alto=240):
    c = m.cruzadas()
    fig = go.Figure()
    cats = ["Interacciones", "Visualizaciones"]
    vi = [c["p_int_ig"] * 100, c["p_vis_ig"] * 100]
    vf = [c["p_int_fb"] * 100, c["p_vis_fb"] * 100]
    for vals, nom, col in ((vi, "Instagram", IG), (vf, "Facebook", FB)):
        fig.add_bar(y=cats, x=vals, orientation="h", name=nom, marker_color=col, text=[f"{nom} {v:.0f} %" for v in vals],
                    textposition="inside", insidetextanchor="middle", textfont=dict(color="white", size=14), hoverinfo="skip")
    fig.update_layout(barmode="stack", showlegend=False, height=alto, margin=dict(l=10, r=10, t=10, b=10), bargap=0.3, **TRANSP)
    fig.update_xaxes(visible=False, range=[0, 100], fixedrange=True)
    fig.update_yaxes(fixedrange=True, tickfont=dict(size=14, color=NAVY))
    return fig


def edad(m, alto=330):
    a = m.audiencia()
    fig = go.Figure()
    for r, col in (("IG", IG), ("FB", FB)):
        v = a["edad"][r]
        fig.add_bar(y=a["cats"], x=v.values, orientation="h", name=RED_N[r], marker_color=col, text=[f"{x:.0f} %" for x in v],
                    textposition="outside", textfont=dict(size=12, color=NAVY), cliponaxis=False, hoverinfo="skip")
    fig.update_layout(barmode="group", height=alto, margin=dict(l=10, r=30, t=36, b=10), bargap=0.25,
                      legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, font=dict(size=13)), **TRANSP)
    fig.update_xaxes(visible=False, range=[0, max(a["edad"]["IG"].max(), a["edad"]["FB"].max()) * 1.25], fixedrange=True)
    fig.update_yaxes(autorange="reversed", fixedrange=True, tickfont=dict(size=13, color=NAVY))
    return fig


def sexo(m, alto=330):
    a = m.audiencia()
    sh, sm = a["hombres"], a["mujeres"]
    fig = go.Figure()
    for r, col in (("IG", IG), ("FB", FB)):
        fig.add_trace(go.Pie(values=[sm[r], sh[r]], labels=["Mujeres", "Hombres"], hole=0.62, sort=False, direction="clockwise",
                             marker=dict(colors=[col, "#D5DCE6"]), textinfo="none", hoverinfo="skip", showlegend=False,
                             domain=dict(x=[0, 0.48] if r == "IG" else [0.52, 1], y=[0.05, 1]),
                             title=dict(text=f"<b>{sm[r]:.0f} %</b><br>mujeres<br><span style='font-size:12px'>{RED_N[r]}</span>",
                                        font=dict(size=15, color=NAVY), position="middle center")))
    fig.update_layout(height=alto, margin=dict(l=0, r=0, t=10, b=30), paper_bgcolor="rgba(0,0,0,0)")
    return fig


def fb_netos(m, alto=330):
    sf = m.D["seguidores_fb"]
    net = sf["fb_netos"].astype(float)
    fig = barras([nombre_mes(x) for x in sf["mes"]], net.abs().values, [UP if v >= 0 else DOWN for v in net],
                 [("0" if v == 0 else f"{v:+.0f}") for v in net], "", alto, orient="v")
    fig.update_traces(y=net.values)
    fig.update_yaxes(range=[min(net.min() * 3.5, -3.5), net.max() * 1.35], visible=False)
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    return fig
