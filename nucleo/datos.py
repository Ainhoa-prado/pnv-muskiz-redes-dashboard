"""Carga de la fuente única y todos los cálculos del dashboard y del informe PDF.

Este módulo no depende de Streamlit: lo usan app.py (dashboard) e informe/generar.py (PDF),
de modo que las dos salidas muestran exactamente las mismas cifras.
"""
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DATA = RAIZ / "fuente_unica" / "csv"
INICIO = pd.Timestamp("2026-01-01")
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
INTERACCIONES_IG = ["me_gusta", "comentarios", "compartidos", "guardados", "respuestas"]
PLURAL = {"Foto": "Fotos", "Reel": "Reels", "Multimedia": "Publicaciones multimedia", "Secuencia": "Secuencias", "Historia": "Historias"}
RED_N = {"IG": "Instagram", "FB": "Facebook"}
FB_SEGUIDORES_INICIO = 904   # seguidores de Facebook a 31-12-2025, según el informe de diciembre de 2025


def nombre_mes(m):
    return MESES[int(str(m)[-2:]) - 1].capitalize()


def fmt_n(x):
    return f"{x:,.0f}".replace(",", ".")


def fmt_pct(x, dec=0):
    return f"{x * 100:.{dec}f}".replace(".", ",") + " %"


def cargar(ruta=DATA):
    d = {f.stem: pd.read_csv(f, dtype={"id_publicacion": str}) for f in Path(ruta).glob("*.csv")}
    d["seguidores_ig"] = d.pop("seguidores_ig_puntos")
    d["seguidores_fb"] = d.pop("seguidores_fb_mensual")
    d["diario"]["fecha"] = pd.to_datetime(d["diario"]["fecha"])
    # Instagram: exportación de Meta (ID real). Las copias de las publicaciones compartidas IG+FB
    # se quitan aquí porque su fila de contenido_fb ya suma las dos redes.
    i = d["contenido_ig"].copy()
    i = i[i["copia_de_publicacion_compartida"] != "sí"]
    ig = pd.DataFrame({
        "id": i["id_publicacion"], "fecha": i["fecha_meta"], "mes": i["mes"],
        "lugar": i["formato"].map(lambda f: "Historia" if f == "Historia" else "Muro"),
        "formato": i["formato"], "red_medida": "IG", "cruzada": "no",
        "autoria": i["cuenta"].map(lambda c: "Propia" if c == "eajpnvmuskiz" else "Colaboración"),
        "cuenta": i["cuenta"],
        "titulo": i["titulo"].fillna("").replace("", "Esta publicación no tiene texto"),
        "visualizaciones": i["visualizaciones"], "alcance": i["alcance"], "espectadores": float("nan"),
        "interacciones": i[INTERACCIONES_IG].fillna(0).sum(axis=1), "compartidos": i["compartidos"],
        "seguidores": i["seguidores_ganados"],
    })
    c = pd.concat([ig, d["contenido_fb"].drop(columns=["origen"], errors="ignore")], ignore_index=True)
    c["fecha"] = pd.to_datetime(c["fecha"])
    for col in ("visualizaciones", "espectadores", "interacciones"):
        c[col] = pd.to_numeric(c[col], errors="coerce")
    # Periodo del análisis: 2026 (la exportación de Meta arrastra una historia del 31-12-2025).
    d["contenido"] = c[c["fecha"] >= INICIO].reset_index(drop=True)
    d["cruzadas"]["fecha"] = pd.to_datetime(d["cruzadas"]["fecha"])
    return d


def contenido_por_red(d):
    """Una fila por publicación y red: las compartidas IG+FB se separan en su parte de Facebook
    (cifras de cruzadas.csv) y su copia de Instagram (exportación de Meta). Sirve para comparar
    formatos y redes sin mezclar sumas de dos redes con cifras de una sola."""
    c = d["contenido"]
    solo = c[c["cruzada"] != "sí"]
    fb = c[c["cruzada"] == "sí"].merge(d["cruzadas"][["fecha", "vis_fb", "int_fb"]], on="fecha", how="left")
    fb = fb.assign(visualizaciones=fb["vis_fb"], interacciones=fb["int_fb"]).drop(columns=["vis_fb", "int_fb"])
    i = d["contenido_ig"]
    i = i[i["copia_de_publicacion_compartida"] == "sí"]
    copias = pd.DataFrame({
        "fecha": pd.to_datetime(i["fecha_meta"]), "mes": i["mes"], "lugar": "Muro", "formato": i["formato"],
        "red_medida": "IG", "cruzada": "sí", "autoria": "Propia", "cuenta": i["cuenta"], "titulo": i["titulo"],
        "visualizaciones": i["visualizaciones"], "alcance": i["alcance"],
        "interacciones": i[INTERACCIONES_IG].fillna(0).sum(axis=1), "seguidores": i["seguidores_ganados"]})
    return pd.concat([solo, fb, copias], ignore_index=True)


@dataclass
class Modelo:
    D: dict

    def __post_init__(self):
        D = self.D
        self.mens, self.dia, self.cont, self.cruz = D["mensual"], D["diario"], D["contenido"], D["cruzadas"]
        self.meses = sorted(self.mens["mes"].unique())
        self.ultimo, self.anterior = self.meses[-1], self.meses[-2]
        self.periodo = f"{nombre_mes(self.ultimo)} 2026"
        self.muro = self.cont[self.cont["lugar"] == "Muro"]
        self.pubs = self.muro.groupby("mes").size().reindex(self.meses, fill_value=0)
        self.por_red = contenido_por_red(D)

    # ── series mensuales
    def serie(self, red, col):
        return self.mens[self.mens["red"] == red].set_index("mes")[col].sort_index()

    def fb_netos(self):
        return self.D["seguidores_fb"].set_index("mes")["fb_netos"].astype(float)

    # ── seguidores
    def seguidores(self):
        a = self.D["audiencia"]
        seg = a[a["dimension"] == "Seguidores totales"].set_index("red")["valor"]
        si = self.D["seguidores_ig"].sort_values("fecha")
        sf = self.D["seguidores_fb"]
        return {"ig": int(seg["IG"]), "fb": int(seg["FB"]),
                "ig_inicio": int(si["seguidores"].iloc[0]), "fb_inicio": FB_SEGUIDORES_INICIO, "ig_dif": int(si["seguidores"].iloc[-1] - si["seguidores"].iloc[0]),
                "fb_altas": int(sf["fb_altas"].sum()), "fb_bajas": int(sf["fb_bajas"].sum()), "fb_netos": int(sf["fb_netos"].sum()),
                "fb_netos_mayo": int(sf.set_index("mes").loc["2026-05", "fb_netos"])}

    # ── ritmo de publicación (días completos: se excluye el día parcial)
    def ritmo(self):
        f = self.dia[self.dia["dia_parcial"] != "sí"].copy()
        f["total"] = f["ig_visualizaciones"] + f["fb_visualizaciones"]
        dias_pub = set(self.muro["fecha"]) | {x + pd.Timedelta(days=1) for x in self.muro["fecha"]}
        es = f["fecha"].isin(dias_pub)
        top20 = f.nlargest(20, "total")
        ia = self.serie("IG", "interacciones")
        xs = self.pubs.reindex(ia.index, fill_value=0).astype(float)
        return {"f": f, "es_pub": es, "dias_pub": dias_pub, "n_dias": int(es.sum()), "n_total": len(f),
                "parte_dias": es.mean(), "parte_vis": f["total"][es].sum() / f["total"].sum(),
                "med_con": float(f["total"][es].median()), "med_sin": float(f["total"][~es].median()),
                "top20_con": int(top20["fecha"].isin(dias_pub).sum()),
                "desde": f["fecha"].min(), "hasta": f["fecha"].max(),
                "pubs": xs, "int_ig": ia, "rho": xs.corr(ia, method="spearman")}

    # ── formatos (por red, sin sumar redes)
    def formatos(self, col="visualizaciones", minimo=5):
        d = self.por_red[(self.por_red["formato"] != "Sin dato") & (self.por_red["fecha"] <= pd.Timestamp(self.ultimo) + pd.offsets.MonthEnd(0))]
        d = d.assign(grupo=d["formato"].map(PLURAL) + " en " + d["red_medida"].map(RED_N))
        g = d.dropna(subset=[col]).groupby("grupo")[col].agg(["count", "median"]).sort_values("median", ascending=False)
        return g, g[g["count"] >= minimo]

    def historias(self):
        h = self.cont[(self.cont["lugar"] == "Historia")]
        h_per = h[h["mes"] <= self.ultimo]
        # Comparación dentro de la misma red: historias de Instagram frente a publicaciones en el muro de Instagram
        # (las compartidas IG+FB entran con su cifra de Instagram, no con la suma de las dos redes).
        pr = self.por_red
        m_per = pr[(pr["red_medida"] == "IG") & (pr["lugar"] == "Muro") & (pr["mes"] <= self.ultimo)]
        return {"por_mes": h.groupby("mes").size(), "n_ultimo": int((h["mes"] == self.ultimo).sum()),
                "med_hist": float(h_per["visualizaciones"].median()), "med_muro": float(m_per["visualizaciones"].median()),
                "n_hist": len(h_per), "n_muro": len(m_per)}

    # ── publicaciones compartidas IG+FB
    def cruzadas(self):
        cr = self.cruz.sort_values("fecha")
        tv, ti = cr[["vis_fb", "vis_ig"]].sum(), cr[["int_fb", "int_ig"]].sum()
        dos = cr.nlargest(2, "vis_fb")
        return {"cr": cr, "n": len(cr), "vis_fb": int(tv.vis_fb), "vis_ig": int(tv.vis_ig), "vis": int(tv.sum()),
                "int_fb": int(ti.int_fb), "int_ig": int(ti.int_ig), "p_vis_fb": tv.vis_fb / tv.sum(), "p_vis_ig": tv.vis_ig / tv.sum(),
                "p_int_fb": ti.int_fb / ti.sum(), "p_int_ig": ti.int_ig / ti.sum(),
                "ig_gana_vis": int((cr.vis_ig > cr.vis_fb).sum()), "ig_gana_int": int((cr.int_ig > cr.int_fb).sum()),
                "med_vis_fb": float(cr.vis_fb.median()), "med_vis_ig": float(cr.vis_ig.median()),
                "med_int_fb": float(cr.int_fb.median()), "med_int_ig": float(cr.int_ig.median()),
                "tasa_ig": ti.int_ig / tv.vis_ig, "tasa_fb": ti.int_fb / tv.vis_fb,
                "dos_fb": dos, "p_dos_fb": dos["vis_fb"].sum() / tv.vis_fb}

    def top(self, n=5, col="visualizaciones"):
        t = self.muro.dropna(subset=[col]).nlargest(n, col).copy()
        t["Red"] = t["cruzada"].map({"sí": "Instagram + Facebook"}).fillna(t["red_medida"].map(RED_N))
        # Las colaboraciones son publicaciones de otra cuenta en las que participa EAJ-PNV Muskiz: se indica de quién son.
        colab = t["autoria"] == "Colaboración"
        t.loc[colab, "Red"] = t.loc[colab, "Red"] + " (colab. @" + t.loc[colab, "cuenta"] + ")"
        return t

    # ── audiencia
    def audiencia(self):
        a = self.D["audiencia"]
        cats = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
        ed = a[a["dimension"] == "Edad"]
        por_red = {r: ed[ed["red"] == r].set_index("categoria")["valor"].reindex(cats) for r in ("IG", "FB")}
        ci = a[a["dimension"] == "Ciudad"]
        sx = a[a["dimension"] == "Sexo"]
        return {"cats": cats, "edad": por_red, "ciudad": ci,
                "hombres": sx[sx["categoria"] == "Hombres"].set_index("red")["valor"],
                "mujeres": sx[sx["categoria"] == "Mujeres"].set_index("red")["valor"],
                "muskiz": ci[ci["categoria"] == "Muskiz"].set_index("red")["valor"],
                "top1": {r: ci[ci["red"] == r].nlargest(1, "valor").iloc[0] for r in ("IG", "FB")}}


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
    return f"un {abs(d):.0%} {'por debajo' if d < 0 else 'por encima'} del mes típico".replace("%", " %")


def variacion(v, prev, minimo=20):
    """Variación relativa; None si la base es demasiado pequeña para un porcentaje fiable."""
    if prev is None or prev < minimo:
        return None
    return (v - prev) / prev


def indicadores_publicacion(m, mes):
    """Indicadores por publicación de un mes, como los del informe externo de diciembre de 2025.

    Ese informe daba por red: publicaciones, seguidores, promedio de alcance por
    publicación, interacciones de las publicaciones y un «engagement» que, con sus cifras, equivale a
    interacciones / (promedio de alcance por publicación × publicaciones). Aquí se calcula igual, pero solo
    con las publicaciones que tienen alcance en la exportación (las colaboraciones de otras cuentas no lo traen).
    En Facebook, el alcance por publicación es «espectadores».
    """
    pr = m.por_red
    pr = pr[(pr["lugar"] == "Muro") & (pr["mes"] == mes)]
    sg = m.seguidores()
    filas = {}
    for red, col_alc, seg in (("IG", "alcance", sg["ig"]), ("FB", "espectadores", sg["fb"])):
        x = pr[pr["red_medida"] == red]
        con = x.dropna(subset=[col_alc]) if col_alc in x else x.iloc[0:0]
        alc = con[col_alc].sum() if len(con) else 0
        filas[red] = {"publicaciones": len(x), "con_alcance": len(con), "seguidores": seg,
                      "alcance_medio": (alc / len(con)) if len(con) else None,
                      "interacciones": float(x["interacciones"].sum()) if len(x) else 0.0,
                      "engagement": (con["interacciones"].sum() / alc) if alc else None,
                      "por_semana": len(x) / (pd.Period(mes).days_in_month / 7),
                      "propias_por_semana": int((x["autoria"] == "Propia").sum()) / (pd.Period(mes).days_in_month / 7)}
    return filas
