"""La capa de validación ("el editor") — pieza clave del producto (§7.2).

El enemigo no es que el scraper falle, es que falle en silencio devolviendo
datos equivocados. Antes de persistir un valor se chequea:
  1. número válido (no NaN, no vacío, > 0)
  2. dentro de rango plausible para ese par
  3. variación contra el último valor razonable (umbral POR PAR)
  4. coherencia interna: compra < venta
Si algo no cuadra: RECHAZAR (conservar el dato anterior) y alertar.
"""
from dataclasses import dataclass
from math import isfinite

from app.ingesta.fuentes import Fuente
from app.models import TipoCotizacion


@dataclass
class LecturaCruda:
    """Lo que devuelve un parser: una lectura compra+venta de una moneda."""
    moneda: str
    compra: float | None
    venta: float | None


@dataclass
class ResultadoValidacion:
    ok: bool
    motivo: str | None = None


def validar_lectura(
    fuente: Fuente,
    lectura: LecturaCruda,
    *,
    ultimo_compra: float | None = None,
    ultimo_venta: float | None = None,
) -> ResultadoValidacion:
    compra, venta = lectura.compra, lectura.venta

    # 1. números válidos
    for nombre, v in (("compra", compra), ("venta", venta)):
        if v is None or not isinstance(v, (int, float)) or not isfinite(v) or v <= 0:
            return ResultadoValidacion(False, f"{nombre} inválida ({v!r})")

    # 4. coherencia interna
    if compra >= venta:
        return ResultadoValidacion(False, f"compra >= venta ({compra} >= {venta})")

    rango = fuente.rango_para(lectura.moneda)
    if rango is not None:
        # 2. rango plausible
        for nombre, v in (("compra", compra), ("venta", venta)):
            if not (rango.min <= v <= rango.max):
                return ResultadoValidacion(
                    False, f"{nombre} fuera de rango [{rango.min}, {rango.max}]: {v}"
                )
        # 3. variación contra el último valor (umbral por par)
        for nombre, v, ultimo in (("compra", compra, ultimo_compra), ("venta", venta, ultimo_venta)):
            if ultimo:
                var_pct = abs(v - ultimo) / ultimo * 100
                if var_pct > rango.variacion_max_pct:
                    return ResultadoValidacion(
                        False,
                        f"variación de {nombre} {var_pct:.1f}% > {rango.variacion_max_pct}%",
                    )

    return ResultadoValidacion(True)


def tipo_de(campo: str) -> TipoCotizacion:
    return TipoCotizacion.compra if campo == "compra" else TipoCotizacion.venta
