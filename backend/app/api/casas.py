"""Endpoints de casas: cercanía (Haversine) y detalle (§9, §10)."""
import logging

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import CasaDeCambio
from app.schemas import CargaResultado, CargaTasasIn, CasaCercana, CasaDetalle, TasaActual
from app.services.carga_directa import cargar_tasas
from app.services.ranking import tasas_actuales
from app.utils.geo import haversine_km

logger = logging.getLogger("api.casas")
router = APIRouter(prefix="/casas", tags=["casas"])


def _verificar_token(x_admin_token: str | None) -> None:
    """Auth simple para la carga directa. En dev (token vacío) se permite con aviso."""
    if not settings.admin_token:
        logger.warning("carga directa SIN auth (ADMIN_TOKEN vacío) — solo dev")
        return
    if x_admin_token != settings.admin_token:
        raise HTTPException(401, "token inválido")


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


@router.post("/{casa_id}/tasas", response_model=CargaResultado)
def carga_directa(
    casa_id: int,
    payload: CargaTasasIn,
    db: Session = Depends(get_db),
    x_admin_token: str | None = Header(default=None),
):
    """Carga directa de tasas por la casa (canal partnership, §6 bis).
    Pasa por la misma validación que el scraping; origen = carga_directa."""
    _verificar_token(x_admin_token)
    casa = db.get(CasaDeCambio, casa_id)
    if casa is None:
        raise HTTPException(404, "casa no encontrada")
    aceptadas, rechazadas = cargar_tasas(db, casa, payload.lecturas)
    return CargaResultado(casa_id=casa_id, aceptadas=aceptadas, rechazadas=rechazadas)
