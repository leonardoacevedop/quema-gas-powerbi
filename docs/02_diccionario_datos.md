# Diccionario de datos (archivos crudos)

Todos los datos de `datos/crudos_sucios/` son SINTETICOS: la operadora, los campos y los quemadores son ficticios. Los defectos son intencionales (clave en `verificacion/`, no abrir antes de practicar).
Convencion de unidades de salida: **MMpcd** (millones de pies cubicos diarios).

| Archivo | Grano | Columnas clave | Particularidades |
|---|---|---|---|
| flare_lecturas_diarias.csv | quemador x dia (2024-01-01 a 2026-11-26) | fecha_lectura, id_quemador, volumen_reportado, unidad, metodo_medicion | UTF-8, coma. ~18.6k filas |
| catalogo_instalaciones.xlsx | quemador (18) | Activo, Campo, ID Quemador, Tipo, Latitud, Longitud, Capacidad, Estado, Fecha arranque | hoja Instalaciones (encabezado no esta en la fila 1) + hoja Notas |
| eventos_quema.csv | evento de quema (~420) | folio, id_quemador, inicio, fin, duracion, causa_reportada, volumen_extra_mmpc | **Latin-1 (cp1252)**, separador `;` |
| catalogo_causas.csv | categoria de causa (7) | codigo, categoria, evitable, tipo_quema_didactico | limpio; la clasificacion rutinaria/no rutinaria es DIDACTICA, no normativa |
| balance_gas_mensual.csv | campo x mes (2024-01 a 2026-10) | gas_producido, autoconsumo, reinyeccion, entrega_ductos, quema_reportada | `;` separador, numeros como texto |
| produccion_aceite_ancho.csv | campo (matriz ancha) | un mes por columna (kbd) | requiere despivotar; fila TOTAL y nota al final |
| vnf_detecciones_sinteticas.csv | deteccion satelital nocturna | fecha_utc, lat, lon, temp_bb_k, rh_mw, cloud_mask, satelite | estructura INSPIRADA en VIIRS Nightfire, no es su formato exacto; sin id de quemador |
| henry_hub_mensual.csv | mes | mes, precio_usd_mmbtu, origen | 14 meses reales (EIA/FRED) y el resto sintetico (columna origen) |
| parametros_emision.csv | parametro | parametro, valor, unidad, estado_verificacion | varios por verificar; son supuestos didacticos |

## Relaciones previstas
`dim_quemador` 1-* `fact_lectura_diaria`, `fact_evento`, `fact_vnf` (tras asociacion espacial) · `dim_campo` 1-* `fact_balance_mensual` · `dim_calendario` 1-* todas las hechos · `dim_causa` 1-* `fact_evento`.

## Historia escondida en los datos (para encontrarla con el reporte)
- Un **compresor de recuperacion** entra en el campo Arrecife a mediados de agosto de 2025.
- El campo **Ixmaya** (sin infraestructura de ducto) sube fuerte desde marzo de 2026.
- **Nopalera** concentra causas por H2S.
- Un quemador se da de baja (30-jun-2025) y otro arranca (1-mar-2025): ausencias legitimas, no huecos.
- Hay 7 huecos silenciosos reales en las lecturas.
