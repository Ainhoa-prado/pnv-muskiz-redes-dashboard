# Sistema de diseño del dashboard

Tres módulos, sin dependencias nuevas (Streamlit + Plotly):

| Módulo | Qué contiene |
|---|---|
| `tema.py` | Paleta (`IG`, `FB`, `AMBAR`, `NAVY`...), CSS encapsulado y `aplicar()` |
| `componentes.py` | `panel` (tarjeta), `titular_vista`, `leerlo` (nota), `tile` (tarjeta KPI con icono), `delta_txt`, `fmt_n` |
| `graficos.py` | `barras`, `grafico_barras`, `grafico_kpi`, `grafico_serie`, `donut`, `nombre_mes` |

## Uso mínimo
```python
import streamlit as st
from estilo import tema
from estilo.componentes import panel, titular_vista, leerlo
from estilo.graficos import grafico_barras, donut
from estilo.tema import IG, IG_L

st.set_page_config(layout="wide")
tema.aplicar()                        # una sola vez, al principio

titular_vista("<b>Instagram</b> alcanzó 2.525 cuentas, un 18 % por debajo del mes típico.")
with panel():                      # tarjeta con superficie, borde translúcido y sombras
    st.plotly_chart(grafico_barras(serie, IG, IG_L, alto=360, resaltar="2026-11"),
                    width="stretch", config={"displayModeBar": False})
leerlo("La línea punteada es el mes típico (la mediana).")
```

## Decisiones de diseño
- **Superficies**: lienzo con degradado y tres brillos ambientales; tarjeta = `st.container(border=True)` o `st.metric(border=True)`, estilizada por CSS (borde `rgba(27,42,74,.075)`, luz superior interior y tres sombras con alfa < 0,08). 
- **Tipografía**: pesos 400/500/600; titulares narrativos a 1,3 rem; cifras con `font-variant-numeric: tabular-nums`.
- **Plotly para gráficos**: permite esquinas redondeadas (`marker_cornerradius`), relleno degradado en áreas (`fillgradient`), halos en puntos clave y tooltips con formato. Todos los gráficos son transparentes.
- **Tablas**: `st.dataframe` con `st.column_config.ProgressColumn` para barras dentro de la celda (ranking de ciudades, mejores publicaciones).
- **Mapa**: `px.scatter_map` (MapLibre) con círculos escalados por valor.
- **Limitaciones reales**: Plotly no admite degradado dentro de una barra; las fuentes distintas de la de Streamlit exigen cargar ficheros externos.

## Cómo cambiar la identidad
Editar solo las constantes de `tema.py` (paleta) o el bloque CSS de `css()`.
