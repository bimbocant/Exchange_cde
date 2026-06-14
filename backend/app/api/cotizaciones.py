"""Endpoints de cotizaciones: ranking de mejores tasas por par e histórico (§10)."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import CasaDeCambio, Cotizacion, TipoCotizacion
from app.schemas import CotizacionRanking, PuntoHistorico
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


@router.get("/historico", response_model=list[PuntoHistorico])
def historico(
    par: str = Query(..., description="Par cruda moneda_local, ej. USD_PYG"),
    tipo: TipoCotizacion | None = Query(None),
    desde: datetime | None = Query(None),
    hasta: datetime | None = Query(None),
    casa_id: int | None = Query(None),
    limit: int = Query(500, le=5000),
    db: Session = Depends(get_db),
):
    """Serie histórica de una moneda (vs local) a partir de las cotizaciones crudas."""
    try:
        moneda, _local = par.upper().split("_", 1)
    except ValueError:
        raise HTTPException(422, "par inválido (esperado MONEDA_LOCAL, ej. USD_PYG)")

    q = (
        select(Cotizacion, CasaDeCambio.nombre)
        .join(CasaDeCambio, Cotizacion.casa_id == CasaDeCambio.id)
        .where(Cotizacion.moneda == moneda, Cotizacion.validado.is_(True))
        .order_by(Cotizacion.capturado_en.desc())
        .limit(limit)
    )
    if tipo:
        q = q.where(Cotizacion.tipo == tipo)
    if desde:
        q = q.where(Cotizacion.capturado_en >= desde)
    if hasta:
        q = q.where(Cotizacion.capturado_en <= hasta)
    if casa_id:
        q = q.where(Cotizacion.casa_id == casa_id)

    return [
        PuntoHistorico(
            casa_id=c.casa_id, casa=nombre, moneda=c.moneda,
            tipo=str(c.tipo), valor=c.valor, capturado_en=c.capturado_en,
        )
        for c, nombre in db.execute(q).all()
    ]
