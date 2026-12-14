# Auditoría de datos, dashboard e informe · noviembre 2026

Revisión del 11 de diciembre de 2026 sobre el repositorio `pnv-muskiz-redes-dashboard` (rama `main`, commit `e4ac392`), la fuente única (`fuente_unica/csv` y el `.xlsx`), el informe PDF de noviembre (`Informe_redes_sociales_Noviembre_2026_LaTeX_actualizado.pdf`) y el informe de BIOK de diciembre de 2025.

Cada hallazgo se ha comprobado recalculando la cifra con el código y los CSV. Las pruebas automáticas que lo fijan están en `tests/test_datos.py`.

## 1. Resultado en una frase

Los datos de partida son correctos y coherentes. El dashboard tenía **un error de método importante** (la comparación de formatos mezclaba sumas de dos redes con cifras de una sola) y varios textos ambiguos. El PDF **no salía del mismo código que el dashboard**: usaba gráficos distintos (líneas en lugar de barras, un top 10 que no existe en el dashboard) y cifras calculadas con una versión anterior de los datos.

## 2. Fuentes de datos

| Comprobación | Resultado |
|---|---|
| Resúmenes mensuales frente a la suma del diario (IG: visualizaciones, interacciones, visitas, clics, seguidores nuevos; FB: visualizaciones, interacciones, visitas, clics), 11 meses | 0 diferencias |
| Días duplicados en el diario / IDs duplicados en el contenido de Instagram | Ninguno |
| Las 17 publicaciones compartidas: fila de Facebook = cifra de FB + cifra de IG | Se cumple en las 17, en visualizaciones y en interacciones |
| Copias de Instagram de las compartidas marcadas para no contarlas dos veces | 17 de 17 |
| Altas − bajas de Facebook = netos | Se cumple en los 11 meses |
| `datos/fuente_unica_csv` (carpeta del proyecto) frente a `fuente_unica/csv` (repo) | Idénticos, igual que el `.xlsx` |
| `streamlit/data`, `informe/looker` (carpeta del proyecto) y `data/` (repo) | Idénticos entre sí, pero son la **versión anterior** («informe previo»). El dashboard publicado ya no los lee |

**Discrepancias y avisos de datos**

1. **Seguidores de Facebook: 904 → 931 (+27) frente a +36 de altas netas.** BIOK daba 904 a 31-12-2025; Meta da 931 hoy, pero la suma mensual de altas − bajas es +36. Faltan 9 seguidores que Meta no explica (probablemente cuentas desactivadas o eliminadas, que no cuentan como «bajas»). *Metodología:* mostrar las dos cifras y no presentar +36 como el crecimiento del total. Corregido en dashboard y PDF.
2. **Columna mal nombrada:** `diario.fb_seguidores_netos` contiene altas brutas, no netos (en enero suma 4 = altas; los netos son 3). No la usa ningún cálculo. *Recomendación:* renombrarla a `fb_seguidores_altas` en el próximo `construir.py`.
3. **Publicación compartida «Presupuestos 2026» (resuelto el 14-12-2026: es del 12/02).** Antes figuraba con fecha 14/03. Su copia en Instagram se ha emparejado, por tener las mismas 2.853 visualizaciones, con la publicación de Instagram del **12/02** («Muskiz ya tiene Presupuestos para 2026»). Si la fecha real de la compartida es el 12/02, febrero tendría 6 publicaciones en el muro y marzo 15 (hoy 5 y 16). El resto de conclusiones no cambia.
4. **Interacciones de Instagram por publicación:** la exportación (me gusta + comentarios + compartidos + guardados + respuestas) da un 3 % menos que la ficha de Meta (1.495 frente a 1.543 en las 17 compartidas; Meta suma también otras acciones). Afecta por igual a todas las publicaciones de Instagram; no cambia ninguna conclusión.
5. **Día parcial:** el 10-12-2026 está incompleto. Ahora se excluye de los cálculos diarios (antes contaba como día «sin publicación»).
6. **Una historia del 31-12-2025** entraba en el contenido «de 2026». Ahora se filtra.

## 3. Dashboard: errores encontrados y corregidos

| # | Dónde | Problema | Gravedad | Corrección |
|---|---|---|---|---|
| 1 | Contenido · «Mejor formato» y gráfico de formatos | Las 17 compartidas se contaban como «Reels/Multimedia **en Facebook**» con las visualizaciones de **las dos redes sumadas**. Resultado: «Reels en Facebook, 5.129» aparecía como mejor formato. Separando cada red, Facebook sin compartidas tiene solo 4 publicaciones y el mejor formato es **Secuencias en Instagram (3.155)** | Alta | Nueva tabla `contenido_por_red`: cada compartida aporta su parte de FB (cruzadas.csv) y su copia de IG (exportación de Meta) |
| 2 | Inicio y Audiencia · seguidores de Facebook | «931 ▲ +36 en lo que va de año»: +36 son altas netas, no la variación del total (+27) | Media | «+36 netos ene–nov» y nota con la diferencia 904 → 931 |
| 3 | Inicio · píldoras de seguidores | Siempre verdes y con ▲, aunque la cifra fuera negativa | Baja | Color y flecha según el signo |
| 4 | Contenido · historia frente a muro | Comparaba historias (solo IG) con publicaciones del muro que suman IG+FB | Media | Historias de IG frente a muro de IG: 140 frente a 2.192 (unas 16 veces) |
| 5 | Contenido · periodo | Mezclaba diciembre (parcial) con el periodo del informe (hasta noviembre) | Baja | Contenido y formatos de enero a noviembre, indicado en pantalla |
| 6 | Ritmo | Incluía el día parcial 10-12 en las medianas | Baja | Se excluye; se indica en el texto |
| 7 | Tendencia, Ritmo, Contenido | «Reacciones» para lo que Meta llama «interacciones» (en Meta las reacciones son solo una parte) | Baja | «Interacciones» en todas las vistas |
| 8 | Audiencia | «Edad más habitual: 45 a 64 años»: en Facebook el tramo más habitual es 65+ (28 %) | Baja | «Seguidores de 45 a 64 años» y texto «algo más de la mitad» |
| 9 | Estado del mes | Flechas ▲ en cifras sin variación (seguidores nuevos, altas/bajas) | Baja | Sin flecha |
| 10 | Top 5 | No avisaba de que las compartidas suman dos redes | Baja | Nota bajo la tabla y etiqueta «Instagram + Facebook» |

Comprobado sin cambios: filtros de mes y red de «Estado del mes», tarjetas KPI (variación solo con base ≥ 20), avisos por percentiles, pestañas de Tendencia, mapa y ranking de ciudades, expander con todas las publicaciones y sus filtros.

## 4. Informe PDF: cifras y afirmaciones

| Afirmación del PDF anterior | Comprobación con la fuente única | Estado |
|---|---|---|
| 71 días con publicación (o el siguiente) | 73 | Corregido |
| reúnen el 69 % de las visualizaciones | 68 % | Corregido |
| mediana de un día sin publicación: 165 | 168 (días completos) | Corregido |
| historia típica 141; muro 2.269 | 140; muro de Instagram 2.192 (comparación dentro de la misma red) | Corregido |
| «37 comentarios» de la presentación de la candidata | No está en los datos (la exportación de IG da 27; FB no trae comentarios) | Eliminado |
| «De las diez más vistas, siete son propias…» (top 10) | El dashboard muestra un top 5, no un top 10 | Sustituido por la tabla del top 5 del dashboard |
| «La más vista… 32.582 visualizaciones» | Correcto, pero es la suma de FB (26.223) e IG (6.359) | Aclarado |
| «11 seguidores atribuidos» | Correcto, son seguidores en Instagram | Aclarado |
| Facebook +36 netos | Correcto como altas − bajas; el total solo sube +27 | Añadida la nota |
| Resto (alcances, interacciones, 2,8 veces, −69 %, 0,80, reparto 55/45 y 29/71, 9 de 17, 52 %, 2,4 % frente a 0,8 %, audiencia) | Coinciden | Sin cambios |

Los gráficos del PDF anterior no salían del dashboard (líneas mensuales, «¿Qué días llegamos a más gente?», top 10, fichas con capturas). Ahora **todas las cifras y los gráficos se generan con el mismo código que el dashboard** (`nucleo/datos.py` y `nucleo/figuras.py`), y el script del informe comprueba las afirmaciones cualitativas («octubre es el segundo peor mes», «Instagram supera a Facebook en interacciones en las 17»...) y se detiene si dejan de ser ciertas.

## 5. Comparación con BIOK (informe de diciembre de 2025)

| Indicador de BIOK | Cómo lo calculaba | Equivalente actual | Valoración |
|---|---|---|---|
| Publicaciones del mes (8 y 8) | Publicaciones en el muro por red | Publicaciones en el muro por red y **por semana** | Se mantiene; se añade la comparación con la meta propuesta de 3/semana |
| Seguidores (904 FB, 582 IG) | Total en la fecha | Total y crecimiento; en FB, altas y bajas | Mejor: se separan altas y bajas (BIOK no lo hacía) |
| Promedio alcance/post (1.319 FB, 566 IG) | Alcance de las publicaciones ÷ número | Recalculado en «Estado del mes» | **Faltaba.** Añadido como referencia |
| Engagement (32,38 FB, 5,32 IG) | Reconstruido: interacciones ÷ (promedio de alcance × publicaciones). 241 ÷ (566 × 8) = 5,32 %; 3.416 ÷ (1.319 × 8) = 32,4 % | Recalculado en «Estado del mes» | **Faltaba.** Añadido, con aviso: con 1-2 publicaciones al mes varía mucho |
| Interacciones FB (3.416) | Reacciones 405 + comentarios 11 + compartidos 38 + **clics 2.962** | Interacciones de Meta (sin clics) | **Desviación de BIOK:** sus «clics» no son clics en enlaces (Meta da 0) e inflan la cifra. No comparable; la metodología actual es la correcta |
| Impresiones / visualizaciones | Total del mes | Visualizaciones mensuales | Equivalente |
| Línea diaria con días de publicación | Gráfico | «Ritmo» (con conclusiones cuantificadas) | Mejor |
| Demografía (país, ciudad; edad y sexo en IG) | Tablas y anillos | Edad y sexo en las dos redes, ciudad y mapa | Mejor; el país no aporta (93-94 % España) |
| Publicación destacada con captura | Captura de Meta | Top 5 y texto | Pendiente: añadir capturas exige descargarlas de Meta cada mes |
| Ratios diarios (reacciones/día, seguidores/día) | Medias por día | No se usan | Con 1-2 publicaciones a la semana una media diaria dice poco. No se adoptan |

**¿Es correcta la metodología actual?** Sí, con los ajustes de este informe. Es más rigurosa que la de BIOK en dos puntos (no mezcla clics con interacciones y separa altas y bajas), y ahora recupera los dos indicadores de BIOK que faltaban (alcance medio por publicación y engagement) como referencia.

## 6. ¿Aportan valor las métricas?

- **Sí, y son las que deciden:** alcance mensual por red, publicaciones por semana, días con publicación frente al alcance, formato por red y reparto IG/FB de las compartidas. Llevan directamente a las tres decisiones del informe.
- **Con cautela:** la correlación publicaciones-interacciones (11 meses) y el engagement mensual estilo BIOK (muy pocas publicaciones).
- **Poco útiles:** clics en el enlace (0-12 al mes) y el país de la audiencia.

## 7. Pendiente (no se ha podido cerrar sin acceso a Meta)

1. ~~Confirmar la fecha de la publicación compartida «Presupuestos 2026»~~. Resuelto el 14-12-2026: es del 12/02 (lo confirma la exportación de Instagram y la autora). Corregida en `contenido_fb.csv` y `cruzadas.csv`; febrero pasa a 6 publicaciones en el muro y marzo a 15, y el ritmo queda en 74 días con publicación (69 % de las visualizaciones, correlación 0,78).
2. Comprobar en Meta si los 9 seguidores de Facebook que faltan son cuentas desactivadas.
3. Renombrar `fb_seguidores_netos` en `construir.py` cuando se regeneren los datos.
4. Borrar las copias antiguas de la carpeta del proyecto (`streamlit/`, `informe/looker/`), que ya no reflejan el dashboard publicado.
