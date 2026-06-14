"""Modelo de datos (ver §8 del plan).

Decisión clave: la casa cotiza una MONEDA EXTRANJERA contra su MONEDA LOCAL
(compra/venta de esa moneda). Se guarda la cotización CRUDA; los pares de
usuario / cross-rates se derivan en la capa de API.
"""
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TipoCotizacion(str, Enum):
    compra = "compra"  # precio al que la casa COMPRA la moneda extranjera
    venta = "venta"    # precio al que la casa VENDE la moneda extranjera


class OrigenDato(str, Enum):
    scraping = "scraping"
    carga_directa = "carga_directa"
    ocr = "ocr"
    seed = "seed"


class EstadoFuenteEnum(str, Enum):
    ok = "ok"
    degradada = "degradada"
    caida = "caida"


class CasaDeCambio(Base):
    __tablename__ = "casa_de_cambio"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String, nullable=False)
    ciudad: Mapped[str] = mapped_column(String, index=True)
    pais: Mapped[str] = mapped_column(String)
    direccion: Mapped[str | None] = mapped_column(String, nullable=True)
    latitud: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitud: Mapped[float | None] = mapped_column(Float, nullable=True)
    horario: Mapped[str | None] = mapped_column(String, nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    fuente_config_id: Mapped[str | None] = mapped_column(String, index=True, nullable=True)

    cotizaciones: Mapped[list["Cotizacion"]] = relationship(back_populates="casa")


class Cotizacion(Base):
    """Cotización cruda: moneda extranjera vs moneda local, compra/venta. Insert-only (histórico)."""

    __tablename__ = "cotizacion"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    casa_id: Mapped[int] = mapped_column(ForeignKey("casa_de_cambio.id"), index=True)
    moneda: Mapped[str] = mapped_column(String, index=True)        # extranjera (USD, BRL, ARS...)
    moneda_local: Mapped[str] = mapped_column(String, index=True)  # local de la casa (PYG en CDE)
    tipo: Mapped[TipoCotizacion] = mapped_column(String, index=True)
    valor: Mapped[float] = mapped_column(Float, nullable=False)
    capturado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    origen: Mapped[OrigenDato] = mapped_column(String, default=OrigenDato.scraping)
    validado: Mapped[bool] = mapped_column(Boolean, default=False)

    casa: Mapped[CasaDeCambio] = relationship(back_populates="cotizaciones")


class EstadoFuente(Base):
    __tablename__ = "estado_fuente"

    fuente_config_id: Mapped[str] = mapped_column(String, primary_key=True)
    ultimo_exito: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ultimo_fallo: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    racha_fallos: Mapped[int] = mapped_column(Integer, default=0)
    ultima_actualizacion: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    estado: Mapped[EstadoFuenteEnum] = mapped_column(String, default=EstadoFuenteEnum.ok)
    ultimo_mensaje: Mapped[str | None] = mapped_column(String, nullable=True)
