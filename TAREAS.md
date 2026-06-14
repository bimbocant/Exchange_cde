# TAREAS y control de avance

> Tablero vivo del proyecto. Se actualiza en cada iteración.
> Leyenda: `[ ]` pendiente · `[~]` en curso · `[x]` hecho · `[!]` bloqueado.
> Última actualización: 2026-06-14 (iteración 2)

## Resumen de estado

| Fase | Estado | Nota |
|------|--------|------|
| Análisis del plan | ✅ hecho | `plan-cotizaciones-triple-frontera.md` |
| Fase 0 — relevamiento / gate | 🟡 GO condicional | `fase-0-relevamiento.md`; falta trabajo de campo |
| Fase 1 — MVP ingesta (núcleo) | 🟡 en curso | scaffold listo; falta scraping real |
| Fase 2 — cara visible (API/front) | 🟡 en curso | API + frontend con geo, mapa e histórico; datos demo |
| Fase 3+ | ⚪ no iniciado | — |

**Foco actual:** MVP enfocado en **Ciudad del Este**.

---

## Fase 0 — Relevamiento (gate Go/No-Go)

- [x] Relevar casas con presencia web en CDE / Foz / Pto. Iguazú
- [x] Mapear competencia / agregadores (Cambiaca, mejorcambio, infodolar, dolaraldia…)
- [x] Detectar realidad multi-canal (web vs Instagram/WhatsApp)
- [x] Hallazgo técnico: bloqueo anti-bot 403 generalizado desde datacenter
- [ ] **[campo]** Inspeccionar HTML-vs-JS-vs-API de 5–8 fuentes de CDE (navegador real)
- [ ] **[campo]** Revisar `robots.txt` y ToS de cada fuente elegida
- [ ] **[campo]** Verificar coordenadas lat/long reales de cada casa
- [ ] **[campo]** Contactar 3–5 casas para partnership / carga directa
- [ ] Decidir: ¿qué dólar argentino se rotula? ¿compra y venta desde MVP?

## Fase 1 — MVP de ingesta confiable (núcleo)

- [x] Estructura del backend (FastAPI, SQLAlchemy, settings)
- [x] Modelo de datos: `CasaDeCambio`, `Cotizacion` (cruda), `EstadoFuente`
- [x] Config por fuente (YAML) con selectores + rangos de validación por par
- [x] Capa de validación ("el editor"): número/rango/variación-por-par/compra<venta
- [x] Pipeline fetch→parse→validar→persistir con aislamiento de errores
- [x] Estado por fuente (último éxito/fallo, racha, estado)
- [x] Scheduler in-process (APScheduler) con jitter + idempotencia
- [x] Scraper genérico por selectores (HTML plano)
- [ ] **Completar selectores reales en `ciudad_del_este.yaml`** y poner `activo: true` (depende de campo)
- [ ] Soporte `render: js` (Playwright) para fuentes que lo requieran (depende de campo)
- [ ] Soporte `render: api` (pegar a endpoint JSON oculto si existe)
- [x] Endpoint/flujo de **carga directa** de tasas por la casa (canal partnership) — `POST /casas/{id}/tasas`, misma validación, auth por token
- [ ] Auth por-casa (token propio) para la carga directa (hoy: admin token)
- [ ] Alertas básicas (Telegram/email) ante racha de fallos / mudez
- [ ] Tests de la capa de validación y del ranking

## Fase 2 — Cara visible (API + frontend)

- [x] API `GET /cotizaciones` (ranking por par, con cross-rate derivado)
- [x] API `GET /casas` (cercanía por Haversine) y `GET /casas/{id}` (detalle)
- [x] API `GET /salud` (estado del sistema y de cada fuente)
- [x] Frontend mobile-first: ranking + #1 destacada + indicador de frescura
- [x] Seed de casas (dataset geo) + datos demo para correr end-to-end
- [x] Geolocalización del usuario en el frontend (botón permiso + distancia/orden por cercanía)
- [x] Vista de mapa (Leaflet + OpenStreetMap) con marcadores y ubicación del usuario
- [x] `GET /cotizaciones/historico` (serie por par)
- [ ] i18n ES/PT

## Infra / calidad

- [x] `.gitignore`, `.env.example`, README del backend
- [ ] Dockerfile + docker-compose (API + Postgres)
- [ ] Migrar dev SQLite → Postgres (solo cambia `DATABASE_URL`)
- [ ] CI básico (lint + tests)

---

## Próximos pasos sugeridos (orden)

1. **[campo]** Inspeccionar 5–8 sitios de CDE → completar selectores en el YAML.
2. Activar el scraping real de esas fuentes y verificar la validación con datos reales.
3. Alertas (Telegram/email) ante racha de fallos / mudez de fuentes.
4. Auth por-casa para la carga directa + panel mínimo de la casa.
5. Dockerizar (API + Postgres) y migrar dev SQLite → Postgres.
6. Tests automatizados (validación, ranking, carga directa) + CI.

## Decisiones abiertas

- Diferencial vs **Cambiaca** (tri-frontera + geo + frescura) — confirmar.
- Dólar argentino a mostrar (oficial/paralelo) y rótulo.
- ¿Mostrar cross-rates derivados o solo pares cotizados directo?
- Canal de alertas (Telegram/Slack/email).
