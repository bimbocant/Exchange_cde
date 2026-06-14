"""Endpoints de cotizaciones: ranking de mejores tasas por par (§10)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.schemas import CotizacionRanking
from app.services.ranking import ranking
from app.utils.geo import haversine_km

router = APIRouter(prefix="/cotizaciones", tags=["cotizaciones"])


@router.get("", response_model=list[CotizacionRanking])
def mejores_cotizaciones(
    origen: str = Query(..., description="Moneda origen, ej. USD"),
    destino: str = Query(..., description="Moneda destino, ej. PYG"),
    ciudad: str | None = Query(None),
    lat: float | None = Query(None, description="Lat del usuario para distancia"),
    lng: float | None = Query(None),
    db: Session = Depends(get_db),
):
    ciudad = ciudad or settings.ciudad_mvp
    filas = ranking(db, origen, destino, settings.moneda_local, ciudad)
    par = f"{origen.upper()}_{destino.upper()}"
    out: list[CotizacionRanking] = []
    for f in filas:
        dist = None
        if lat is not None and lng is not None and f.casa.latitud and f.casa.longitud:
            dist = round(haversine_km(lat, lng, f.casa.latitud, f.casa.longitud), 2)
        out.append(
            CotizacionRanking(
                casa_id=f.casa.id,
                casa=f.casa.nombre,
                ciudad=f.casa.ciudad,
                direccion=f.casa.direccion,
                latitud=f.casa.latitud,
                longitud=f.casa.longitud,
                par=par,
                tasa=f.tasa,
                tipo=f.tipo,
                capturado_en=f.capturado_en,
                origen=str(f.origen),
                derivado=f.derivado,
                distancia_km=dist,
            )
        )
    return out
