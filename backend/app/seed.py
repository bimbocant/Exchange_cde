"""Seed del dataset geo de casas (activo del producto, §9) desde la config de
fuentes, y datos demo de cotizaciones para probar la API sin scraping en vivo
(recordar: en Fase 0 varias fuentes devolvieron 403).

Uso:
    python -m app.seed          # crea tablas + casas desde la config
    python -m app.seed --demo   # además inyecta cotizaciones demo
"""
import sys

from sqlalchemy import select

from app.database import SessionLocal, init_db
from app.ingesta.fuentes import cargar_fuentes
from app.models import CasaDeCambio, Cotizacion, OrigenDato, TipoCotizacion

# Cotizaciones demo plausibles (USD/PYG, BRL/PYG) para Ciudad del Este.
_DEMO = {
    "valor_cambios_cde": {"USD": (7180, 7250), "BRL": (1300, 1340)},
    "ita_cambios_cde": {"USD": (7170, 7260), "BRL": (1295, 1345)},
    "cambios_alberdi_cde": {"USD": (7185, 7240), "BRL": (1305, 1335)},
}


def seed_casas(db) -> int:
    creadas = 0
    for f in cargar_fuentes():
        existe = db.scalar(select(CasaDeCambio).where(CasaDeCambio.fuente_config_id == f.id))
        if existe:
            continue
        db.add(
            CasaDeCambio(
                nombre=f.nombre, ciudad=f.ciudad, pais=f.pais, fuente_config_id=f.id,
                direccion=f.geo.get("direccion"), latitud=f.geo.get("latitud"),
                longitud=f.geo.get("longitud"), horario=f.geo.get("horario"),
            )
        )
        creadas += 1
    db.commit()
    return creadas


def seed_demo(db) -> int:
    n = 0
    for fuente_id, monedas in _DEMO.items():
        casa = db.scalar(select(CasaDeCambio).where(CasaDeCambio.fuente_config_id == fuente_id))
        if casa is None:
            continue
        for moneda, (compra, venta) in monedas.items():
            for tipo, valor in ((TipoCotizacion.compra, compra), (TipoCotizacion.venta, venta)):
                db.add(
                    Cotizacion(
                        casa_id=casa.id, moneda=moneda, moneda_local="PYG",
                        tipo=tipo, valor=valor, origen=OrigenDato.seed, validado=True,
                    )
                )
                n += 1
    db.commit()
    return n


def main() -> None:
    init_db()
    db = SessionLocal()
    try:
        print(f"casas creadas: {seed_casas(db)}")
        if "--demo" in sys.argv:
            print(f"cotizaciones demo: {seed_demo(db)}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
