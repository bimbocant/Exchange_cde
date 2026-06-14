"""Carga directa de tasas por la casa (canal partnership, §6 bis del plan).

Reusa la MISMA capa de validación y persistencia que el scraping; solo cambia
el origen del dato. Si la casa tiene config de fuente, usa sus rangos de
validación; si no, valida con una fuente mínima (número válido + compra<venta).
"""
from sqlalchemy.orm import Session

from app.config import settings
from app.ingesta.fuentes import Fuente, cargar_fuentes
from app.ingesta.pipeline import persistir_lecturas
from app.ingesta.validacion import LecturaCruda
from app.models import CasaDeCambio, OrigenDato


def _fuente_para(casa: CasaDeCambio) -> Fuente:
    """Config de fuente de la casa (para rangos de validación) o una mínima."""
    if casa.fuente_config_id:
        for f in cargar_fuentes(casa.ciudad):
            if f.id == casa.fuente_config_id:
                return f
    return Fuente(
        id=f"carga_directa:{casa.id}",
        nombre=casa.nombre,
        ciudad=casa.ciudad,
        pais=casa.pais,
        moneda_local=settings.moneda_local,
        canal="carga_directa",
    )


def cargar_tasas(db: Session, casa: CasaDeCambio, lecturas_in) -> tuple[int, int]:
    fuente = _fuente_para(casa)
    lecturas = [LecturaCruda(moneda=l.moneda.upper(), compra=l.compra, venta=l.venta) for l in lecturas_in]
    aceptadas, rechazadas = persistir_lecturas(db, casa, fuente, lecturas, OrigenDato.carga_directa)
    db.commit()
    return aceptadas, rechazadas
