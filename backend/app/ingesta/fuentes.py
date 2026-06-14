"""Carga de la config por fuente (un solo lugar a tocar cuando un sitio cambia).

Cada fuente declara: identidad, canal/render, URL, selectores y umbrales de
validación por par. Ver §7.2 del plan.
"""
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from app.config import settings


@dataclass
class RangoValidacion:
    min: float
    max: float
    variacion_max_pct: float = 15.0  # umbral por par (ARS más laxo, ver plan §7.2)


@dataclass
class Fuente:
    id: str
    nombre: str
    ciudad: str
    pais: str
    moneda_local: str
    canal: str = "scraping"          # scraping | carga_directa | ocr
    render: str = "html"             # html | js | api
    url: str | None = None
    frecuencia_min: int = 10
    selectores: dict = field(default_factory=dict)
    validacion: dict[str, RangoValidacion] = field(default_factory=dict)
    geo: dict = field(default_factory=dict)  # direccion, latitud, longitud, horario
    activo: bool = True

    def rango_para(self, moneda: str) -> RangoValidacion | None:
        return self.validacion.get(moneda)


def _parse_fuente(d: dict, ciudad_default: str, local_default: str) -> Fuente:
    validacion = {
        moneda: RangoValidacion(**rango)
        for moneda, rango in (d.get("validacion") or {}).items()
    }
    return Fuente(
        id=d["id"],
        nombre=d["nombre"],
        ciudad=d.get("ciudad", ciudad_default),
        pais=d.get("pais", "PY"),
        moneda_local=d.get("moneda_local", local_default),
        canal=d.get("canal", "scraping"),
        render=d.get("render", "html"),
        url=d.get("url"),
        frecuencia_min=d.get("frecuencia_min", 10),
        selectores=d.get("selectores") or {},
        validacion=validacion,
        geo=d.get("geo") or {},
        activo=d.get("activo", True),
    )


def cargar_fuentes(ciudad: str | None = None) -> list[Fuente]:
    """Lee fuentes/<ciudad>.yaml. Por defecto, la ciudad del MVP."""
    ciudad = ciudad or settings.ciudad_mvp
    path = Path(settings.fuentes_dir) / f"{ciudad}.yaml"
    if not path.exists():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    fuentes_raw = data.get("fuentes", [])
    local = data.get("moneda_local", settings.moneda_local)
    return [_parse_fuente(f, ciudad, local) for f in fuentes_raw]
