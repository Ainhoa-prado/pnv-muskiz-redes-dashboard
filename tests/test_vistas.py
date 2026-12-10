"""Pruebas de humo: cada vista carga sin excepciones y las cifras clave coinciden con los datos."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = (RAIZ / "app.py").read_text(encoding="utf-8")
CORTE = FUENTE.index("pg = st.navigation")
VISTAS = ["portada", "estado_mes", "tendencia", "ritmo", "contenido_vista", "audiencia_vista"]


def ejecutar(vista):
    # Se ejecuta la vista directamente (sin navegación) desde un fichero temporal junto a app.py.
    tmp = RAIZ / "_prueba_vista.py"
    tmp.write_text(FUENTE[:CORTE] + f"\n{vista}()\n", encoding="utf-8")
    try:
        return AppTest.from_file(str(tmp), default_timeout=90).run()
    finally:
        tmp.unlink(missing_ok=True)


@pytest.mark.parametrize("vista", VISTAS)
def test_vista_sin_excepciones(vista):
    at = ejecutar(vista)
    assert not at.exception, [e.message for e in at.exception]
    assert len(at.get("plotly_chart")) >= 1


def test_estado_mes_cifras_clave():
    at = ejecutar("estado_mes")
    texto = " ".join(m.value for m in at.markdown)
    assert "2.525 cuentas alcanzadas" in texto
    assert "247 espectadores" in texto
    assert "el valor más bajo en lo que va de año" in texto


def test_portada_contenido():
    at = ejecutar("portada")
    texto = " ".join(m.value for m in at.markdown)
    assert "Redes sociales" in texto and "2.525" in texto and "685" in texto and "931" in texto
