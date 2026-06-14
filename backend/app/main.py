"""App FastAPI: API + frontend estático. La API lee de la BD, nunca scrapea en
vivo (§6). El scraping corre en un scheduler aparte (in-process en el MVP)."""
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import casas, cotizaciones, salud
from app.config import settings
from app.database import SessionLocal, init_db
from app.seed import seed_casas

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_casas(db)  # asegura el dataset geo de casas desde la config
    finally:
        db.close()
    if settings.scheduler_enabled:
        from app.ingesta.scheduler import iniciar_scheduler

        iniciar_scheduler()
    yield
    if settings.scheduler_enabled:
        from app.ingesta.scheduler import detener_scheduler

        detener_scheduler()


app = FastAPI(title="Cotizaciones Triple Frontera — MVP CDE", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

app.include_router(cotizaciones.router)
app.include_router(casas.router)
app.include_router(salud.router)

if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
