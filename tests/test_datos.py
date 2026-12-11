"""Pruebas de consistencia de la fuente única y de los cálculos compartidos por dashboard e informe."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from nucleo.datos import Modelo, cargar, indicadores_publicacion  # noqa: E402


@pytest.fixture(scope="module")
def m():
    return Modelo(cargar())


@pytest.mark.parametrize("red,col_m,col_d", [("IG", "visualizaciones", "ig_visualizaciones"), ("IG", "interacciones", "ig_interacciones"),
                                             ("IG", "visitas", "ig_visitas_perfil"), ("FB", "visualizaciones", "fb_visualizaciones"),
                                             ("FB", "interacciones", "fb_interacciones")])
def test_mensual_igual_a_suma_diaria(m, red, col_m, col_d):
    d = m.dia.assign(mes=m.dia["fecha"].dt.strftime("%Y-%m")).groupby("mes")[col_d].sum()
    s = m.serie(red, col_m)
    assert (s - d.reindex(s.index)).abs().sum() == 0


def test_compartidas_suman_las_dos_redes(m):
    fb = m.D["contenido_fb"].assign(fecha=lambda x: pd.to_datetime(x["fecha"]))
    x = fb[fb["cruzada"] == "sí"].merge(m.cruz, on="fecha")
    assert len(x) == len(m.cruz) == 17
    assert (x["visualizaciones"] == x["vis_fb"] + x["vis_ig"]).all()
    assert (x["interacciones"] == x["int_fb"] + x["int_ig"]).all()
    assert (m.D["contenido_ig"]["copia_de_publicacion_compartida"] == "sí").sum() == 17


def test_por_red_no_mezcla_sumas(m):
    pr = m.por_red
    fb = pr[(pr["red_medida"] == "FB") & (pr["cruzada"] == "sí")]
    assert fb["visualizaciones"].sum() == m.cruz["vis_fb"].sum()
    ig = pr[(pr["red_medida"] == "IG") & (pr["cruzada"] == "sí")]
    assert ig["visualizaciones"].sum() == m.cruz["vis_ig"].sum()


def test_sin_duplicados(m):
    assert not m.dia["fecha"].duplicated().any()
    assert not m.D["contenido_ig"]["id_publicacion"].duplicated().any()
    assert (m.cont["fecha"] >= "2026-01-01").all()


def test_seguidores_fb_altas_bajas(m):
    sf = m.D["seguidores_fb"]
    assert (sf["fb_altas"] - sf["fb_bajas"] == sf["fb_netos"]).all()


def test_cifras_clave(m):
    r = m.ritmo()
    assert r["n_dias"] == 73 and r["top20_con"] == 18 and round(r["rho"], 2) == 0.80
    c = m.cruzadas()
    assert (c["vis_fb"], c["vis_ig"], c["int_fb"], c["int_ig"]) == (79633, 64021, 627, 1543)
    _, ok = m.formatos("visualizaciones")
    assert ok.index[0] == "Secuencias en Instagram"


def test_indicadores_publicacion(m):
    b = indicadores_publicacion(m, "2026-11")
    assert b["FB"]["publicaciones"] == 0 and b["FB"]["engagement"] is None
    assert b["IG"]["publicaciones"] == 2
