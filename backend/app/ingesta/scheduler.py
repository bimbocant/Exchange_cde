"""Scheduler de ingesta (APScheduler in-process, stack liviano del MVP §12).

Cada fuente con su frecuencia + jitter para no pegar todas al mismo segundo.
Idempotente: una corrida no rompe nada si se solapa (max_instances=1).
"""
import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal
from app.ingesta.fuentes import cargar_fuentes
from app.ingesta.pipeline import correr_fuente

logger = logging.getLogger("scheduler")
_scheduler: BackgroundScheduler | None = None


def _job_fuente(fuente_id: str) -> None:
    from app.ingesta.fuentes import cargar_fuentes as _cargar

    fuente = next((f for f in _cargar() if f.id == fuente_id), None)
    if fuente is None:
        return
    db = SessionLocal()
    try:
        correr_fuente(db, fuente)
    finally:
        db.close()


def iniciar_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler:
        return _scheduler
    sched = BackgroundScheduler(timezone="America/Asuncion")
    for fuente in cargar_fuentes():
        if not (fuente.activo and fuente.canal == "scraping"):
            continue
        sched.add_job(
            _job_fuente,
            "interval",
            minutes=fuente.frecuencia_min,
            args=[fuente.id],
            id=f"fuente:{fuente.id}",
            jitter=30,
            max_instances=1,
            coalesce=True,
        )
        logger.info("programada fuente %s cada %d min", fuente.id, fuente.frecuencia_min)
    sched.start()
    _scheduler = sched
    return sched


def detener_scheduler() -> None:
    global _scheduler
    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None
