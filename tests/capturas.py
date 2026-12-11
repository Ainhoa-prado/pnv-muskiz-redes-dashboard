"""Arranca la app, recorre las 5 vistas en escritorio y móvil, guarda capturas y falla si hay errores.

Uso: python tests/capturas.py [carpeta_salida]
Variable opcional CHROME_PATH para usar un Chrome ya instalado.
"""
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "capturas")
PUERTO = 8599
VISTAS = [("inicio", ""), ("estado", "estado"), ("tendencia", "tendencia"), ("ritmo", "ritmo"),
          ("contenido", "contenido"), ("audiencia", "audiencia")]
ANCHOS = {"escritorio": 1280, "movil": 420}


def esperar_servidor():
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://localhost:{PUERTO}/_stcore/health", timeout=2)
            return
        except Exception:
            time.sleep(1)
    raise RuntimeError("La app no arrancó a tiempo")


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    srv = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
         "--server.port", str(PUERTO), "--browser.gatherUsageStats", "false"], cwd=RAIZ)
    fallos = []
    try:
        esperar_servidor()
        with sync_playwright() as p:
            kw = {"executable_path": os.environ["CHROME_PATH"], "args": ["--no-sandbox"]} if os.environ.get("CHROME_PATH") else {}
            b = p.chromium.launch(**kw)
            for disp, ancho in ANCHOS.items():
                pg = b.new_page(viewport={"width": ancho, "height": 900})
                errores = []
                pg.on("pageerror", lambda e: errores.append(str(e)))
                for nombre, ruta in VISTAS:
                    pg.goto(f"http://localhost:{PUERTO}/{ruta}")
                    pg.wait_for_selector("h1, .cab", timeout=40000)
                    pg.wait_for_timeout(3500)
                    if pg.locator('[data-testid="stException"]').count():
                        fallos.append(f"{nombre} ({disp}): excepción de Streamlit visible")
                    # La página no debe desbordarse en horizontal
                    if pg.evaluate("document.documentElement.scrollWidth > window.innerWidth + 2"):
                        fallos.append(f"{nombre} ({disp}): desbordamiento horizontal")
                    # Streamlit hace scroll en un contenedor interno: se agranda la ventana a la altura real del contenido
                    alto = pg.evaluate("document.querySelector('[data-testid=\"stMain\"]').scrollHeight")
                    pg.set_viewport_size({"width": ancho, "height": min(int(alto) + 60, 6000)})
                    pg.wait_for_timeout(1500)
                    pg.screenshot(path=str(SALIDA / f"{nombre}_{disp}.png"))
                    pg.set_viewport_size({"width": ancho, "height": 900})
                fallos += [f"{disp}: error de página: {e}" for e in errores]
            b.close()
    finally:
        srv.terminate()
    if fallos:
        print("FALLOS:\n- " + "\n- ".join(fallos))
        sys.exit(1)
    print(f"OK: {len(VISTAS) * len(ANCHOS)} capturas en {SALIDA}")


if __name__ == "__main__":
    main()
