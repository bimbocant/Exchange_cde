"""Endpoints de casas: cercanía (Haversine) y detalle (§9, §10)."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import CasaDeCambio
from app.schemas import CasaCercana, CasaDetalle, TasaActual
from app.services.ranking import tasas_actuales
from app.utils.geo import haversine_km

router = APIRouter(prefix="/casas", tags=["casas"])


@router.get("", response_model=list[CasaCercana])
def casas_cercanas(
    lat: float | None = Query(None),
    lng: float | None = Query(None),
    radio: float | None = Query(None, description="Radio en km (opcional)"),
    ciudad: str | None = Query(None),
    db: Session = Depends(get_db),
):
    ciudad = ciudad or settings.ciudad_mvp
    casas = list(db.scalars(select(CasaDeCambio).where(CasaDeCambio.ciudad == ciudad, CasaDeCambio.activo.is_(True))))
    out: list[CasaCercana] = []
    for c in casas:
        dist = None
        if lat is not None and lng is not None and c.latitud and c.longitud:
            dist = round(haversine_km(lat, lng, c.latitud, c.longitud), 2)
            if radio is not None and dist > radio:
                continue
        out.append(
            CasaCercana(
                id=c.id, nombre=c.nombre, ciudad=c.ciudad, direccion=c.direccion,
                latitud=c.latitud, longitud=c.longitud, horario=c.horario, distancia_km=dist,
            )
        )
    out.sort(key=lambda c: (c.distancia_km is None, c.distancia_km or 0))
    return out


@router.get("/{casa_id}", response_model=CasaDetalle)
def detalle_casa(casa_id: int, db: Session = Depends(get_db)):
    casa = db.get(CasaDeCambio, casa_id)
    if casa is None:
        raise HTTPException(404, "casa no encontrada")
    tasas = [
        TasaActual(
            moneda=t.moneda, moneda_local=t.moneda_local, tipo=str(t.tipo),
            valor=t.valor, capturado_en=t.capturado_en, origen=str(t.origen),
        )
        for t in tasas_actuales(db, casa_id)
    ]
    return CasaDetalle(
        id=casa.id, nombre=casa.nombre, ciudad=casa.ciudad, direccion=casa.direccion,
        latitud=casa.latitud, longitud=casa.longitud, horario=casa.horario, tasas=tasas,
    )
