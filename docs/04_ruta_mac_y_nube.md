# Ruta del proyecto: solo servicio web de Power BI (Mac, sin Desktop)

Decision de INGE (2026-11-27): todo el proyecto se hace **en la nube**, en app.powerbi.com desde el navegador del Mac. No se usa Power BI Desktop, maquinas virtuales ni PC en la nube.

## Alcance en la web (segun documentacion de Microsoft)
- Crear modelos semanticos importados desde mas de 100 conectores, con **Transformar datos** (Power Query en la web).
- Editar el modelo: relaciones, medidas DAX, RLS.
- Crear y publicar reportes, apps, scorecards (segun licencia).

## Salvedades a validar en el tenant escolar
- Hay reportes de que "Transformar datos" puede no aparecer si el admin tiene ajustes deshabilitados.
- La subida de archivos locales puede aceptar uno a la vez.
- El M personalizado largo es limitado en la web: las funciones M de la guia se sustituyen por pasos de interfaz o se simplifican.
- No hay .pbip/PBIR/Git en esta ruta: el entregable de portafolio son capturas, el modelo y reporte en el servicio, y los archivos del repo.

## Primera prueba (10 min)
1. app.powerbi.com > Crear > Obtener datos > subir `datos/crudos_sucios/flare_lecturas_diarias.csv`.
2. Elegir **Transformar datos** y confirmar que abre el editor de Power Query.
3. Captura de lo que aparezca. Cualquier bloqueo se anota aqui.

## Resultado de la prueba (2026-11-27)
- Power Query web SI abre en el tenant escolar (Crear > Obtener datos > Texto o CSV).
- Falla "Subir archivo": `Error al crear la sesion de carga. Error: "Quota limit reached"` con flare_lecturas_diarias.csv (892 KB, el tamano no es la causa).
- Hipotesis (no confirmada): Power Query Online guarda el archivo subido en el OneDrive personal de la cuenta; si la cuenta escolar no tiene OneDrive o su cuota esta llena, falla.
- Alternativas a probar, en orden: (1) revisar OneDrive de la cuenta escolar; (2) workspace > Nuevo elemento > Modelo semantico > CSV > Subir archivo; (3) publicar los CSV en un repo publico de GitHub y usar el conector Web con la URL raw (sin OneDrive).
