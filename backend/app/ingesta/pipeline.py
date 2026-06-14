"""Pipeline por fuente: fetch -> parse -> normalizar -> VALIDAR -> persistir -> marcar estado.

Aislamiento (§7.2): un fallo de una fuente se captura, se loguea y se marca su
estado; NUNCA propaga ni tumba al resto.
"""
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ingesta.fuentes import Fuente, cargar_fuentes
from app.ingesta.scraper import fetch_y_parse
from app.ingesta.validacion import LecturaCruda, tipo_de, validar_lectura
from app.models import (
    CasaDeCambio,
    Cotizacion,
    EstadoFuente,
    EstadoFuenteEnum,
    OrigenDato,
    TipoCotizacion,
    utcnow,
)

logger = logging.getLogger("ingesta")
RACHA_DEGRADADA = 3  # fallos seguidos para marcar degradada/caida (§7.2)


def _casa_de(db: Session, fuente: Fuente) -> CasaDeCambio:
    casa = db.scalar(select(CasaDeCambio).where(CasaDeCambio.fuente_config_id == fuente.id))
    if casa is None:
        casa = CasaDeCambio(
            nombre=fuente.nombre,
            ciudad=fuente.ciudad,
            pais=fuente.pais,
            fuente_config_id=fuente.id,
            direccion=fuente.geo.get("direccion"),
            latitud=fuente.geo.get("latitud"),
            longitud=fuente.geo.get("longitud"),
            horario=fuente.geo.get("horario"),
        )
        db.add(casa)
        db.flush()
    return casa


def _ultimo_valor(db: Session, casa_id: int, moneda: str, tipo: TipoCotizacion) -> float | None:
    return db.scalar(
        select(Cotizacion.valor)
        .where(
            Cotizacion.casa_id == casa_id,
            Cotizacion.moneda == moneda,
            Cotizacion.tipo == tipo,
            Cotizacion.validado.is_(True),
        )
        .order_by(Cotizacion.capturado_en.desc())
        .limit(1)
    )


def _estado(db: Session, fuente_id: str) -> EstadoFuente:
    est = db.get(EstadoFuente, fuente_id)
    if est is None:
        est = EstadoFuente(fuente_config_id=fuente_id)
        db.add(est)
    return est


def persistir_lecturas(
    db: Session,
    casa: CasaDeCambio,
    fuente: Fuente,
    lecturas: list[LecturaCruda],
    origen: OrigenDato,
) -> tuple[int, int]:
    """Valida y persiste lecturas para una casa. Devuelve (aceptadas, rechazadas).

    Común a scraping y carga directa: el canal solo cambia el 'fetch' y el `origen`."""
    aceptadas = rechazadas = 0
    for lec in lecturas:
        prev_c = _ultimo_valor(db, casa.id, lec.moneda, TipoCotizacion.compra)
        prev_v = _ultimo_valor(db, casa.id, lec.moneda, TipoCotizacion.venta)
        res = validar_lectura(fuente, lec, ultimo_compra=prev_c, ultimo_venta=prev_v)
        if not res.ok:
            rechazadas += 1
            logger.warning("RECHAZADO %s %s: %s", fuente.id, lec.moneda, res.motivo)
            continue  # conservar dato anterior (degradar con elegancia)
        for campo, valor in (("compra", lec.compra), ("venta", lec.venta)):
            db.add(
                Cotizacion(
                    casa_id=casa.id,
                    moneda=lec.moneda,
                    moneda_local=fuente.moneda_local,
                    tipo=tipo_de(campo),
                    valor=valor,
                    origen=origen,
                    validado=True,
                )
            )
        aceptadas += 1
    return aceptadas, rechazadas


def correr_fuente(db: Session, fuente: Fuente) -> None:
    """Corre una fuente con aislamiento total de errores."""
    est = _estado(db, fuente.id)
    try:
        lecturas = fetch_y_parse(fuente)
        casa = _casa_de(db, fuente)
        aceptadas, rechazadas = persistir_lecturas(db, casa, fuente, lecturas, OrigenDato.scraping)
        est.ultimo_exito = utcnow()
        est.ultima_actualizacion = utcnow()
        est.racha_fallos = 0
        est.estado = EstadoFuenteEnum.ok
        est.ultimo_mensaje = f"ok: {aceptadas} aceptadas, {rechazadas} rechazadas"
        db.commit()
        logger.info("[%s] %s", fuente.id, est.ultimo_mensaje)
    except Exception as exc:  # aislamiento: no propaga
        db.rollback()
        est = _estado(db, fuente.id)
        est.ultimo_fallo = utcnow()
        est.racha_fallos += 1
        est.estado = (
            EstadoFuenteEnum.caida if est.racha_fallos >= RACHA_DEGRADADA else EstadoFuenteEnum.degradada
        )
        est.ultimo_mensaje = f"{type(exc).__name__}: {exc}"
        db.commit()
        logger.error("[%s] FALLO (%s): %s", fuente.id, est.racha_fallos, exc)


def correr_todas(db: Session, ciudad: str | None = None) -> None:
    for fuente in cargar_fuentes(ciudad):
        if fuente.activo and fuente.canal == "scraping":
            correr_fuente(db, fuente)
