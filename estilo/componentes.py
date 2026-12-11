"""Componentes de interfaz reutilizables: titular narrativo, nota de lectura, tarjeta KPI con icono."""
import streamlit as st


from .tema import UP, DOWN, GREY

def reiniciar():
    """Reinicia la numeración de tarjetas al comienzo de cada ejecución, para que las claves sean estables.
    El contador vive en la sesión de cada visitante: con un contador global, dos personas abriendo la app
    a la vez se lo reiniciaban la una a la otra y Streamlit fallaba con claves duplicadas."""
    st.session_state["_n_tarjeta"] = 0


def panel(padre=None, tono="claro"):
    """Contenedor con borde = tarjeta. La clave `card_N` es el ancla CSS (.st-key-card_N): en las versiones
    actuales de Streamlit el contenedor con borde no tiene un selector propio estable."""
    n = st.session_state.get("_n_tarjeta", 0)
    st.session_state["_n_tarjeta"] = n + 1
    return (padre if padre is not None else st).container(border=True, key=f"card_{tono}_{n}")

def fmt_n(x):
    return f"{x:,.0f}".replace(",", ".")


ICONOS = {
    "ojo": '<svg viewBox="0 0 24 24"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg>',
    "usuarios": '<svg viewBox="0 0 24 24"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "corazon": '<svg viewBox="0 0 24 24"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/></svg>',
    "grafico": '<svg viewBox="0 0 24 24"><path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/></svg>',
    "calendario": '<svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6"/></svg>',
    "imagen": '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>',
}


def tile(rotulo, red, numero, delta, icono, color):
    return (f"<div class='tile {red}'><div class='tile-h'>{rotulo}</div><div class='tile-b'><div>"
            f"<div class='tile-n'>{numero}</div><div class='tile-d'>{delta}</div></div>"
            f"<div class='ico' style='background:{color}1F;color:{color}'>{ICONOS[icono]}</div></div></div>")


def delta_txt(v, prev, mes_prev):
    if prev is None or prev < 20:
        return f"mes anterior ({mes_prev}): {fmt_n(prev)}" if prev is not None else "&nbsp;"
    d = (v - prev) / prev
    cls = "up" if d > 0 else "down" if d < 0 else "neu"
    return f"<span class='pill {cls}'>{'▲' if d > 0 else '▼' if d < 0 else '•'} {d:+.0%} vs {mes_prev}</span>"


def leerlo(txt):
    st.markdown(f"<div class='nota'><b>Cómo leerlo:</b> {txt}</div>", unsafe_allow_html=True)


def titular_vista(txt):
    st.markdown(f"<div class='titular'>{txt}</div>", unsafe_allow_html=True)


def banner(periodo):
    """Cabecera común de todas las vistas: identidad, periodo y fuente."""
    st.markdown(
        "<div class='banner'><div class='fila'><div class='logo'>PNV</div><div>"
        "<h1>Redes sociales</h1><div class='sub'>EAJ-PNV Muskiz · Instagram y Facebook</div></div>"
        f"<div class='fecha'><span class='chip ambar'>{periodo}</span><br>"
        "<span class='chip' style='margin-top:8px'>Datos de Meta Business Suite</span></div></div></div>",
        unsafe_allow_html=True)


def titulo_pagina(titulo, sub=None):
    st.markdown(f"<div class='pag-tit'>{titulo}</div>" + (f"<div class='pag-sub'>{sub}</div>" if sub else ""), unsafe_allow_html=True)


def rotulo(txt, color, icono=None):
    """Título de panel en el color de la red, con su icono a la derecha."""
    ico = ICONOS.get(icono, "") if icono else ""
    st.markdown(f"<div style='display:flex;justify-content:space-between;align-items:center;font-weight:600;color:{color};margin:4px 0 -4px'>"
                f"<span>{txt}</span><span class='ico' style='width:34px;height:34px;border-radius:10px;background:{color}1F;color:{color}'>{ico}</span></div>"
                if ico else f"<div style='font-weight:600;color:{color};margin:6px 0 -4px'>{txt}</div>", unsafe_allow_html=True)
