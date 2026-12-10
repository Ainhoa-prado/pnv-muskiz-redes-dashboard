"""Genera el libro maestro .xlsx a partir de csv/."""
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
C = 'csv/'
leeme = pd.DataFrame({'Fuente única de datos · EAJ-PNV Muskiz · redes sociales': [
 'Generada el 10-12-2026 a partir de: (1) los CSV del informe previo (hasta 30-nov-2026) y (2) los CSV exportados de Meta Business Suite el 10-12-2026.',
 'Regla: cuando hay dato de Meta, manda Meta; lo previo se conserva en hojas aparte (prev_) para poder auditarlo. No se ha borrado ningún dato.',
 'Cada fila lleva su columna "origen". Las hojas "mensual" y "cruzadas" no se han recalculado (son del informe previo): el alcance mensual no se puede obtener sumando días.',
 'Comprobado: sumando el diario de cada mes salen exactamente las visualizaciones e interacciones mensuales de Instagram y las visualizaciones de Facebook (11 meses, 0 diferencias).',
 'El 10-12-2026 es un día parcial. Las horas de contenido_ig se han convertido de hora del Pacífico (la que da Meta) a hora de Madrid; la hora original queda en fecha_pacifico_original. Comprobado con 26 publicaciones: misma fecha y hora que el informe previo.',
 'En contenido_fb, las 17 publicaciones compartidas llevan las visualizaciones de Instagram y Facebook sumadas (comprobado con cruzadas.csv). Su copia en contenido_ig está marcada con copia_de_publicacion_compartida = sí y no debe contarse otra vez.',
 'Facebook: el contenido propio de Facebook se mantiene como estaba (contenido_fb); la exportación de contenido de Facebook de Meta salió vacía.',
 'Hojas: diario · contenido_ig · contenido_fb · audiencia · mensual · seguidores_fb_mensual · seguidores_ig_puntos · cruzadas · prev_contenido_ig · prev_audiencia · conciliacion']})
conc = pd.read_csv(C + '_conciliacion_diario.csv')
conc['resultado'] = conc.apply(lambda r: 'coincide al 100 %' if r.dias_distintos == 0 else 'hay diferencias', axis=1)
sheets = [('LEEME', leeme), ('diario', pd.read_csv(C + 'diario.csv')),
 ('contenido_ig', pd.read_csv(C + 'contenido_ig.csv', dtype={'id_publicacion': str})),
 ('contenido_fb', pd.read_csv(C + 'contenido_fb.csv')), ('audiencia', pd.read_csv(C + 'audiencia.csv')),
 ('mensual', pd.read_csv(C + 'mensual.csv')), ('seguidores_fb_mensual', pd.read_csv(C + 'seguidores_fb_mensual.csv')),
 ('seguidores_ig_puntos', pd.read_csv(C + 'seguidores_ig_puntos.csv')), ('cruzadas', pd.read_csv(C + 'cruzadas.csv')),
 ('prev_contenido_ig', pd.read_csv(C + 'ig_contenido_previo.csv')), ('prev_audiencia', pd.read_csv(C + 'audiencia_previa.csv')),
 ('conciliacion', conc)]
out = 'Fuente_unica_datos_redes_PNV_Muskiz.xlsx'
with pd.ExcelWriter(out, engine='openpyxl') as w:
    for n, d in sheets: d.to_excel(w, sheet_name=n, index=False)
wb = load_workbook(out)
for ws in wb:
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1B2A4A')
    ws.freeze_panes = 'A2'
    for i, col in enumerate(ws.columns, 1):
        L = max((len(str(c.value)) if c.value is not None else 0) for c in list(col)[:200])
        ws.column_dimensions[get_column_letter(i)].width = min(max(10, L + 2), 60 if ws.title != 'LEEME' else 160)
    if ws.title != 'LEEME': ws.auto_filter.ref = ws.dimensions
wb.save(out)
