# Fase 0 — Relevamiento y gate Go / No-Go

> Objetivo de la fase (del plan, §14): responder **¿se pueden obtener tasas reales y frescas, a un costo y con una legalidad aceptables?** antes de escribir código.
> Este documento es el resultado del primer relevamiento (desktop research, 2026-06) + la plantilla y criterios para cerrar el gate con trabajo de campo.

-----

## 0. Resumen ejecutivo (veredicto preliminar)

**Señal: mayormente POSITIVA para avanzar, con un matiz competitivo importante.**

- ✅ **El dato existe en la web.** Contra el riesgo existencial del plan, hay **muchas casas con web propia que publican compra/venta**, sobre todo en **Ciudad del Este** y **Foz do Iguaçu**. Puerto Iguazú tiene menos casas con web propia pero está cubierto por agregadores argentinos.
- ⚠️ **Ya existe competencia directa**, sobre todo del lado paraguayo: **Cambiaca** (`cambiaca.com`) y **mejorcambio.com.py** son comparadores de casas de cambio del Paraguay (¡el mismo concepto!). Del lado BR/AR hay agregadores parciales (melhorcambio, infodolar, dolaraldia, clickfoz). → La demanda está **validada**, pero el diferencial tiene que ser claro (ver §3).
- ⚠️ **Realidad multi-canal confirmada:** varias casas publican **solo por Instagram/WhatsApp** (no web). → Refuerza la estrategia multi-canal del plan (§6 bis): scraping + carga directa + (eventual) OCR/IG.
- ⛔ **Inspección técnica en vivo NO completable desde este entorno:** todos los fetch dieron **HTTP 403** (incluido `robots.txt` y el sitio del Banco Central). El contenedor usa IP de datacenter / UA genérico que los sitios bloquean. La clasificación HTML-vs-JS, `robots.txt` y ToS **deben verificarse desde un navegador real / conexión residencial** (tarea de campo, §4). El 403 generalizado es además un **dato técnico**: el scraping necesitará UA identificable, frecuencia gentil y posiblemente headless.

**Recomendación de gate:** **GO condicional.** Avanzar a Fase 1 enfocando el MVP en **Ciudad del Este** (mayor densidad de casas con web) y validando el diferencial frente a Cambiaca. Antes de codear, completar las tareas de campo de §4 (HTML-vs-JS y robots/ToS de 5–8 fuentes concretas) y decidir §6.

-----

## 1. Fuentes candidatas relevadas

> Origen: búsqueda web (jun-2026). **URLs y canal a verificar en campo** (no inspeccionables desde este entorno por bloqueo 403). "Canal observado" = lo que sugieren los resultados de búsqueda.

### Ciudad del Este 🇵🇾 (PYG, fuerte uso de USD)

| Casa | URL candidata | Canal observado |
|------|---------------|-----------------|
| Valor Cambios | valor.com.py | Web ("tiempo real") + presencia física |
| La Moneda Cambios | lamoneda.com.py | Web |
| Ita Cambios | itacambios.com.py | Web |
| Santa Rita Cambios | santaritacambios.com.py | Web |
| Bonanza Cambios | bonanzacambios.com.py | Web |
| Cambios Yrendague | yrendague.com.py | Web ("tiempo real") |
| Cambios Alberdi | cambiosalberdi.com | Web |
| Oriente Cambios | orientecambios.com.py | Web |
| Jasy Cambios | jasycambios.com.py | Web |

### Foz do Iguaçu 🇧🇷 (BRL)

| Casa | URL / canal candidato | Canal observado |
|------|------------------------|-----------------|
| Iguassu Câmbio | iguassucambio.com.br / cotacoes.iguassucambio.com.br | Web + Instagram (@iguassucambio) |
| Atlas Câmbio | atlascambio.com.br | Web (5 sucursales) |
| Ápice Câmbios | apicecambios.com / @apicecambios | Web + Instagram |
| Cataratas Câmbio | @cataratascambio | **Solo Instagram** (3 sucursales) |
| K2 Câmbio | @k2cambio / WhatsApp (45) 9.9118.7139 | **Solo Instagram/WhatsApp** |
| Scappini Câmbio | @scappinicambio / WhatsApp | Instagram/WhatsApp |

### Puerto Iguazú 🇦🇷 (ARS)

| Casa | URL / canal candidato | Canal observado |
|------|------------------------|-----------------|
| Austral Cambios | australcambios.com.ar/cotizaciones | Web (regulado BCRA) |
| Konfianza Cambios | (listado en dolaraldia.com) | Vía agregador |
| Cambios Iguazú | @cambiosiguazu / WhatsApp 3757-318-208 | **Solo Instagram/WhatsApp** |

> **Lectura:** CDE tiene masa crítica de web propia (≥8 casas) → ideal para arrancar el MVP. Foz mezcla web + IG/WhatsApp. Puerto Iguazú es el más flaco en web propia → apoyarse en agregador y/o carga directa.

-----

## 2. Mapa de competencia / agregadores existentes

| Producto | URL | Cobertura | Qué hace | Relación con nuestro producto |
|----------|-----|-----------|----------|-------------------------------|
| **Cambiaca** | cambiaca.com | Paraguay (incl. CDE) | **Comparador de casas + calculadora por par/ciudad** | **Competidor directo** del lado PY |
| Mejor Cambio PY | mejorcambio.com.py | Paraguay | Cotización de monedas hoy | Competidor PY |
| Melhor Câmbio | melhorcambio.com | Brasil (incl. Foz) | Lista casas + cotações | Competidor BR (parcial) |
| InfoDolar | infodolar.com | Argentina por localidad | Compara cotizaciones por ciudad | Competidor AR (parcial) |
| Dólar al Día | dolaraldia.com | Argentina | Agregador de casas de cambio | Competidor AR (parcial) |
| ClickFoz | clickfozdoiguacu.com/cotacao | Foz/frontera | Cotación de frontera | Referencia parcial |

**Implicancia estratégica:** la demanda está probada (ya hay quien lo hace), pero los competidores son **mono-país**. El hueco / diferencial defendible es:

1. **Integración tri-frontera real** en un solo lugar (las tres ciudades / cuatro monedas y sus cruces), no un país aislado.
2. **Geo / "la casa más cerca tuyo"** combinado con mejor tasa (los comparadores actuales no priorizan cercanía).
3. **Frescura + origen del dato etiquetados** y experiencia mobile para el turista *en la calle*.
4. **Cobertura de canales que los demás no agregan** (IG/WhatsApp vía carga directa/partnership).

> ⚠️ Validar bien Cambiaca antes de Fase 1: si ya cubre CDE con buena UX y frescura, el MVP debe diferenciarse fuerte (tri-frontera + geo) y/o empezar por donde haya menos cobertura.

-----

## 3. Hallazgos técnicos preliminares

- **Bloqueo anti-bot generalizado:** 100% de los fetch desde este entorno → **HTTP 403** (casas, agregadores, `robots.txt`, y `bcp.gov.py`). Indica protección tipo Cloudflare y/o bloqueo de IP de datacenter. Consecuencias para el diseño del scraper:
  - Usar **User-Agent identificable y realista**, frecuencia gentil (5–15 min), backoff.
  - Probablemente haga falta **navegador headless (Playwright)** para varias fuentes, no solo por JS sino para pasar el anti-bot. → revisa el supuesto "diferible" de Playwright en §12 del plan.
  - Refuerza el caso de la **carga directa / partnership** (§6 bis): evita el problema por completo.
- **HTML-vs-JS: pendiente.** No se pudo determinar desde el entorno. Hay que abrir cada sitio en el navegador y ver si los números están en el HTML inicial (ver receta en §4).

-----

## 4. Tareas de campo pendientes para cerrar el gate

Estas requieren un **navegador real / conexión residencial** (no se pueden hacer desde este contenedor):

1. **Por cada fuente de §1, clasificar el canal y el render:**
   - Abrir la URL. ¿Se ven las tasas? → tiene web.
   - **HTML vs JS:** "Ver código fuente" (Ctrl+U) o DevTools → Network. Si los números están en el HTML/respuesta inicial = **HTML plano** (barato). Si aparecen solo tras ejecutar JS / via fetch a una API = **JS** (headless o, mejor, pegarle directo a esa API).
   - **¿API oculta?** En DevTools → Network → XHR, ver si hay un endpoint JSON con las tasas (lo ideal: scrapear eso en vez del HTML).
2. **Legal por fuente:** leer `https://<sitio>/robots.txt` y los Términos de Servicio.
3. **Contacto/partnership:** identificar 3–5 casas dispuestas a aparecer destacadas o cargar sus tasas (valida §6 bis + modelo de negocio).
4. **Cambiaca teardown:** evaluar UX, frescura, cobertura y fuentes para definir el diferencial.
5. **Definir monedas/pares iniciales** y qué dólar argentino se rotula.

### Plantilla de relevamiento (una fila por fuente)

```
id | casa | ciudad | url | canal(web/ig/whatsapp/partnership) | render(html/js/api) |
   api_endpoint? | robots_permite? | tos_ok? | tiene_compra_y_venta? |
   frecuencia_actualizacion | anti_bot? | dispuesta_a_asociarse? | notas
```

-----

## 5. Criterio de Go / No-Go (cómo decidir)

**GO si** se cumplen, idealmente, todas:

- [ ] ≥ 5 fuentes obtenibles de forma sostenible en al menos **una ciudad** (CDE es el mejor candidato).
- [ ] Para esas fuentes, canal claro: HTML plano / API / o carga directa acordada.
- [ ] Sin bloqueo legal duro (robots/ToS) en las fuentes elegidas, o partnership que lo reemplace.
- [ ] Diferencial claro frente a Cambiaca y demás comparadores.

**NO-GO / replantear si:** la mayoría solo publica por IG/WhatsApp sin posibilidad de partnership, o la competencia ya cubre el caso con buena frescura y no hay diferencial.

**Evaluación preliminar (con lo relevado):** CDE cumple el criterio de cantidad de fuentes web; falta confirmar canal técnico (§4) y diferencial vs Cambiaca → **GO condicional**.

-----

## 6. Decisiones a tomar antes de Fase 1

1. **¿Ciudad de arranque del MVP?** Recomendado: **Ciudad del Este** (más fuentes web + es el corazón del turismo de compras).
2. **¿Canal primario?** Scraping de las casas con web + empezar a sumar partnerships; IG/WhatsApp como fase posterior.
3. **¿Cómo nos diferenciamos de Cambiaca?** (tri-frontera + geo/cercanía + mobile).
4. **¿Qué dólar argentino se muestra y cómo se rotula?**
5. **¿Se muestran ambos sentidos (compra/venta) desde el MVP?**

-----

## Fuentes consultadas

- Cambiaca (comparador PY): https://cambiaca.com/ · https://cambiaca.com/cotizaciones/USD/PYG/CDE
- Mejor Cambio PY: https://www.mejorcambio.com.py/
- Valor Cambios: https://valor.com.py/ · La Moneda: https://www.lamoneda.com.py/ · Ita: https://itacambios.com.py/ · Santa Rita: https://www.santaritacambios.com.py/ · Bonanza: https://www.bonanzacambios.com.py/ · Yrendague: https://www.yrendague.com.py/ · Alberdi: https://www.cambiosalberdi.com/ · Oriente: https://www.orientecambios.com.py/ · Jasy: https://jasycambios.com.py/
- Banco Central del Paraguay (referencia): https://www.bcp.gov.py/webapps/web/cotizacion/monedas
- Foz: Iguassu https://iguassucambio.com.br/ · https://cotacoes.iguassucambio.com.br/ · Atlas https://www.atlascambio.com.br/ · Ápice https://apicecambios.com/ · Melhor Câmbio https://www.melhorcambio.com/casas-de-cambio/pr/foz-do-iguacu · ClickFoz https://www.clickfozdoiguacu.com.br/cotacao/ · IG: @cataratascambio, @k2cambio, @scappinicambio, @apicecambios
- Puerto Iguazú: Austral https://www.australcambios.com.ar/cotizaciones/ · InfoDolar https://www.infodolar.com/cotizacion-dolar-localidad-puerto-iguazu-provincia-misiones.aspx · Dólar al Día https://dolaraldia.com/casasdecambio/ · IG: @cambiosiguazu
