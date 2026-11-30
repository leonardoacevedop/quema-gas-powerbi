# Mapa de funciones de Power BI que vamos a usar

Regla: no asumir. Cada funcion se confirma en TU entorno (captura) antes de depender de ella. Estado: investigado 2026-11-27 en documentacion de Microsoft.

## Dato de partida (tu captura del 2026-11-27)
El portal muestra "Power BI trial: 59 days left" y el workload Power BI con Report, Exploration (preview), Org app, Paginated Report (preview), Scorecard, Dashboard, Streaming dataset y Plan. En el menu lateral aparece "Power BI Copilot". Falta confirmar el tipo de licencia exacto de la prueba.

## Por nivel de licencia
| Funcion | Donde | Requisito (segun documentacion) | Plan |
|---|---|---|---|
| Power Query, modelado, DAX, visuales, mapas Azure Maps | Desktop | gratis | M2-M10 |
| TMDL view, formato PBIR/PBIP (proyecto en archivos) | Desktop | gratis; PBIR es el formato por defecto desde ene-2026 | M0, M8 (versionar en git) |
| Calculos de visual, parametros de campo, grupos de calculo | Desktop | gratis (verificar disponibilidad en tu version) | M9-M10 |
| Publicar, refresco programado, apps, scorecards | Servicio | Pro o trial | M11 |
| Dataflows avanzados, **deployment pipelines**, **refresco incremental**, XMLA, funciones de IA | Servicio | **Premium Per User (PPU)** o capacidad; deployment pipelines NO estan en Pro | M11 si tu trial es PPU |
| **Informes paginados** | Servicio | PPU o capacidad (no Pro) | M11 si aplica |
| **Copilot en Power BI** | Servicio | capacidad Fabric F2+ o Premium P1+; no basta PPU | bloqueado hasta tener Fabric |
| Direct Lake, Lakehouse, notebooks | Fabric | capacidad Fabric | bloqueado (ver proyecto principal) |
| Translytical task flows (GA abr-2026) | Servicio/Fabric | probablemente requiere Fabric: por verificar | bloqueado hasta confirmar |

Fuentes: descripcion del servicio Power BI (https://learn.microsoft.com/en-us/office365/servicedescriptions/power-bi-service-description), FAQ de PPU (https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-per-user-faq), novedades (https://learn.microsoft.com/en-us/power-bi/fundamentals/whats-new). Las filas de "gratis en Desktop" y Translytical se basan en conocimiento previo y titulares de novedades: **verificar**.

## Como cerrar la brecha de licencia
Pagina de tu perfil en el servicio: confirmar si dice Pro, Premium Per User o Trial. Con eso decidimos si M11 incluye pipelines/paginados.

## Licencia confirmada (captura 2026-11-27)
El perfil muestra "License type: Free account" y "Power BI trial status: 59 days left"; el aviso de inicio dice "Your Pro trial ends in 59 days". Es una **prueba de Pro, no Premium por usuario**. Consecuencia: en M11 quedan fuera deployment pipelines, informes paginados y refresco incremental (segun la tabla de arriba). Los modulos M2-M10 y la publicacion/refresco programado/RLS siguen siendo viables.
