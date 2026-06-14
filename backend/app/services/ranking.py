"""Derivación de pares de usuario a partir de cotizaciones crudas (§8 del plan).

La casa cotiza MONEDA EXTRANJERA vs LOCAL (compra/venta). El usuario pide
origen->destino ("tengo origen, quiero destino"). Resolución:

- origen extranjera, destino = local:  la casa COMPRA la extranjera -> usar 'compra';
  más alto = mejor (más local). Orden DESC.
- origen = local, destino extranjera:  la casa VENDE la extranjera -> usar 'venta';
  más bajo = mejor (menos local por unidad). Orden ASC.
- ninguna es local (cross-rate): se deriva por pivote local dentro de la misma casa
  y se marca derivado=True (mostrar con honestidad).
"""
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import CasaDeCambio, Cotizacion, TipoCotizacion


@dataclass
class FilaRanking:
    casa: CasaDeCambio
    tasa: float
    tipo: str
    capturado_en: object
    origen: str
    derivado: bool = False


def _ultima_cotizacion(db: Session, casa_id: int, moneda: str, tipo: TipoCotizacion) -> Cotizacion | None:
    return db.scalar(
        select(Cotizacion)
        .where(
            Cotizacion.casa_id == casa_id,
            Cotizacion.moneda == moneda,
            Cotizacion.tipo == tipo,
            Cotizacion.validado.is_(True),
        )
        .order_by(Cotizacion.capturado_en.desc())
        .limit(1)
    )


def _casas(db: Session, ciudad: str | None) -> list[CasaDeCambio]:
    q = select(CasaDeCambio).where(CasaDeCambio.activo.is_(True))
    if ciudad:
        q = q.where(CasaDeCambio.ciudad == ciudad)
    return list(db.scalars(q))


def ranking(
    db: Session, origen: str, destino: str, local: str, ciudad: str | None = None
) -> list[FilaRanking]:
    origen, destino, local = origen.upper(), destino.upper(), local.upper()
    filas: list[FilaRanking] = []

    for casa in _casas(db, ciudad):
        if destino == local:  # vendo moneda extranjera a la casa -> compra
            c = _ultima_cotizacion(db, casa.id, origen, TipoCotizacion.compra)
            if c:
                filas.append(FilaRanking(casa, c.valor, "compra", c.capturado_en, c.origen, False))
        elif origen == local:  # compro moneda extranjera a la casa -> venta
            c = _ultima_cotizacion(db, casa.id, destino, TipoCotizacion.venta)
            if c:
                filas.append(FilaRanking(casa, c.valor, "venta", c.capturado_en, c.origen, False))
        else:  # cross-rate derivado por pivote local
            fila = _cross(db, casa, origen, destino)
            if fila:
                filas.append(fila)

    # Mejor primero. "tasa" = precio en local (casos directos) o destino-por-origen (cross).
    # Solo cuando el origen es la moneda local conviene la tasa (venta) más baja -> ascendente;
    # en el resto (destino local o cross), más alto = mejor -> descendente.
    reverse = origen != local
    filas.sort(key=lambda f: f.tasa, reverse=reverse)
    return filas


def _cross(db: Session, casa: CasaDeCambio, origen: str, destino: str) -> FilaRanking | None:
    """origen -> local -> destino dentro de la misma casa.
    Vendo 'origen' (compra de la casa) y compro 'destino' (venta de la casa).
    Tasa implícita = compra(origen) / venta(destino) en unidades de destino por origen."""
    c_org = _ultima_cotizacion(db, casa.id, origen, TipoCotizacion.compra)
    c_dst = _ultima_cotizacion(db, casa.id, destino, TipoCotizacion.venta)
    if not (c_org and c_dst) or c_dst.valor == 0:
        return None
    tasa = c_org.valor / c_dst.valor
    capturado = min(c_org.capturado_en, c_dst.capturado_en)  # frescura = la más vieja
    return FilaRanking(casa, tasa, "derivado", capturado, "derivado", True)


def tasas_actuales(db: Session, casa_id: int) -> list[Cotizacion]:
    """Última cotización validada por (moneda, tipo) de una casa."""
    sub = (
        select(
            Cotizacion.moneda,
            Cotizacion.tipo,
            func.max(Cotizacion.capturado_en).label("ult"),
        )
        .where(Cotizacion.casa_id == casa_id, Cotizacion.validado.is_(True))
        .group_by(Cotizacion.moneda, Cotizacion.tipo)
        .subquery()
    )
    q = (
        select(Cotizacion)
        .join(
            sub,
            (Cotizacion.moneda == sub.c.moneda)
            & (Cotizacion.tipo == sub.c.tipo)
            & (Cotizacion.capturado_en == sub.c.ult),
        )
        .where(Cotizacion.casa_id == casa_id)
    )
    return list(db.scalars(q))
