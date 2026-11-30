# Fuentes oficiales y como se usan

Estado de verificacion: consultadas el 2026-11-27. Las cifras de prensa son secundarias.

## Medicion global (satelite)
- **Banco Mundial, Global Gas Flaring Tracker 2026 (datos 2025)**: 167 bcm quemados, el nivel mas alto desde 2019; Mexico +28% (+2.1 bcm) e intensidad de 11.3 a 15.4 m3/bbl. https://www.worldbank.org/en/programs/gasflaringreduction/publication/2026-global-gas-flaring-tracker-report
- **Excel oficiales** (volumen por pais y por sitio, 2012-2025): ver `datos/reales/LEEME_descarga.md`.
- **EOG / Payne Institute (Colorado School of Mines), VIIRS Nightfire**: deteccion nocturna de flares y volumenes anuales por sitio. https://eogdata.mines.edu/products/vnf/ (registro gratuito).

## Mexico (reporte del operador y regulacion)
- **Pemex**: reporta trimestralmente el gas natural enviado a la atmosfera. Una presentacion de resultados 2026 advierte que lo reportado es solo gas asociado y que el no asociado quemado no se mide ni se reporta (https://energiaadebate.com/wp-content/uploads/2026/08/Resultados-Pemex-2026_compressed.pdf). Esto explica parte de la brecha con el satelite.
- **IMCO, "Pemex en la mira"** (4T2025 y 3T2026): series de produccion y envio a la atmosfera.
- **Marco regulatorio**: desde 2009 la CNH regulo evitar/reducir quema y venteo; en 2016 pasaron a disposiciones de **aprovechamiento** de gas asociado (programas PAGNA por asignacion y meta de aprovechamiento, citada como 98%). La Ley de la CNE crea la Comision Nacional de Energia, que sustituye a CNH y CRE. Ver https://flaringventingregulations.worldbank.org/mexico y el articulo de Redalyc https://www.redalyc.org/journal/427/42771668017/42771668017.pdf
- **Pendiente de verificar**: texto vigente de las disposiciones tecnicas tras la transicion CNH a CNE, y si la meta de 98% aplica asi a todos los operadores.

## Precios
- **EIA, Henry Hub spot mensual** https://www.eia.gov/dnav/ng/hist/rngwhhdm.htm (FRED replica la serie: MHHNGSP).

## Hipotesis de analisis que habilita la mezcla real+sintetico
1. **Brecha reportado vs satelite**: Pemex 2025 = 446 MMpcd = 4.6 bcm/ano (446 x 28,316.85 m3 x 365); Banco Mundial estima para Mexico ~9.6 bcm (derivado de +2.1 bcm = +28%). Razon ~2.1x. No es comparable 1:1 (alcance distinto: asociado vs total, todos los operadores), pero es el hallazgo central del caso.
2. **Intensidad de quema** (m3/bbl) como KPI de eficiencia, con Mexico ~15.4 vs ~5.4 global.
3. **Valor del gas perdido**: volumen x poder calorifico x Henry Hub.
4. **Efecto de un proyecto** (compresor de recuperacion en el campo sintetico Arrecife) antes/despues.
