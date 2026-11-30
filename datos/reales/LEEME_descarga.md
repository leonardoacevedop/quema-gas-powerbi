# Datos reales: que hay aqui y que debes descargar tu

Este repo NO redistribuye los archivos oficiales grandes. Descargalos desde tu navegador y guardalos en `datos/reales/descargas/` (carpeta ignorada por git).

## A. Descargas oficiales (manuales)
| # | Archivo | Fuente | URL |
|---|---|---|---|
| 1 | Flare volume and intensity estimates by economy, 2012-2025 (xlsx) | Banco Mundial GFMR | https://thedocs.worldbank.org/en/doc/b34e0c054bb3fe3695e70154c28eef3f-0400072026/related/Flare-volume-and-intensity-estimates-2012-2025.xlsx |
| 2 | Flare volume estimates by individual flare location, 2012-2025 (xlsx) | Banco Mundial GFMR | https://thedocs.worldbank.org/en/doc/b34e0c054bb3fe3695e70154c28eef3f-0400072026/related/Flare-Volume-Estimates-by-individual-Flare-Location-2012-2025.xlsx |
| 3 | Henry Hub spot mensual (boton "Download Data (XLS File)") | EIA | https://www.eia.gov/dnav/ng/hist/rngwhhdm.htm |
| 4 | Annual gas flared volume por sitio (xlsx/kml) | EOG, Colorado School of Mines | https://eogdata.mines.edu/products/vnf/global_gas_flare.html (puede pedir cuenta gratuita) |

Pagina de datos del Banco Mundial: https://www.worldbank.org/en/programs/gasflaringreduction/global-flaring-data
(Los enlaces 1 y 2 salen de esa pagina; si cambian, reentra a ella.)

## B. Cifras reales transcritas (en esta carpeta)
Transcritas a mano desde reportes y prensa; **cada fila trae fuente, URL y estado de verificacion**. Son secundarias salvo que digan lo contrario: verificalas contra el reporte original de Pemex antes de publicar conclusiones.
- `pemex_quema_trimestral.csv` - gas asociado enviado a la atmosfera por trimestre.
- `pemex_anual.csv` - 2024-2025 de quema y produccion de gas 2011-2025.
- `pemex_serie_historica_imco_grafica.csv` - serie leida de una grafica; **contiene conflictos a propósito** (ejercicio de reconciliacion).
- `banco_mundial_indicadores.csv` - indicadores del Tracker 2026; las filas `derivado` son calculos propios, no publicados.

## Nota de alcance
Pemex reporta solo gas **asociado**; el Banco Mundial estima por satelite todo el flaring del pais. Por eso las cifras no son directamente comparables (ver docs/01_fuentes_oficiales.md).
