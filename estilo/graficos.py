"""Gráficos con acabado cuidado (Plotly): esquinas redondeadas, líneas guía discretas,
relleno degradado bajo las series y etiquetas numéricas con separador español.

Todos los gráficos son transparentes: toman la superficie de la tarjeta que los contiene.
"""
import plotly.graph_objects as go

from .componentes import fmt_n
from .tema import DOWN, GREY, MESES, NAVY


def nombre_mes(m):
    return MESES[int(m[-2:]) - 1].capitalize()


def layout(fig, titulo, alto=380):
    fig.update_layout(
        title=dict(text=titulo, x=0, font=dict(size=16, color=NAVY)),
        height=alto, margin=dict(l=10, r=10, t=60, b=10),
        plot_bgcolor="white", legend=dict(orientation="h", y=1.1, x=1, xanchor="right"),
        font=dict(color=GREY),
    )
    fig.update_yaxes(gridcolor="#E9ECF0")
    return fig


def grafico_kpi(s, color, mes, oscuro=False):
    """Serie mensual en el color de la red, banda del rango habitual (percentiles 25-75), mes típico y mes elegido."""
    q1, q3, med = s.quantile(0.25), s.quantile(0.75), s.median()
    xs = [nombre_mes(m) for m in s.index]
    fig = go.Figure()
    if oscuro:   # sobre panel oscuro: tono claro de la misma red y guías en blanco translúcido
        color = {"#2E8B5E": "#7FD8A9", "#4F86C6": "#9CC3F2"}.get(color, color)
    fig.add_hrect(y0=q1, y1=q3, fillcolor="rgba(255,255,255,.08)" if oscuro else "rgba(27,42,74,.045)", line_width=0, layer="below")
    fig.add_hline(y=med, line=dict(color="rgba(255,255,255,.4)" if oscuro else "rgba(27,42,74,.28)", width=1, dash="dot"), layer="below")
    rgb = ",".join(str(int(color[i:i + 2], 16)) for i in (1, 3, 5))
    fig.add_scatter(x=xs, y=s.values, mode="lines", line=dict(color=color, width=3),
                    fill="tozeroy", fillgradient=dict(type="vertical", colorscale=[[0, f"rgba({rgb},0)"], [1, f"rgba({rgb},0.20)"]]),
                    hovertemplate="%{x}: %{y:,.0f}<extra></extra>", showlegend=False)
    fig.add_scatter(x=[nombre_mes(mes)], y=[s[mes]], mode="markers",
                    marker=dict(color=f"rgba({rgb},0.18)", size=24), hoverinfo="skip", showlegend=False)
    fig.add_scatter(x=[nombre_mes(mes)], y=[s[mes]], mode="markers",
                    marker=dict(color=color, size=11, line=dict(color="#0F1A30" if oscuro else "white", width=2.5)), hoverinfo="skip", showlegend=False)
    fig.update_xaxes(showgrid=False, tickfont=dict(size=11, color="#B9C5D8" if oscuro else GREY), fixedrange=True)
    fig.update_yaxes(visible=False, range=[-float(s.max()) * 0.06, float(s.max()) * 1.15], fixedrange=True)
    fig.update_layout(height=150, margin=dict(l=0, r=0, t=6, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig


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
    # Degradado vertical simulado: franjas blancas translúcidas superpuestas, más claras arriba (Plotly no degrada barras)
    N = 8
    for k in range(N):
        fig.add_bar(x=xs, y=[v / N if v > 0 else 0 for v in s.values], base=[v * k / N if v > 0 else 0 for v in s.values],
                    marker=dict(color=f"rgba(255,255,255,{0.03 * k:.2f})", line_width=0, cornerradius=7 if k == N - 1 else 0),
                    hoverinfo="skip", showlegend=False)
    fig.add_hline(y=med, line=dict(color="rgba(27,42,74,.35)", width=1.2, dash="dot"))
    top, low = float(max(s.max(), 1)), float(min(s.min(), 0))
    fig.update_xaxes(showgrid=False, tickfont=dict(size=12, color=GREY), fixedrange=True, linecolor="#CBD2DA")
    fig.update_yaxes(gridcolor="rgba(27,42,74,.07)", zeroline=False, tickfont=dict(size=11, color="#8A94A3"), fixedrange=True,
                     tickformat=",.0f", range=[low * 1.9 if low < 0 else 0, top * 1.16])
    fig.update_layout(height=alto, margin=dict(l=4, r=8, t=14, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      bargap=0.28, barmode="overlay", font=dict(color=GREY), separators=",.")
    return fig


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


def donut(valor, color, resto="#D5DCE6", rotulo=""):
    """Anillo de un solo porcentaje (0-100) con el valor en el centro. Para comparar redes, colócalos en columnas."""
    import plotly.graph_objects as go
    fig = go.Figure(go.Pie(values=[valor, 100 - valor], hole=0.64, sort=False, direction="clockwise",
                           marker=dict(colors=[color, resto], line=dict(color="white", width=2)),
                           textinfo="none", hovertemplate="%{value:.0f} %<extra></extra>", showlegend=False))
    fig.add_annotation(text=f"<b>{valor:.0f} %</b><br><span style='font-size:12px;color:{GREY}'>{rotulo}</span>",
                       showarrow=False, font=dict(size=22, color=NAVY))
    fig.update_layout(height=220, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)")
    return fig
