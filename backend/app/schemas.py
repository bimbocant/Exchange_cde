"""Esquemas de respuesta de la API (Pydantic)."""
from datetime import datetime

from pydantic import BaseModel


class CotizacionRanking(BaseModel):
    casa_id: int
    casa: str
    ciudad: str
    direccion: str | None = None
    latitud: float | None = None
    longitud: float | None = None
    par: str                 # ej. "USD_PYG"
    tasa: float              # tasa efectiva para el sentido pedido
    tipo: str                # compra | venta (lado de la casa usado)
    capturado_en: datetime   # frescura del dato
    origen: str
    derivado: bool = False   # True si es cross-rate calculado vía pivote
    distancia_km: float | None = None  # si el usuario mandó lat/lng


class CasaCercana(BaseModel):
    id: int
    nombre: str
    ciudad: str
    direccion: str | None = None
    latitud: float | None = None
    longitud: float | None = None
    horario: str | None = None
    distancia_km: float | None = None


class PuntoHistorico(BaseModel):
    casa_id: int
    casa: str
    moneda: str
    tipo: str
    valor: float
    capturado_en: datetime


class TasaActual(BaseModel):
    moneda: str
    moneda_local: str
    tipo: str
    valor: float
    capturado_en: datetime
    origen: str


class CasaDetalle(CasaCercana):
    tasas: list[TasaActual] = []


class LecturaIn(BaseModel):
    moneda: str
    compra: float
    venta: float


class CargaTasasIn(BaseModel):
    lecturas: list[LecturaIn]


class CargaResultado(BaseModel):
    casa_id: int
    aceptadas: int
    rechazadas: int


class EstadoFuenteOut(BaseModel):
    fuente_config_id: str
    estado: str
    racha_fallos: int
    ultima_actualizacion: datetime | None = None
    ultimo_mensaje: str | None = None


class Salud(BaseModel):
    status: str
    ciudad_mvp: str
    total_casas: int
    fuentes: list[EstadoFuenteOut]
