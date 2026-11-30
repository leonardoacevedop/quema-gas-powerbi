# Guia paso a paso (Power BI)

> **Ruta: solo servicio web de Power BI (app.powerbi.com) desde Mac.** Ver `docs/04_ruta_mac_y_nube.md`. Donde la guia diga "Desktop", usa el editor del servicio; el M personalizado se sustituye por pasos de interfaz.

Convenciones: **CAPTURA** = envia captura del resultado para validar antes de seguir. Todo codigo M/DAX de esta guia esta marcado **no ejecutado en Power BI** hasta que lo probemos juntos. Los menus pueden variar por version: si algo no coincide, manda captura.

Arquitectura de consultas (se mantiene en todo el proyecto):
`raw_*` (importacion sin tocar, carga deshabilitada) -> `stg_*` (limpieza, referencia a raw) -> `dim_*` / `fact_*` (modelo).

---
## M0. Preparacion en la web (15 min)
1. Entra a app.powerbi.com con tu cuenta escolar. Abre tu perfil y anota el **tipo de licencia** (Free / Pro / Premium Per User / Trial). **CAPTURA**.
2. Crea el workspace `Quema_Gas_PBI` (Workspaces > Nuevo workspace). Si no puedes, trabaja en "Mi workspace".
3. Prueba de 10 min: Crear > Obtener datos > subir `flare_lecturas_diarias.csv` > **Transformar datos**. **CAPTURA**.
**Entregable:** licencia identificada y confirmado si Power Query web esta disponible.

## M1. Datos reales (15 min)
Sigue `datos/reales/LEEME_descarga.md`: descarga los 3-4 archivos a `datos/reales/descargas/`. **CAPTURA** de la carpeta con los archivos.

## M2. Importar los datos sucios y perfilarlos (45 min)
1. Crear > Obtener datos > sube `flare_lecturas_diarias.csv` > **Transformar datos**.
2. En el editor, activa Calidad, Distribucion y Perfil de columna (Vista) y, si la opcion existe, perfilado sobre todo el conjunto de datos.
3. Importa igual los demas archivos. Atencion:
   - `eventos_quema.csv`: origen de archivo **1252 (Europa occidental/Latin-1)** y delimitador **punto y coma**.
   - `balance_gas_mensual.csv`: delimitador punto y coma.
   - `catalogo_instalaciones.xlsx`: elige la hoja Instalaciones y mira donde queda el encabezado.
4. Renombra cada consulta con prefijo `raw_` y **desmarca "Habilitar carga"**.
5. Crea `docs/mis_hallazgos.md` y anota por archivo: filas, columnas con errores/vacios, valores distintos de unidad, formatos de fecha que veas. No corrijas nada todavia.
**CAPTURA:** panel de consultas + perfil de columna de `raw_flare_lecturas_diarias` (unidad, id_quemador, volumen_reportado).
**Que ensena:** perfilado completo, codificaciones, capas de consultas.

## M3. Limpiar lecturas diarias -> `stg_lecturas` (90 min)
Orden recomendado (decide y documenta cada regla en `docs/decisiones_limpieza.md`):
1. Referencia a `raw_flare_lecturas_diarias` (clic derecho > Referencia).
2. `id_quemador`: recortar espacios, MAYUSCULAS, y normalizar a `FL-###` (para `FL001` y `FL 001`).
3. `unidad`: recortar/MAYUSCULAS y mapear a un catalogo: MMPCD, MMSCFD -> factor 1; `MM3/D` y `MM³/D` (miles de m3/dia) -> dividir entre 28.31685. Hazlo con una tabla pequena de conversion y una combinacion (merge), no con 5 condiciones anidadas.
4. `volumen_reportado`: pasar a texto limpio y convertir a numero. Casos: coma decimal, unidad dentro del valor ("12.4 MMpcd"), nulos disfrazados (`N/D`, `s/d`, `-`, `NULL`, vacio), centinela `-999`.
5. `fecha_lectura`: 5 formatos. Usa una funcion que pruebe formatos en cascada (ver abajo).
6. Reglas de calidad: negativos y valores atipicos (x1000). Decide: marcar con una columna `bandera_calidad` en vez de borrar a ciegas.
7. Duplicados: exactos (quitar) y casi duplicados (misma fecha+quemador con otro volumen): conservar la **primera** captura y documentar.
8. Fechas futuras (posterior a hoy): marcar.
9. Huecos silenciosos: construir un calendario x quemador y buscar combinaciones sin lectura (anti-join) para listar los huecos.
**CAPTURA:** pasos aplicados + perfil final (0 errores en fecha y volumen) y el conteo de filas.

Funcion de fechas (**no ejecutado en Power BI**):
```
(t as nullable text) as nullable date =>
let s = Text.Trim(t) in
  try Date.FromText(s, [Format="yyyy-MM-dd", Culture="en-US"]) otherwise
  try Date.FromText(s, [Format="dd/MM/yyyy", Culture="es-MX"]) otherwise
  try Date.FromText(s, [Format="dd.MM.yyyy", Culture="es-MX"]) otherwise
  try Date.FromText(s, [Format="MMM d, yyyy", Culture="en-US"]) otherwise
  try Date.FromText(s, [Format="dd-MMM-yyyy", Culture="es-MX"]) otherwise null
```
Si "sep" falla en es-MX, revisa como abrevia septiembre tu cultura (puede ser "sept"). Si una fecha sale null, es parte del aprendizaje.

## M4. Catalogo -> `dim_quemador` (60 min)
1. Quitar las 3 primeras filas, promover encabezados, quitar filas de pie (Total/Fuente).
2. Rellenar hacia abajo `Activo` y `Campo`.
3. Coordenadas: unificar a decimal con signo (decimal con coma, GMS con N/S/E/O, filas con lat/lon intercambiadas y una longitud sin signo). Idea: detectar GMS por el simbolo de grado, separar por delimitadores, grados + min/60 + seg/3600, y signo negativo para S/O. Para el intercambio usa una regla de rango (en Mexico lat 14-33, lon -118 a -86).
4. `Capacidad` a MMpcd (hay texto con unidad y Mm3/d), `Estado` normalizado a 2 valores, `Fecha arranque` a fecha.
**Que ensena:** funciones M personalizadas, validacion con reglas de dominio.

## M5. Eventos -> `fact_evento` y `dim_causa` (60 min)
Importacion Latin-1, `inicio`/`fin` en 3 formatos, recalcular duracion en horas, clasificar `causa_reportada` (texto libre) en las 7 categorias de `catalogo_causas.csv` con **combinacion por coincidencia aproximada (fuzzy merge)**; revisa el umbral y compara con la columna del operador (poco confiable).

## M6. Balance y aceite (45 min)
`raw_balance_gas_mensual`: periodo en 4 formatos (cultura es-MX), numeros con separador de miles, nombres de campo con variantes, claves duplicadas, filas que no cuadran (produccion = autoconsumo + reinyeccion + entrega + quema). `raw_produccion_aceite_ancho`: quitar TOTAL/nota, **despivotar** columnas de meses.

## M7. Satelite -> `fact_vnf` (60 min)
Fechas-hora mezcladas, coordenadas 0,0, centinelas, nubes, duplicados. Asociacion al catalogo por cercania: crea una llave de rejilla (redondear lat/lon a 2 decimales ~1 km) en ambas tablas y valida con una distancia aproximada; discute el limite del metodo.

## M8. Modelo estrella y calendario (45 min)
Calendario (tabla DAX con CALENDAR/CALENDARAUTO), relaciones segun `docs/02_diccionario_datos.md`, ocultar llaves, jerarquias (activo > campo > quemador), en el editor de modelo del servicio.

## M9. Medidas DAX (90 min)
Volumen en MMpcd / m3 / bcm; aprovechamiento = 1 - quema/produccion vs meta 98%; intensidad m3/bbl; valor perdido (volumen x poder calorifico x Henry Hub); CO2e (formula didactica con parametros); YoY y variacion contra proyecto (antes/despues del compresor); conciliacion balance vs lecturas. Se construyen una a una en sesion.

## M10. Reporte (120 min)
Paginas: Resumen ejecutivo - Mapa de quemadores (Azure Maps) - Causas (Pareto + arbol de descomposicion) - Mexico vs mundo (datos reales) - Calidad de datos - Escenarios. Tema propio, accesibilidad, tooltips y drill-through.

## M11. Servicio y gobierno (segun licencia)
Publicar, refresco programado, app, RLS por activo; si tu prueba es PPU: deployment pipeline, informe paginado y refresco incremental (ver `docs/03_funciones_power_bi.md`).

## M12. Datos reales integrados
Banco Mundial + Pemex + EOG: brecha reportado vs satelite, intensidad, reconciliacion de fuentes en conflicto.

## M13. Portafolio
Capturas en `capturas/`, README con hallazgos y enlaces al reporte, video corto. Cuando exista capacidad Fabric: migrar a Lakehouse/Direct Lake (conecta con el proyecto Bahia Norte).
