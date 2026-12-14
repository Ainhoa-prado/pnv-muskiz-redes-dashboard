"""Genera el informe PDF mensual a partir de la fuente única y de los mismos gráficos del dashboard.

    python informe/generar.py            # -> informe/salida/Informe_redes_sociales_<Mes>_2026.pdf

1. Carga los datos con nucleo.datos (lo mismo que app.py).
2. Exporta cada gráfico con nucleo.figuras (las funciones que pinta el dashboard) a PDF vectorial.
3. Escribe build/cifras.tex: todas las cifras del texto salen de aquí, nunca escritas a mano.
4. Comprueba las afirmaciones cualitativas del texto (si los datos cambian y dejan de ser ciertas, falla).
5. Compila informe.tex con XeLaTeX.
"""
import re

import pandas as pd
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

import logging  # noqa: E402

logging.disable(logging.WARNING)

from nucleo import figuras as FIG  # noqa: E402
from nucleo.datos import Modelo, cargar, fmt_n, indicadores_publicacion, nombre_mes  # noqa: E402

BUILD, SALIDA = AQUI / "build", AQUI / "salida"
ANCHO = 640          # px de exportación para un gráfico a todo el ancho (≈ 16 cm en el PDF)
MEDIO = 400          # px para gráficos a media columna
FUENTE = "Inter"


class Raw(str):
    """Texto ya preparado para LaTeX (no se escapa)."""


def pct(x, dec=0):
    return Raw(f"{x * 100:.{dec}f}".replace(".", ",").replace("-", "−") + "\\,\\%")


def dec(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def tex(s):
    return str(s).replace("&", "\\&").replace("%", "\\%").replace("#", "\\#").replace("_", "\\_")


MESES_LARGOS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_larga(f):
    return f"{f.day} de {MESES_LARGOS[f.month - 1]} de {f.year}"


def exportar(fig, nombre, ancho, alto=None, izq=None):
    fig.update_layout(font_family=FUENTE, paper_bgcolor="white", plot_bgcolor="white")
    # Kaleido no aplica bien los márgenes automáticos de Plotly: sin márgenes fijos se cortan las etiquetas
    # de los ejes (números a la izquierda, meses abajo). Se fijan aquí, con sitio de sobra.
    eje_y = any(getattr(ax, "visible", None) is not False for ax in [fig.layout.yaxis])
    fig.update_layout(margin_l=izq if izq is not None else (52 if eje_y else 12), margin_b=36, margin_r=14)
    fig.update_xaxes(automargin=False)
    fig.update_yaxes(automargin=False)
    # En el PDF las barras son más estrechas que en pantalla y Plotly encoge cada etiqueta según la barra
    # (unas salían grandes y otras diminutas). Se fija un tamaño único para todas las etiquetas.
    if any(getattr(t, "text", None) is not None and t.type == "bar" for t in fig.data):
        n_barras = max(len(t.x if t.orientation != "h" else t.y) for t in fig.data if t.type == "bar" and t.text is not None)
        tam = 14 if n_barras <= 3 else 11      # pocas barras: etiqueta grande; doce meses: la mayor que cabe
        fig.update_traces(textfont_size=tam, constraintext="none", selector=dict(type="bar"))
        fig.update_layout(uniformtext=dict(mode="show", minsize=tam))
    if fig.layout.title and fig.layout.title.text:      # el título va en el texto del informe
        fig.update_layout(title_text="", margin_t=10)
    if fig.layout.showlegend is not False and any(t.showlegend is not False and t.name for t in fig.data):
        fig.update_layout(margin_t=max(fig.layout.margin.t or 0, 36))   # sitio para la leyenda
    fig.write_image(BUILD / "img" / f"{nombre}.pdf", width=ancho, height=alto or fig.layout.height, scale=1)


def main():
    BUILD.mkdir(exist_ok=True)
    (BUILD / "img").mkdir(exist_ok=True)
    SALIDA.mkdir(exist_ok=True)
    m = Modelo(cargar())
    mes, prev = m.ultimo, m.anterior
    ig_r, fb_r = m.serie("IG", "alcance_mes"), m.serie("FB", "alcance_mes")
    ig_i, fb_i = m.serie("IG", "interacciones"), m.serie("FB", "interacciones")
    r, h, c, sg, au = m.ritmo(), m.historias(), m.cruzadas(), m.seguidores(), m.audiencia()
    g_vis, ok_vis = m.formatos("visualizaciones")
    pubs = m.pubs
    muro = m.muro
    fbm = muro[muro["red_medida"] == "FB"]
    fb_meses_pub = set(fbm["mes"])
    fb_sin = [x for x in m.meses if x not in fb_meses_pub]
    fb_con = [x for x in m.meses if x in fb_meses_pub]
    ult2 = muro[muro["mes"].isin([prev, mes])]
    top = m.top(5)
    camaras = muro.loc[muro["visualizaciones"].idxmax()]
    cand = muro.loc[muro["interacciones"].idxmax()]
    cr_cam = c["cr"].set_index("fecha").loc[camaras["fecha"]]
    pub = indicadores_publicacion(m, mes)
    fb_top = fbm.groupby("mes")["espectadores"].max()
    abril_top = fbm[fbm["mes"] == "2026-04"]["espectadores"].max()

    # ── comprobaciones de las afirmaciones del texto
    picos = ig_r.nlargest(2).index.tolist()
    assert sorted(picos) == ["2026-05", "2026-09"], picos
    assert ig_r.nsmallest(2).index.tolist() == ["2026-01", prev], "octubre debe ser el 2.º peor mes de IG"
    assert sorted(fb_r.nlargest(2).index.tolist()) == ["2026-05", "2026-07"]
    assert fb_r[mes] == fb_r.min() and prev not in fb_meses_pub and mes not in fb_meses_pub
    assert len(ult2) == 4 and (ult2["autoria"] == "Propia").sum() == 1
    propia_ult = ult2[ult2["autoria"] == "Propia"].iloc[0]
    top_mes = muro[muro["mes"] == mes].sort_values("visualizaciones").iloc[-1]   # publicación destacada del mes
    hist_mes = h["por_mes"]
    desde_marzo = hist_mes[(hist_mes.index > "2026-03") & (hist_mes.index <= mes)]
    assert hist_mes[mes] == desde_marzo.max() and hist_mes["2026-03"] > hist_mes[mes]
    assert camaras["cruzada"] == "sí" and cand["interacciones"] == muro["interacciones"].max()
    assert cand["seguidores"] == muro["seguidores"].max()
    assert abril_top > fb_r["2026-04"]
    assert c["ig_gana_int"] == c["n"]
    for mm in ("2026-05", "2026-07"):
        assert m.mens.set_index(["red", "mes"]).loc[("FB", mm), "redondeado_por_meta"] == "sí"

    v = {
        "Mes": MESES_LARGOS[int(mes[-2:]) - 1].capitalize(), "mes": MESES_LARGOS[int(mes[-2:]) - 1],
        "Prev": MESES_LARGOS[int(prev[-2:]) - 1].capitalize(), "prev": MESES_LARGOS[int(prev[-2:]) - 1],
        "IGalc": fmt_n(ig_r[mes]), "IGalcPrev": fmt_n(ig_r[prev]), "IGalcMax": fmt_n(ig_r.max()), "IGalcMaxMes": MESES_LARGOS[int(ig_r.idxmax()[-2:]) - 1],
        "IGalcSep": fmt_n(ig_r["2026-09"]), "IGxPrev": dec(ig_r[mes] / ig_r[prev]), "IGvsMax": pct(1 - ig_r[mes] / ig_r.max()),
        "IGint": fmt_n(ig_i[mes]), "IGintPrev": fmt_n(ig_i[prev]), "IGintSep": fmt_n(ig_i["2026-09"]),
        "FBalc": fmt_n(fb_r[mes]), "FBint": fmt_n(fb_i[mes]),
        "PubsMes": int(pubs[mes]), "PubsPrev": int(pubs[prev]), "PubsSep": int(pubs["2026-09"]),
        "PropiaFecha": fecha_larga(propia_ult["fecha"]).rsplit(" de ", 1)[0], "Corte": fecha_larga(m.dia["fecha"].max()),
        "PropiaFormato": propia_ult["formato"].lower(), "PropiaFormatoM": propia_ult["formato"],
        "PropiaInt": fmt_n(propia_ult["interacciones"]),
        "TopTitulo": re.sub(r"[^\w\s.,:;!?¡¿()«»'-]", "", top_mes["titulo"]).strip(), "TopFecha": fecha_larga(top_mes["fecha"]).rsplit(" de ", 1)[0],
        "TopFormato": top_mes["formato"], "TopRed": {"IG": "Instagram", "FB": "Facebook"}[top_mes["red_medida"]], "TopVis": fmt_n(top_mes["visualizaciones"]),
        "TopInt": fmt_n(top_mes["interacciones"]), "TopCuenta": top_mes["cuenta"],
        "TopVeces": f"{top_mes['visualizaciones'] / propia_ult['visualizaciones']:.1f}".replace(".", ","), "CamInt": fmt_n(camaras["interacciones"]),
        "CamPFB": pct(cr_cam["vis_fb"] / camaras["visualizaciones"]), "PropiaVis": fmt_n(propia_ult["visualizaciones"]),
        "PropiaAlc": fmt_n(m.D["contenido_ig"].set_index("id_publicacion").loc[propia_ult["id"], "alcance"]),
        "DiasN": r["n_dias"], "DiasTot": r["n_total"], "DiasPct": pct(r["parte_dias"]), "VisPct": pct(r["parte_vis"]),
        "MedCon": fmt_n(r["med_con"]), "MedSin": fmt_n(r["med_sin"]), "TopVeinte": r["top20_con"],
        "Rho": dec(r["rho"], 2), "NMeses": len(r["int_ig"]),
        "HistMes": int(hist_mes[mes]), "MedHist": fmt_n(h["med_hist"]), "MedMuroIG": fmt_n(h["med_muro"]),
        "VecesHist": fmt_n(h["med_muro"] / h["med_hist"]),
        "CamFBesp": fmt_n(fbm.loc[fbm["visualizaciones"].idxmax(), "espectadores"]), "FBjul": fmt_n(fb_r["2026-07"]),
        "FBmay": fmt_n(fb_r["2026-05"]),
        "CandEsp": fmt_n(fbm[fbm["fecha"] == cand["fecha"]]["espectadores"].iloc[0]),
        "AgrEsp": fmt_n(fbm[fbm["fecha"] == "2026-05-06"]["espectadores"].iloc[0]),
        "FBsinN": len(fb_sin), "FBsinMin": fmt_n(fb_r[fb_sin].min()), "FBsinMax": fmt_n(fb_r[fb_sin].max()),
        "FBconMin": fmt_n(fb_r[fb_con].min()), "FBconMax": fmt_n(fb_r[fb_con].max()),
        "FBsinMeses": ", ".join(MESES_LARGOS[int(x[-2:]) - 1] for x in fb_sin[:-1]) + " y " + MESES_LARGOS[int(fb_sin[-1][-2:]) - 1],
        "AbrTop": fmt_n(abril_top), "AbrMes": fmt_n(fb_r["2026-04"]),
        "CamVis": fmt_n(camaras["visualizaciones"]), "CamVisFB": fmt_n(cr_cam["vis_fb"]), "CamVisIG": fmt_n(cr_cam["vis_ig"]),
        "CandInt": fmt_n(cand["interacciones"]), "CandSeg": fmt_n(cand["seguidores"]),
        "MejorFormato": ok_vis.index[0], "MejorFormatoMed": fmt_n(ok_vis.iloc[0]["median"]),
        "CrN": c["n"], "CrVis": fmt_n(c["vis"]), "CrVisFB": fmt_n(c["vis_fb"]), "CrVisIG": fmt_n(c["vis_ig"]),
        "CrPVisFB": pct(c["p_vis_fb"]), "CrPVisIG": pct(c["p_vis_ig"]), "CrIntFB": fmt_n(c["int_fb"]), "CrIntIG": fmt_n(c["int_ig"]),
        "CrPIntFB": pct(c["p_int_fb"]), "CrPIntIG": pct(c["p_int_ig"]), "CrIGganaVis": c["ig_gana_vis"], "CrFBganaVis": c["n"] - c["ig_gana_vis"],
        "CrMedVisIG": fmt_n(c["med_vis_ig"]), "CrMedVisFB": fmt_n(c["med_vis_fb"]), "CrPDosFB": pct(c["p_dos_fb"]),
        "CrTasaIG": pct(c["tasa_ig"], 1), "CrTasaFB": pct(c["tasa_fb"], 1), "CrVeces": fmt_n(c["tasa_ig"] / c["tasa_fb"]),
        "SegIG": fmt_n(sg["ig"]), "SegFB": fmt_n(sg["fb"]), "SegIGini": sg["ig_inicio"], "SegIGdif": f"{sg['ig_dif']:+d}",
        "SegFBini": sg["fb_inicio"], "SegFBdif": f"{sg['fb'] - sg['fb_inicio']:+d}",
        "FBaltas": sg["fb_altas"], "FBbajas": sg["fb_bajas"], "FBnetos": f"{sg['fb_netos']:+d}", "FBnetosMayo": sg["fb_netos_mayo"],
        "IGnuevosMes": fmt_n(m.serie("IG", "seguidores_nuevos")[mes]),
        "MuskizIG": dec(au["muskiz"]["IG"]), "MuskizFB": dec(au["muskiz"]["FB"]),
        "TopFB": au["top1"]["FB"]["categoria"], "TopFBv": dec(au["top1"]["FB"]["valor"]),
        "IGmasCuarenta": pct(au["edad"]["IG"].loc[["45-54", "55-64", "65+"]].sum() / 100, 1),
        "FBmasCincuenta": pct(au["edad"]["FB"].loc[["55-64", "65+"]].sum() / 100, 1),
        "HomIG": dec(au["hombres"]["IG"]), "HomFB": dec(au["hombres"]["FB"]),
        "PubIGpubs": pub["IG"]["publicaciones"], "PubFBpubs": pub["FB"]["publicaciones"],
        "PubIGalc": fmt_n(pub["IG"]["alcance_medio"]) if pub["IG"]["alcance_medio"] is not None else "—",
        "PubIGcon": pub["IG"]["con_alcance"],
        "PubIGeng": pct(pub["IG"]["engagement"], 1) if pub["IG"]["engagement"] is not None else "—",
        "PubIGsem": dec(pub["IG"]["por_semana"]), "PubIGsemPropias": dec(pub["IG"]["propias_por_semana"]), "PubFBsem": dec(pub["FB"]["por_semana"]),
    }
    with open(BUILD / "cifras.tex", "w", encoding="utf-8") as f:
        f.write("% Generado por informe/generar.py. No editar a mano.\n")
        for k, val in v.items():
            f.write(f"\\newcommand{{\\v{k}}}{{{val if isinstance(val, Raw) else tex(val)}}}\n")
        # tabla de indicadores del mes
        filas = [("Instagram", "Cuentas alcanzadas", ig_r), ("Instagram", "Interacciones", ig_i),
                 ("Instagram", "Visualizaciones", m.serie("IG", "visualizaciones")),
                 ("Instagram", "Seguidores nuevos", m.serie("IG", "seguidores_nuevos")),
                 ("Facebook", "Espectadores", fb_r), ("Facebook", "Interacciones", fb_i),
                 ("Facebook", "Visualizaciones", m.serie("FB", "visualizaciones")),
                 ("Facebook", "Seguidores netos", m.fb_netos()),
                 ("Ambas", "Publicaciones en el muro", pubs.astype(float))]
        f.write("\\newcommand{\\tablaindicadores}{%\n")
        red_ant = None
        for red, nom, s in filas:
            x, p_, med = s[mes], s[prev], s.median()
            var = "—" if p_ < 20 else ("+" if x > p_ else "") + pct((x - p_) / p_)
            sep = "\\addlinespace[3pt]" if red != red_ant and red_ant else ""
            red_ant = red
            celda = f"\\textcolor{{{'igreen' if red == 'Instagram' else 'fblue' if red == 'Facebook' else 'grey'}}}{{{red}}}"
            fmt = (lambda y: (("0" if y == 0 else f"{y:+.0f}")) if nom == "Seguidores netos" else fmt_n(y))
            f.write(f"{sep}{celda} & {nom} & \\textbf{{{fmt(x)}}} & {fmt(p_)} & {var} & {fmt(med)} \\\\\n")
        f.write("}\n")
        # tabla de las 5 más vistas
        f.write("\\newcommand{\\tablatop}{%\n")
        for _, t in top.iterrows():
            tit = tex(re.sub(r"[^\w\s.,;:¿?¡!()%€/«»'-]", "", str(t["titulo"]))).strip()
            tit = tit if len(tit) <= 58 else tit[:57].rstrip() + "…"
            f.write(f"{t['fecha']:%d/%m} & {tit} & {t['Red']} & {fmt_n(t['visualizaciones'])} \\\\\n")
        f.write("}\n")
        # tabla de ciudades
        f.write("\\newcommand{\\tablaciudades}{%\n")
        ci = au["ciudad"]
        a_ = ci[ci["red"] == "IG"].sort_values("valor", ascending=False).reset_index(drop=True)
        b_ = ci[ci["red"] == "FB"].sort_values("valor", ascending=False).reset_index(drop=True)
        for i in range(max(len(a_), len(b_))):
            ca = f"{a_.loc[i, 'categoria']} & {dec(a_.loc[i, 'valor'])}" if i < len(a_) else "&"
            cb = f"{b_.loc[i, 'categoria']} & {dec(b_.loc[i, 'valor'])}" if i < len(b_) else "&"
            f.write(f"{ca} & {cb} \\\\\n")
        f.write("}\n")

    # ── figuras: las mismas funciones que el dashboard
    exportar(FIG.alcance_mensual(m, "IG", 235), "alcance_ig", MEDIO)
    exportar(FIG.alcance_mensual(m, "FB", 235), "alcance_fb", MEDIO)
    exportar(FIG.serie_mensual(m, "IG", "interacciones", 235), "inter_ig", MEDIO)
    exportar(FIG.serie_mensual(m, "FB", "interacciones", 235), "inter_fb", MEDIO)
    exportar(FIG.ritmo_semanal(m, r, 360, clave=True), "ritmo_semanal", ANCHO)
    exportar(FIG.con_sin_publicacion(m, r, 210), "con_sin", MEDIO)
    exportar(FIG.top20_dias(m, r, 210), "top20", MEDIO)
    exportar(FIG.pubs_mensuales(m, r, 215), "pubs", MEDIO)
    exportar(FIG.serie_mensual(m, "IG", "interacciones", 215), "pubs_inter", MEDIO)
    exportar(FIG.formatos(m, "visualizaciones", 300), "formatos", ANCHO, izq=300)
    exportar(FIG.reparto_redes(m, 200), "reparto", ANCHO, izq=120)
    exportar(FIG.edad(m, 265), "edad", MEDIO, izq=55)
    exportar(FIG.sexo(m, 235), "sexo", MEDIO)
    exportar(FIG.fb_netos(m, 195), "fb_netos", MEDIO)
    exportar(FIG.serie_mensual(m, "IG", "seguidores_nuevos", 195), "ig_nuevos", MEDIO)

    # ── publicaciones más vistas del año que tienen captura de Meta en informe/capturas/AAAA-MM-DD.png
    crt = c["cr"].set_index("fecha")
    with open(BUILD / "destacadas.tex", "w", encoding="utf-8") as f:
        f.write("% Generado por informe/generar.py. No editar a mano.\n")
        sin_ficha = []
        for pos, (_, p_) in enumerate(top.iterrows(), start=1):
            png = AQUI / "capturas" / f"{p_['fecha']:%Y-%m-%d}.png"
            if pos == 1:                          # la primera ya tiene su bloque en informe.tex
                continue
            if not png.exists():
                quien = f", colaboración de @{p_['cuenta']}" if p_["autoria"] == "Colaboración" else ""
                titulo = re.sub(r"[^\w\s.,:;!?¡¿()«»'-]", "", p_["titulo"]).strip()
                titulo = titulo if len(titulo) <= 45 else titulo[:44].rstrip() + "…"
                sin_ficha.append(f"la {pos}.ª («{tex(titulo)}»{tex(quien)})")
                continue
            shutil.copy(png, BUILD / png.name)
            cifras = [(fmt_n(p_["visualizaciones"]), "visualizaciones")]
            if p_["fecha"] in crt.index:
                cifras[0] = (cifras[0][0], f"visualizaciones ({fmt_n(crt.loc[p_['fecha'], 'vis_fb'])} FB + {fmt_n(crt.loc[p_['fecha'], 'vis_ig'])} IG)")
            if pd.notna(p_["espectadores"]):
                cifras.append((fmt_n(p_["espectadores"]), "espectadores en Facebook"))
            cifras.append((fmt_n(p_["interacciones"]), "interacciones" + (" entre las dos redes" if p_["fecha"] in crt.index else "")))
            titulo = re.sub(r"[^\w\s.,:;!?¡¿()«»'-]", "", p_["titulo"]).strip()
            f.write("\\Needspace{9.5cm}\\vspace{1.2em}\n")
            f.write(f"{{\\sans\\scriptsize\\color{{igreen}}{pos}.ª MÁS VISTA DEL AÑO}}\\\\[-2pt]\n")
            f.write(f"{{\\medio\\color{{navy}}{tex(titulo)} ({fecha_larga(p_['fecha']).rsplit(' de ', 1)[0]})}}\\par\\vspace{{0.3em}}\n")
            f.write(f"\\noindent\\begin{{minipage}}[t]{{0.64\\linewidth}}\\vspace{{0pt}}\\includegraphics[width=\\linewidth]{{{png.name}}}\\end{{minipage}}\\hfill\n")
            f.write("\\begin{minipage}[t]{0.32\\linewidth}\\vspace{2pt}\n")
            for num, txt in cifras:
                f.write(f"\\cifra{{{num}}}{{{tex(txt)}}}\n")
            f.write("\\end{minipage}\n\n")
        if sin_ficha:
            lista = sin_ficha[0] if len(sin_ficha) == 1 else ", ".join(sin_ficha[:-1]) + " y " + sin_ficha[-1]
            f.write(f"\\begin{{nota}}Solo tienen ficha las publicaciones con captura de Meta: {lista} no la tienen.\\end{{nota}}\n")

    # ── compilar
    shutil.copy(AQUI / "informe.tex", BUILD / "informe.tex")
    shutil.copy(AQUI / "ficha_ano.png", BUILD / "ficha_ano.png")        # captura de la publicación más vista del año
    cap_mes = AQUI / "capturas" / f"{top_mes['fecha']:%Y-%m-%d}.png"    # captura de la destacada del mes, si existe
    if cap_mes.exists():
        shutil.copy(cap_mes, BUILD / "ficha_mes.png")
    else:
        (BUILD / "ficha_mes.png").unlink(missing_ok=True)
    for _ in range(3):
        res = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "informe.tex"], cwd=BUILD,
                             capture_output=True, text=True)
        if res.returncode:
            print(res.stdout[-3000:])
            sys.exit("Error de LaTeX")
    destino = SALIDA / f"Informe_redes_sociales_{MESES_LARGOS[int(mes[-2:]) - 1].capitalize()}_2026.pdf"
    shutil.copy(BUILD / "informe.pdf", destino)
    print("OK:", destino)


if __name__ == "__main__":
    main()
