"""Construye la fuente única de datos a partir de data/*.csv (informe previo)
y de los CSV exportados de Meta Business Suite (carpeta de subidas)."""
import io, re, sys
import pandas as pd

U = sys.argv[1]          # carpeta con Instagram/, Facebook Insights/, Contenido/
OUT = sys.argv[2]
PREV = "data/"
EXP = "Export Meta 10-dic-2026"
PRE = "Informe previo (hasta 30-nov)"

def serie(path):
    t = open(path, "rb").read().decode("utf-16").splitlines()[2:]
    d = pd.read_csv(io.StringIO("\n".join(t)))
    d.columns = ["fecha", "v"]
    d["fecha"] = pd.to_datetime(d["fecha"]).dt.strftime("%Y-%m-%d")
    return d.set_index("fecha")["v"]

# ---------- DIARIO ----------
old = pd.read_csv(PREV + "diario.csv").set_index("fecha")
mp = {
 "ig_visualizaciones": "Instagram/Visualizaciones", "ig_cuentas_dia": "Instagram/Alcance",
 "ig_interacciones": "Instagram/Interacciones", "ig_visitas_perfil": "Instagram/Visitas",
 "ig_clics_enlace": "Instagram/Clics en el enlace", "ig_seguidores_nuevos": "Instagram/Seguidores",
 "fb_visualizaciones": "Facebook Insights/Visualizaciones", "fb_espectadores_dia": "Facebook Insights/Espectadores",
 "fb_interacciones": "Facebook Insights/Interacciones", "fb_visitas": "Facebook Insights/Visitas",
 "fb_clics_enlace": "Facebook Insights/Clics en el enlace", "fb_seguidores_netos": "Facebook Insights/Seguidores",
}
new = pd.DataFrame({k: serie(f"{U}{v}.csv") for k, v in mp.items()})
new.index.name = "fecha"
dif = []
for c in old.columns:
    j = pd.concat([old[c], new[c]], axis=1, keys=["a", "b"]).dropna()
    dif.append((c, len(j), int((j.a != j.b).sum())))
diario = new.copy()
diario["origen"] = [PRE if f <= "2026-11-30" else EXP for f in diario.index]
diario["dia_parcial"] = ["sí" if f == "2026-12-10" else "no" for f in diario.index]
diario = diario.reset_index()

# ---------- CONTENIDO IG (Meta, con ID real) ----------
h = pd.read_csv(U + "Contenido/Dec-31-2025_Dec-09-2026_1172468591852708.csv", encoding="utf-8-sig")
p = pd.read_csv(U + "Contenido/Dec-31-2025_Dec-09-2026_4635248986750152.csv", encoding="utf-8-sig")
m = pd.concat([h, p], ignore_index=True)
m["dt_pacifico"] = pd.to_datetime(m["Hora de publicación"], format="%m/%d/%Y %H:%M")
# Las fechas de Meta están en hora del Pacífico; el informe trabaja en hora de Madrid.
m["dt"] = m["dt_pacifico"].dt.tz_localize("America/Los_Angeles", ambiguous="NaT", nonexistent="shift_forward").dt.tz_convert("Europe/Madrid").dt.tz_localize(None)
fmt = {"Historia de Instagram": "Historia", "Secuencia de Instagram": "Secuencia",
       "Reel de Instagram": "Reel", "Imagen de Instagram": "Foto"}
ci = pd.DataFrame({
 "id_publicacion": m["identificador de la publicación"].astype("int64").astype(str),
 "fecha_meta": m.dt.dt.strftime("%Y-%m-%d"),
 "hora_meta": m.dt.dt.strftime("%H:%M"),
 "fecha_pacifico_original": m.dt_pacifico.dt.strftime("%Y-%m-%d %H:%M"),
 "mes": m.dt.dt.strftime("%Y-%m"),
 "formato": m["Tipo de publicación"].map(fmt),
 "cuenta": m["Nombre de usuario de la cuenta"],
 "titulo": m["Descripción"].fillna("").str.replace(r"\s+", " ", regex=True).str.strip(),
 "duracion_s": m["Duración (segundos)"],
 "enlace": m["Enlace permanente"],
 "visualizaciones": m["Visualizaciones"], "alcance": m["Alcance"],
 "me_gusta": m["Me gusta"], "compartidos": m["Veces que se ha compartido"],
 "comentarios": m["Comentarios"], "guardados": m["Veces guardado"],
 "respuestas": m["Respuestas"], "navegacion": m["Navegación"],
 "visitas_perfil": m["Visitas al perfil"], "clics_enlace": m["Clics en el enlace"],
 "toques_stickers": m["Toques en stickers"], "seguidores_ganados": m["Seguidores"],
 "origen": EXP,
})
# Publicaciones compartidas en Instagram y Facebook: en contenido_fb la fila lleva las visualizaciones
# de las dos redes sumadas (comprobado: vis_fb + vis_ig de cruzadas.csv = visualizaciones de esa fila).
# La copia de Instagram de cada una se marca para no contarla dos veces.
cr = pd.read_csv(PREV + "cruzadas.csv")
ci["copia_de_publicacion_compartida"] = "no"
for _, r in cr.iterrows():
    cand = ci[(ci.formato != "Historia") & (ci.visualizaciones == r.vis_ig) & (ci.copia_de_publicacion_compartida == "no")]
    cand = cand[(pd.to_datetime(cand.fecha_meta) - pd.Timestamp(r.fecha)).abs() <= pd.Timedelta(days=45)]
    if len(cand) >= 1:
        ci.loc[cand.index[0], "copia_de_publicacion_compartida"] = "sí"
print("copias IG de publicaciones compartidas:", (ci.copia_de_publicacion_compartida == "sí").sum(), "de", len(cr))
ci = ci.sort_values(["fecha_meta", "hora_meta"], ascending=False).reset_index(drop=True)

# ---------- CONTENIDO previo (IG y FB) ----------
cp = pd.read_csv(PREV + "contenido.csv")
cp["origen"] = PRE
cp_ig = cp[cp.red_medida == "IG"].copy()
k = set(zip(m["Visualizaciones"], m["Alcance"].fillna(-1)))
cp_ig["encontrada_en_meta"] = [("sí" if (a, b) in k else "no") for a, b in zip(cp_ig.visualizaciones, cp_ig.alcance.fillna(-1))]
cf = cp[cp.red_medida == "FB"].copy()

# ---------- AUDIENCIA ----------
def num(s):
    return float(str(s).replace("%", "").replace(" ", "").replace(",", "."))
rows = []
t = open(U + "Instagram/Audiencia.csv", "rb").read().decode("utf-16").splitlines()
rows.append(("IG", "Seguidores totales", "", 685.0))
sec = None
for l in t:
    l = l.strip()
    if "por sexo y edad" in l: sec = "ed"; continue
    if "ciudades principales" in l and l.startswith('"Seguidores'): sec = "ci"; continue
    if "países principales" in l and l.startswith('"Seguidores'): sec = "pa"; continue
    cells = [c.strip('"') for c in l.split('",')] if l else []
    parts = re.findall(r'"([^"]*)"', l)
    if not parts or parts[0] in ("Edad", "Ciudades principales", "Países principales"): continue
    if sec == "ed" and len(parts) == 3:
        rows.append(("IG", "Edad", parts[0], num(parts[1]) + num(parts[2])))
        rows.append(("IG", "Edad y sexo · Mujeres", parts[0], num(parts[1])))
        rows.append(("IG", "Edad y sexo · Hombres", parts[0], num(parts[2])))
    elif sec == "ci" and len(parts) == 2: rows.append(("IG", "Ciudad", parts[0], num(parts[1])))
    elif sec == "pa" and len(parts) == 2: rows.append(("IG", "País", parts[0], num(parts[1])))
t = open(U + "Facebook Insights/Audiencia.csv", "rb").read().decode("utf-16").splitlines()
blk = [re.findall(r'"([^"]*)"', l) for l in t if l.strip()]
i = 0
while i < len(blk):
    b = blk[i]
    if b == ["Edad y sexo"]:
        i += 2
        while i < len(blk) and len(blk[i]) == 3:
            rows.append(("FB", "Edad", blk[i][0], num(blk[i][1]) + num(blk[i][2])))
            rows.append(("FB", "Edad y sexo · Hombres", blk[i][0], num(blk[i][1])))
            rows.append(("FB", "Edad y sexo · Mujeres", blk[i][0], num(blk[i][2]))); i += 1
        continue
    if b in (["Ciudades principales"], ["Países principales"]) or (len(b) == 1 and b[0] in ("Países principales",)):
        pass
    if i + 1 < len(blk) and len(blk[i]) == 10 and len(blk[i + 1]) == 10:
        dim = "Ciudad" if "Bilbao" in blk[i] else "País"
        for a, v in zip(blk[i], blk[i + 1]): rows.append(("FB", dim, a, num(v)))
        i += 2; continue
    i += 1
ad = pd.DataFrame(rows, columns=["red", "dimension", "categoria", "valor"])
NOMBRES = {"Musques": "Muskiz", "Santurce-Antiguo": "Santurtzi", "Baracaldo": "Barakaldo",
           "Galdácano": "Galdakao", "Éibar": "Eibar"}
ad["categoria"] = ad["categoria"].replace(NOMBRES)
sx = ad[ad.dimension.str.startswith("Edad y sexo")].groupby(["red", "dimension"]).valor.sum().reset_index()
tot = sx.groupby("red").valor.transform("sum")
sx["categoria"] = sx.dimension.str.split("· ").str[1]; sx["valor"] = (sx.valor / tot * 100).round(1); sx["dimension"] = "Sexo"
ad = pd.concat([ad[~ad.dimension.str.startswith("Edad y sexo")].assign(valor=lambda x: x.valor), sx[["red","dimension","categoria","valor"]]], ignore_index=True)
ad.loc[ad.dimension == "Seguidores totales", "valor"] = ad.loc[ad.dimension == "Seguidores totales", "valor"]
ad = pd.concat([ad, pd.DataFrame([("FB", "Seguidores totales", "", 931.0)], columns=ad.columns)], ignore_index=True)
ad["origen"] = EXP + " (seguidores FB totales: informe previo)"
ad_prev = pd.read_csv(PREV + "audiencia.csv")

# ---------- guardar ----------
hojas = {
 "diario": diario, "contenido_ig": ci, "contenido_fb": cf,
 "audiencia": ad, "mensual": pd.read_csv(PREV + "mensual.csv").assign(origen=PRE),
 "seguidores_fb_mensual": pd.read_csv(PREV + "seguidores_fb.csv").assign(origen=PRE),
 "seguidores_ig_puntos": pd.read_csv(PREV + "seguidores_ig.csv"),
 "cruzadas": pd.read_csv(PREV + "cruzadas.csv").assign(origen=PRE),
 "ig_contenido_previo": cp_ig, "audiencia_previa": ad_prev,
}
import os
os.makedirs(OUT, exist_ok=True)
for n, d in hojas.items(): d.to_csv(f"{OUT}/{n}.csv", index=False, encoding="utf-8")
pd.DataFrame(dif, columns=["columna", "dias_comparados", "dias_distintos"]).to_csv(f"{OUT}/_conciliacion_diario.csv", index=False)
print({n: len(d) for n, d in hojas.items()}); print(dif)
print(ad.groupby(["red", "dimension"]).size().to_string())
print("IG previo encontrado en Meta:", (cp_ig.encontrada_en_meta == "sí").sum(), "de", len(cp_ig))
