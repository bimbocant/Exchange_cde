"""Endpoint de salud: estado del sistema y de cada fuente (interno, §10/RF11)."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import CasaDeCambio, EstadoFuente
from app.schemas import EstadoFuenteOut, Salud

router = APIRouter(tags=["salud"])


@router.get("/salud", response_model=Salud)
def salud(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(CasaDeCambio.id))) or 0
    fuentes = [
        EstadoFuenteOut(
            fuente_config_id=e.fuente_config_id,
            estado=str(e.estado),
            racha_fallos=e.racha_fallos,
            ultima_actualizacion=e.ultima_actualizacion,
            ultimo_mensaje=e.ultimo_mensaje,
        )
        for e in db.scalars(select(EstadoFuente))
    ]
    return Salud(status="ok", ciudad_mvp=settings.ciudad_mvp, total_casas=total, fuentes=fuentes)
