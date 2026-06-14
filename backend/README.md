# Backend — Cotizaciones Triple Frontera (MVP · Ciudad del Este)

Stack liviano (plan §12): **FastAPI + SQLAlchemy (SQLite en dev / Postgres en prod) +
APScheduler in-process**. La API lee de la BD; el scraping corre en el scheduler, nunca en vivo.

## Estructura

```
backend/
  app/
    main.py            # FastAPI app + frontend estático + lifespan (scheduler)
    config.py          # settings (.env)
    database.py        # engine/sesión SQLAlchemy
    models.py          # CasaDeCambio, Cotizacion (cruda), EstadoFuente
    schemas.py         # respuestas Pydantic
    seed.py            # dataset geo de casas + datos demo
    api/               # cotizaciones, casas, salud
    ingesta/           # fuentes (config), validacion (el editor), scraper, pipeline, scheduler
    services/ranking.py# deriva pares de usuario / cross-rates desde cotizaciones crudas
    utils/geo.py       # haversine
  fuentes/ciudad_del_este.yaml   # config por fuente (selectores PENDIENTES de Fase 0)
  frontend/index.html            # UI mobile-first (ranking + frescura)
```

## Cómo correr (dev)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Sembrar casas (geo) + datos demo para ver la app funcionando sin scraping:
python -m app.seed --demo

# Levantar API + frontend:
uvicorn app.main:app --reload
```

- Frontend (lista + mapa + geolocalización): http://localhost:8000/
- API docs: http://localhost:8000/docs
- Ranking: http://localhost:8000/cotizaciones?origen=USD&destino=PYG (opcional `&lat=&lng=`)
- Histórico: http://localhost:8000/cotizaciones/historico?par=USD_PYG&tipo=compra
- Casas cercanas: http://localhost:8000/casas?lat=-25.51&lng=-54.61
- Carga directa (partnership): `POST /casas/{id}/tasas` con header `X-Admin-Token`
- Salud:  http://localhost:8000/salud

## Estado actual

- ✅ Núcleo source-agnostic: pipeline fetch→parse→**validar**→persistir, capa de validación,
  estado por fuente, scheduler, modelo de datos cruda, ranking + cross-rate, geo/cercanía.
- ⏳ **Scraping real PENDIENTE**: `fuentes/ciudad_del_este.yaml` tiene `activo: false` y selectores
  vacíos hasta completar el trabajo de campo de Fase 0 (HTML vs JS + selectores + robots/ToS).
- Mientras tanto, `--demo` carga cotizaciones de ejemplo para probar la API/frontend end-to-end.
