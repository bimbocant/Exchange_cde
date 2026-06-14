# Plan de Proyecto — Cotizaciones de la Triple Frontera

> Plataforma web que permite a turistas de la triple frontera (Ciudad del Este 🇵🇾, Foz do Iguaçu 🇧🇷, Puerto Iguazú 🇦🇷) consultar y comparar tasas de cambio de las casas de cambio de la zona, ver las mejores cotizaciones de forma simple y encontrar la casa más cercana.

**Estado:** documento de planeamiento · **Tipo:** producto real para lanzar · **Stack objetivo:** full-stack

> **Revisión (rev. 2):** este documento integra el análisis crítico del plan inicial. Cambios principales:
> 1. **Fase 0 convertida en gate go/no-go** centrado en la disponibilidad real de datos (§14).
> 2. Nueva **§6 bis — Estrategia de datos**: modelo *partnership/submission-first* como fuente primaria, scraping como complemento.
> 3. **Modelo de datos** (§8) precisado: la casa cotiza moneda extranjera contra la local; cross-rates derivados en la API.
> 4. **Stack** (§12) con componentes diferibles marcados; MVP más liviano.
> 5. **Validación** (§7.2) con umbral de variación por moneda/par (no único).
> 6. Nueva **§17 bis — Modelo de negocio / sustentabilidad**.

-----

## 1. Visión y propósito

El turista que cruza la triple frontera necesita cambiar plata varias veces y no tiene forma simple de saber **dónde le conviene** y **dónde le queda cerca**. Las casas de cambio publican sus tasas en sus propias webs o redes, sin API, en formatos heterogéneos y cambiantes.

El producto resuelve tres dolores concretos:

1. **¿Cuál es la mejor cotización ahora mismo** para el par de monedas que me interesa?
1. **¿Dónde queda la casa de cambio** que me conviene, en relación a dónde estoy?
1. **¿Puedo confiar en ese número?** (que sea reciente y correcto).

La propuesta de valor central es **confianza + simplicidad**: datos frescos, validados y bien etiquetados, presentados de forma clara y atractiva.

-----

## 2. Contexto del dominio

### Monedas en juego

- **PYG** — Guaraní (Paraguay / Ciudad del Este)
- **BRL** — Real (Brasil / Foz do Iguaçu)
- **ARS** — Peso argentino (Argentina / Puerto Iguazú)
- **USD** — Dólar (moneda puente y de referencia, muy usado en CDE)

### Pares relevantes para el turista

Los cruces más consultados serán combinaciones entre estas cuatro monedas, por ejemplo BRL→PYG, ARS→BRL, USD→PYG, BRL→USD, etc. El sistema debe modelar **pares de monedas con dirección** (compra/venta), no monedas sueltas.

### Particularidades a tener en cuenta

- Cada casa publica **precio de compra** y **precio de venta**; son distintos y ambos importan según si el turista vende o compra esa moneda.
- Las tasas cambian varias veces al día; la **frescura del dato** es parte del producto.
- En Argentina puede haber múltiples cotizaciones del dólar (oficial, paralelo). Definir desde el día 1 cuál(es) se muestran para no confundir.
- **Mercado informal:** buena parte del cambio en la zona pasa por cambistas informales ("arbolitos"/cuevas) que **no publican en web** y que muchas veces fijan el precio de referencia real. El plan debe asumir esto explícitamente (ver §6 bis y §14).
- Hay zona horaria y feriados distintos por país; las casas no actualizan a los mismos horarios.

-----

## 3. Usuarios y casos de uso

### Perfiles

- **Turista de paso** (principal): quiere respuesta inmediata, en el celular, sin registrarse.
- **Comprador frecuente / comerciante**: vuelve seguido, le interesa histórico y tendencia.
- **Operador de casa de cambio** (clave, no solo futuro): podría querer aparecer destacado, **cargar/corregir su info** y sus tasas (ver §6 bis).

### Casos de uso (MVP)

- UC1: Ver el ranking de mejores cotizaciones para un par de monedas.
- UC2: Filtrar por ciudad / país.
- UC3: Ver las casas de cambio sobre un mapa y cuál tengo más cerca.
- UC4: Ver cuándo se actualizó cada cotización.

### Casos de uso (posteriores)

- UC5: Ver histórico y tendencia de un par (sube/baja).
- UC6: Alertas (“avisame cuando BRL→PYG supere X”).
- UC7: Calculadora (“tengo 500 BRL, ¿cuántos PYG me dan en cada casa?”).
- UC8: Reseñas / confiabilidad de cada casa.
- UC9: Panel para que la casa cargue sus tasas (ver §6 bis).

-----

## 4. Requisitos funcionales

|ID  |Requisito                                                     |Prioridad     |
|----|--------------------------------------------------------------|--------------|
|RF1 |Ingestar cotizaciones de N fuentes (scraping y/o carga directa) de forma periódica |Alta          |
|RF2 |Validar cada cotización antes de persistirla                  |Alta          |
|RF3 |Almacenar histórico de cotizaciones con timestamp y fuente    |Alta          |
|RF4 |Exponer API para consultar mejores cotizaciones por par/ciudad|Alta          |
|RF5 |Mostrar ranking simple y llamativo de mejores tasas           |Alta          |
|RF6 |Geolocalizar al usuario y ordenar casas por cercanía          |Alta          |
|RF7 |Mostrar mapa con las casas de cambio                          |Media         |
|RF8 |Indicar antigüedad del dato (“actualizado hace X min”)        |Alta          |
|RF9 |Calculadora de conversión por casa                            |Media         |
|RF10|Histórico/tendencia por par                                   |Baja          |
|RF11|Panel de monitoreo del estado de cada fuente                  |Alta (interno)|
|RF12|Panel/form para que la casa de cambio cargue sus propias tasas |Alta (según §6 bis)|

-----

## 5. Requisitos no funcionales

- **Confiabilidad del dato:** nunca mostrar un valor no validado; preferir dato viejo etiquetado a dato falso.
- **Disponibilidad:** la caída de una fuente no afecta al resto del sistema.
- **Rendimiento:** el frontend lee de base de datos / caché, jamás scrapea en vivo.
- **Observabilidad:** logs y alertas por cada fallo o anomalía de ingesta.
- **Mobile-first:** la mayoría de los usuarios entra desde el celular en la calle.
- **Bajo costo operativo:** infraestructura modesta, ingesta eficiente.
- **Cumplimiento legal:** respetar `robots.txt` y términos de cada fuente; preferir datos con permiso explícito (ver §6 bis y §16).
- **Internacionalización:** ES / PT / (EN opcional).

-----

## 6. Arquitectura general

Tres subsistemas desacoplados (analogía del restaurante: cocina que prepara con anticipación, heladera que guarda, y salón que sirve emplatado):

```
┌─────────────────┐     ┌──────────────┐     ┌──────────────────┐
│  INGESTA        │     │  BASE DE     │     │  API + FRONTEND  │
│  (la cocina)    │ ──▶ │  DATOS       │ ──▶ │  (el salón)      │
│  scraping +     │     │  (heladera)  │     │  lee, nunca      │
│  carga directa  │     │  histórico   │     │  scrapea en vivo │
│  + validación   │     │              │     │                  │
└─────────────────┘     └──────────────┘     └──────────────────┘
        │                                              ▲
        ▼                                              │
┌─────────────────┐                          ┌──────────────────┐
│  MONITOREO /    │                          │  DATASET DE       │
│  ALERTAS        │                          │  CASAS (geo)      │
└─────────────────┘                          └──────────────────┘
```

**Principio rector:** la recolección está totalmente separada de la entrega. El frontend siempre sirve el último dato bueno guardado, **independientemente de si el dato vino de scraping o de carga directa de la casa.**

-----

## 6 bis. Estrategia de datos (decisión fundacional)

El supuesto más riesgoso del plan original es que **las cotizaciones existen en webs scrapeables**. En la triple frontera muchas casas —y casi todos los cambistas informales— publican sus tasas en pizarra física, WhatsApp o historias de Instagram/Facebook, no en HTML. Si esto se cumple, el scraping como única fuente se queda sin insumo.

Por eso la estrategia de datos contempla **tres canales, en orden de preferencia**:

1. **Carga directa de la casa (*partnership/submission-first*) — fuente primaria preferida.**
   Un panel/form simple donde la casa carga y actualiza sus tasas. Pitch: *"listá tu casa gratis, te mandamos turistas"*. Resuelve de un saque tres problemas: fragilidad del scraping, legalidad y frescura. Da además el gancho comercial (ver §17 bis).
2. **Scraping — complemento.** Para casas con datos publicados en web, con todo el rigor de §7.
3. **OCR / crowdsourcing — fallback.** OCR de fotos de pizarra; reportes de usuarios. Marcar siempre el origen y un nivel de confianza menor.

> **Implicancia:** el subsistema de ingesta debe ser *fuente-agnóstico*. La validación (§7.2) y el modelo de datos (§8) son comunes a los tres canales; solo cambia el "fetch". Qué canal predomina **se decide en Fase 0 según el relevamiento real** (§14).

-----

## 7. Subsistema de ingesta — scraping y validación

El enemigo no es que una fuente falle, es que **falle en silencio devolviendo datos equivocados**. Analogía: una redacción con un corresponsal apostado en cada casa de cambio; la confiabilidad sale de cómo se organiza la redacción, no de cada corresponsal aislado.

### 7.1 Pipeline por fuente

```
fetch → parse → normalizar → VALIDAR → persistir → marcar estado
                                  │
                                  └─ si falla validación: rechazar + alertar
```

El paso `fetch` es el único específico del canal (scraping HTML/JS, lectura del panel de carga, OCR). El resto del pipeline es común.

### 7.2 Componentes y reglas

1. **Corresponsales independientes (aislamiento).** Cada fuente es un job propio. Si uno se rompe (cambió el HTML, se cayó la web), los demás siguen. Ninguna fuente puede tumbar el sistema. Un fallo se captura, se loguea y se marca el estado de esa fuente; no propaga excepción.
1. **El editor (capa de validación) — pieza clave.** Antes de guardar un valor:
- ¿Se parseó un número válido (no `NaN`, no vacío)?
- ¿Está dentro de un rango plausible para ese par?
- ¿La variación contra el último valor conocido es razonable? **El umbral es por moneda/par, no único.** Monedas estables (USD/PYG, USD/BRL) toleran poco (p. ej. < 5–8 %); el **ARS es muy volátil y puede moverse 15–20 % legítimamente en un día malo**, así que su umbral es más laxo. Se configura junto a `rangos_plausibles`.
- ¿Compra < venta (coherencia interna)?
- Si algo no cuadra: **rechazar**, conservar el dato anterior y emitir alerta.
1. **Detección de mudez (monitoreo).** Por cada fuente se guarda: último éxito, último fallo, racha de fallos, timestamp de última actualización. Si una fuente falla N veces seguidas o no actualiza en X tiempo → alerta (email / Telegram / Slack).
1. **Selectores centralizados (config por fuente).** Cada fuente vive en un archivo/registro de config: URL, método de fetch (HTTP simple vs navegador headless vs carga directa), selectores CSS/XPath, mapeo de campos, frecuencia, **umbrales de validación por par**. Cuando un sitio cambia su maquetado se arregla **un solo lugar**, sin tocar código.

   ```yaml
   # ejemplo de config de fuente
   - id: casa_ejemplo_cde
     nombre: "Casa Ejemplo"
     ciudad: ciudad_del_este
     canal: scraping        # scraping | carga_directa | ocr
     url: "https://..."
     render: html           # html | js
     frecuencia_min: 10
     selectores:
       fila: ".rates-table tr"
       moneda: ".currency"
       compra: ".buy"
       venta: ".sell"
     validacion:
       USD_PYG: { min: 6500, max: 8500, variacion_max_pct: 6 }
       USD_ARS: { min: 900,  max: 2000, variacion_max_pct: 20 }  # ARS volátil
   ```
1. **Degradar con elegancia.** El frontend siempre muestra el último dato válido con su antigüedad. Mejor “actualizado hace 18 min” que pantalla vacía o número erróneo.
1. **Respeto y anti-bloqueo.** Frecuencia razonable (cada 5–15 min, no por request de usuario), `User-Agent` identificable, reintentos con backoff exponencial, caché de respuestas, y `robots.txt` respetado. Para pocas fuentes alcanza con ser gentil; no hace falta artillería de rotación de proxies salvo bloqueo explícito.

### 7.3 Bifurcación técnica: HTML plano vs JS

Define herramientas y costo:

- **HTML plano** → `httpx` + `BeautifulSoup`. Barato, rápido, robusto.
- **Renderizado por JS** → navegador headless (`Playwright`). Más pesado, más frágil, más caro; **diferible** hasta confirmar que una fuente lo requiere (ver §12).

> Acción pendiente: por cada fuente, determinar si los datos vienen en el HTML inicial, se cargan por JS, o directamente no están en web (canal carga directa/OCR). Registrarlo en la config. Esto se decide inspeccionando cada sitio (ver §14).

### 7.4 Scheduling

- Orquestador de tareas periódicas (`APScheduler` in-process para el MVP; `Celery beat` o cron gestionado si escala).
- Cada fuente con su frecuencia; jitter para no pegar todas al mismo segundo.
- Idempotencia: una corrida no rompe nada si se solapa con la anterior.

-----

## 8. Modelo de datos (borrador)

> **Precisión clave:** una casa cotiza **una moneda extranjera contra su moneda local** (compra/venta de esa moneda), no pares arbitrarios. La cotización cruda es lo que se almacena; los **pares de usuario y cross-rates se derivan en la API** (ver nota abajo).

```
casa_de_cambio
  id, nombre, ciudad, pais, direccion,
  latitud, longitud, horario, activo, fuente_config_id

cotizacion            -- cruda, tal como la cotiza la casa
  id, casa_id (FK),
  moneda,             -- moneda extranjera cotizada (p. ej. USD, BRL)
  moneda_local,       -- moneda de referencia de la casa (p. ej. PYG en CDE)
  tipo (compra | venta),
  valor (numeric),
  capturado_en (timestamp),
  origen (scraping | carga_directa | ocr),
  validado (bool)
  -- histórico: se inserta, no se sobreescribe

estado_fuente
  fuente_config_id, ultimo_exito, ultimo_fallo,
  racha_fallos, ultima_actualizacion, estado (ok | degradada | caida)

# (futuro) usuario, alerta, resena
```

- Guardar **histórico** (insert-only) habilita tendencias y auditoría.
- **Cross-rates:** un par como BRL→ARS rara vez se cotiza directo en una casa. Se calcula en la API a través de un pivote (USD o la moneda local), y hay que **decidir si mostrarlo con honestidad** (etiquetar como tasa derivada/implícita) o no mostrarlo. No mezclar el par crudo de la casa con el par solicitado por el usuario.
- Para geo: empezar con **Haversine en SQL** (alcanza a esta escala); migrar a **PostGIS** solo si el volumen lo justifica (ver §12).

-----

## 9. Subsistema de geolocalización

- **Dataset propio de casas de cambio**: nombre, dirección, lat/long, horarios. **No sale del scraping de tasas**; hay que compilarlo a mano / desde Google Maps / Google Places API / relevamiento. Es un activo del producto y su mantenimiento tiene costo real.
- **Ubicación del usuario**: API de geolocalización del navegador (con permiso). Fallback: que elija ciudad manualmente.
- **Consulta de cercanía**: ordenar casas por distancia al usuario (Haversine en SQL para el MVP; PostGIS `ST_Distance` si escala), combinable con el ranking de mejor cotización.
- **Mapa**: librería de mapas (Leaflet + OpenStreetMap, gratis; o Google Maps/Mapbox).

-----

## 10. API (backend)

Endpoints REST principales (borrador):

|Método|Ruta                                               |Descripción                                  |
|------|---------------------------------------------------|---------------------------------------------|
|GET   |`/cotizaciones?origen=BRL&destino=PYG&ciudad=cde`  |Ranking de mejores tasas para un par (deriva cross-rate si hace falta)|
|GET   |`/casas?lat=&lng=&radio=`                          |Casas cercanas ordenadas por distancia       |
|GET   |`/casas/{id}`                                      |Detalle de una casa + sus tasas actuales     |
|GET   |`/cotizaciones/historico?par=BRL_PYG&desde=&hasta=`|Serie histórica                              |
|GET   |`/salud`                                           |Estado del sistema y de cada fuente (interno)|
|POST  |`/casas/{id}/tasas`                                |Carga directa de tasas por la casa (autenticado, §6 bis)|

- Respuestas siempre con `capturado_en` y `origen` para que el front muestre frescura y procedencia.
- Caché (HTTP o Redis, **diferible**) para no golpear la BD en cada visita.

-----

## 11. Frontend / UX

- **Mobile-first**, pensado para usarse parado en la calle.
- **Pantalla principal:** selector de par de monedas + ranking de mejores cotizaciones, con la #1 destacada de forma llamativa (tarjeta grande, color, “MEJOR TASA”).
- **Indicador de frescura y origen** visible en cada cotización.
- **Vista de mapa** con casas y “más cerca tuyo”.
- **Calculadora** de conversión (fase 2).
- Diseño claro, alto contraste, números grandes y legibles.
- Idiomas ES / PT.

-----

## 12. Stack tecnológico (propuesta)

> **Criterio MVP:** empezar liviano. Los componentes marcados como **(diferible)** se incorporan solo cuando el volumen/dato lo justifique, no desde el día 1.

|Capa             |MVP (recomendado)                              |Diferible / cuando escale      |
|-----------------|-----------------------------------------------|-------------------------------|
|Ingesta          |Python `httpx` + `BeautifulSoup`               |`Playwright` (solo si hay JS) **(diferible)**|
|Scheduler        |`APScheduler` in-process                       |`Celery` / cron gestionado **(diferible)**|
|Base de datos    |PostgreSQL (Haversine en SQL para geo)         |PostGIS **(diferible)**; Redis caché **(diferible)**|
|API              |FastAPI (Python)                               |—                              |
|Frontend         |React (o front liviano)                        |Next.js si hace falta SSR/SEO  |
|Mapas            |Leaflet + OpenStreetMap                        |Mapbox / Google Maps           |
|Monitoreo/alertas|logs + alerta a Telegram/email                 |Sentry, Grafana **(diferible)**|
|Deploy           |contenedores (Docker), un VPS/PaaS             |orquestación si escala         |

> Mantener ingesta y API en el mismo lenguaje (Python) reduce fricción, pero no es obligatorio: están desacoplados por la BD.

-----

## 13. Infraestructura y despliegue

- **Contenedores separados**: ingesta, API, base de datos, (caché si aplica).
- La ingesta corre como worker/cron; la API como servicio web.
- Variables de entorno para configs sensibles.
- Backups de la base (el histórico es valioso).
- Empezar simple (un VPS o PaaS) y escalar si hace falta.

-----

## 14. Roadmap por fases

### Fase 0 — Validación · **GATE GO / NO-GO** (1–2 semanas)

Esta fase es un **criterio de continuidad**, no un trámite. Pregunta central que decide si el proyecto sigue:

> **¿Se pueden obtener tasas reales y frescas, a un costo y con una legalidad aceptables?**

Tareas:

- **Relevar 15–20 casas/cambistas reales** y clasificar el canal de cada uno:
  - web con HTML plano (scrapeable barato),
  - web con JS (scrapeable caro),
  - solo WhatsApp / Instagram / pizarra (no scrapeable → carga directa u OCR),
  - dispuesta a **asociarse / cargar sus tasas** (canal preferido §6 bis).
- Inspeccionar `robots.txt` / términos de cada fuente web.
- **Validar competencia y demanda:** ¿existen ya alternativas (sitios de dólar, grupos de Facebook, etc.)? ¿La gente realmente lo buscaría?
- Definir monedas y pares iniciales a mostrar, y qué dólar argentino (oficial/paralelo) se rotula.

**Salida del gate:** decidir el **canal de datos predominante** (§6 bis) y si hay masa crítica de fuentes. Si la mayoría no es obtenible de forma sostenible, **replantear o no avanzar**.

### Fase 1 — MVP de ingesta confiable (núcleo)

- Pipeline fetch→parse→validar→persistir para 3–5 fuentes (del canal que ganó en Fase 0).
- Config por fuente + capa de validación (umbrales por par) + estado de fuentes.
- Si el canal es carga directa: panel/form mínimo para las casas.
- Monitoreo y alertas básicas.
- BD con histórico.

### Fase 2 — MVP cara visible

- API de mejores cotizaciones por par/ciudad (con cross-rates derivados donde corresponda).
- Frontend mobile con ranking destacado + frescura + origen.
- Dataset de casas + mapa + cercanía.

### Fase 3 — Producto

- Calculadora, histórico/tendencias, más fuentes.
- i18n ES/PT, mejoras de UX.

### Fase 4 — Extras

- Alertas de usuario, reseñas, destacados pagos, acuerdos comerciales ampliados.

-----

## 15. Riesgos y mitigaciones

|Riesgo                                   |Impacto                      |Mitigación                                                            |
|-----------------------------------------|-----------------------------|----------------------------------------------------------------------|
|**Las tasas no están en web (solo pizarra/WhatsApp)**|**El scraping no tiene insumo (existencial)**|**Gate go/no-go en Fase 0 + estrategia multi-canal §6 bis (carga directa/OCR)**|
|Una fuente cambia su HTML                |Datos rotos/erróneos         |Validación + selectores en config + alertas                           |
|Fallo silencioso (dato erróneo publicado)|Pérdida de confianza         |Rangos plausibles + variación por moneda + compra<venta               |
|Una fuente bloquea el scraping           |Pérdida de datos             |Frecuencia gentil, backoff, UA identificable, evaluar carga directa   |
|Sitio carga por JS                       |Mayor fragilidad/costo       |Detectar en Fase 0, usar headless solo donde haga falta               |
|Dataset de casas desactualizado          |Mapa/cercanía incorrectos    |Proceso de mantenimiento; Google Places; permitir reportes de error   |
|Términos de uso / legalidad              |Riesgo legal de producto real|Preferir carga directa/partnership; revisar robots.txt y ToS          |
|Pocas fuentes = poca comparación         |Producto poco útil           |Priorizar cobertura y partnerships en Fase 0                          |
|Mercado informal fija el precio real     |Datos formales poco representativos|Incluir informales vía carga directa/crowdsourcing donde sea viable|

-----

## 16. Consideraciones legales

- Revisar `robots.txt` y **términos de servicio** de cada sitio antes de scrapear.
- **Preferir la carga directa / partnership** (§6 bis): el permiso explícito de la casa elimina el riesgo legal del scraping y mejora la frescura. Para un **producto real** esta debería ser la vía principal, no la excepción.
- Atribuir la fuente del dato, su origen y su antigüedad.
- Definir términos y privacidad propios (uso de geolocalización del usuario).

-----

## 17. Métricas de éxito (KPIs)

- % de cotizaciones validadas vs rechazadas por fuente.
- Antigüedad media del dato mostrado.
- Uptime de cada fuente / tiempo medio de detección de fallos.
- Nº de fuentes cubiertas por ciudad y **mix por canal** (scraping vs carga directa vs OCR).
- Uso: consultas, uso del mapa, retención.

-----

## 17 bis. Modelo de negocio / sustentabilidad

Para un "producto real para lanzar", el modelo debe pensarse temprano porque **condiciona la estrategia de datos** (§6 bis): el mismo gancho que consigue el dato (la casa carga sus tasas) es el que abre el ingreso.

- **Listado gratis + destacados pagos:** la casa aparece gratis; paga por aparecer arriba/resaltada.
- **Partnership / acuerdos comerciales:** integración de tasas a cambio de visibilidad.
- **Tráfico cualificado:** el producto manda turistas a la casa → valor concreto que justifica el partnership.
- (Largo plazo) datos agregados/tendencias como producto secundario.

> El modelo *partnership/submission-first* alinea en un solo movimiento: **fuente de datos + frescura + legalidad + ingreso.**

-----

## 18. Decisiones pendientes / preguntas abiertas

1. **¿Qué casas de cambio concretas y por qué canal** (web/WhatsApp/partnership) se obtienen los datos? (Fase 0, gate)
1. Por cada fuente web: ¿HTML plano o JS?
1. ¿Qué cotización del dólar argentino se muestra (oficial/paralelo) y cómo se rotula?
1. ¿Se muestran ambos sentidos (compra y venta) desde el MVP?
1. ¿Se muestran cross-rates derivados o solo pares cotizados directamente?
1. ¿Cómo se compila y mantiene el dataset geo de casas?
1. ¿Canal de alertas elegido (Telegram/Slack/email)?
1. ¿Idiomas del MVP (ES solo, o ES+PT)?

-----

*Próximo paso recomendado:* arrancar la **Fase 0** como gate go/no-go, identificando las fuentes reales y su canal. Con una o dos fuentes concretas se puede definir el diseño de la ingesta sobre algo tangible en vez de en abstracto.
