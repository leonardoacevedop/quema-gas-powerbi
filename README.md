# Quema de gas natural en Mexico: de datos sucios a decisiones (Power BI)

Proyecto de portafolio de analitica con **Power BI** sobre quema (flaring) y venteo de gas natural: combina **cifras oficiales reales** (Banco Mundial, EIA, Pemex via reportes y prensa, EOG/NOAA) con un **conjunto sintetico deliberadamente sucio** que se limpia con Power Query y se explota en un modelo estrella, DAX y un reporte.

> Los datos de `datos/crudos_sucios/` son **ficticios**: la operadora, los campos y los quemadores no existen. Las cifras de `datos/reales/` estan transcritas con su fuente y estado de verificacion.

## Preguntas de negocio
1. Cuanto gas se quema, donde y por que causas? Cuanto es evitable?
2. Que tan lejos esta el aprovechamiento de la meta de 98%?
3. Cuanto vale el gas perdido y cuantas emisiones (CO2e) implica?
4. Funciono el proyecto de recuperacion (compresor) en el campo piloto?
5. Brecha entre lo que reporta el operador y lo que estima el satelite.

## Que demuestra
- Limpieza real con Power Query: fechas multiformato, unidades, nulos disfrazados, duplicados, codificacion Latin-1, matrices anchas, coordenadas GMS, clasificacion difusa de texto libre, asociacion espacial.
- Modelo estrella, DAX (aprovechamiento, intensidad, valor, CO2e, antes/despues), calidad de datos como pagina del reporte.
- Honestidad de datos: cada cifra real con fuente, y datos derivados/sinteticos etiquetados.

## Estructura
```
datos/reales/          cifras oficiales transcritas + instrucciones de descarga
datos/crudos_sucios/   datos sinteticos con defectos (entrada del ETL)
generador/             script reproducible (semilla fija) que crea los datos
docs/                  guia paso a paso, fuentes, diccionario, mapa de funciones
verificacion/          clave de defectos y datos limpios de referencia
powerbi/               notas y exportaciones del trabajo en el servicio web
capturas/              imagenes del resultado
```

## Reproducir los datos
```bash
pip install -r generador/requirements.txt
python3 generador/generar_datos.py
```

## Estado
- [x] Datos y guias generados
- [ ] M0-M13 de `docs/00_guia_paso_a_paso.md` (ninguno ejecutado aun; ruta solo web (Mac) en `docs/04_ruta_mac_y_nube.md`)

## Fuentes principales
Banco Mundial (Global Gas Flaring Tracker 2026), EIA (Henry Hub), EOG/Payne Institute (VIIRS Nightfire), Pemex (reportes trimestrales), IMCO, marco regulatorio CNH/CNE. Detalle en `docs/01_fuentes_oficiales.md`.

---
### English summary
Power BI portfolio project on natural-gas flaring in Mexico. It joins real, sourced figures (World Bank tracker, EIA, Pemex reports) with a reproducible synthetic dataset full of realistic defects, cleaned in Power Query and modeled with a star schema, DAX and a report. Synthetic data is fictional; every real figure carries its source and verification status.
