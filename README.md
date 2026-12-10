# Dashboard de redes · EAJ-PNV Muskiz

Aplicación Streamlit con las 7 páginas del dashboard (Resumen, Evolución, Actividad, Instagram, Facebook, Contenido, Audiencia).
Lee los CSV de `data/`. Para actualizar cada mes: sustituye los CSV (mismas columnas) y haz commit; Streamlit Cloud se redespliega solo.

## Probar en local
    pip install -r requirements.txt
    streamlit run app.py

## Publicar gratis (Streamlit Community Cloud)
1. Crea un repositorio en GitHub (puede ser privado) y sube estos ficheros: `app.py`, `requirements.txt` y la carpeta `data/`.
2. Entra en https://share.streamlit.io con tu cuenta de GitHub > Create app > elige el repositorio, la rama y `app.py` > Deploy.
3. Comparte el enlace que te da. Para que solo entren personas concretas, Settings > Sharing de la app.
