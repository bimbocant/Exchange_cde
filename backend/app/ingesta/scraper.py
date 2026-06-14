"""Fetch + parse de fuentes web (HTML plano). Source-agnostic: lee selectores
de la config (§7.2). El render 'js'/'api' queda pendiente (ver Fase 0: varios
sitios devuelven 403, requerirán UA realista o navegador headless).
"""
import httpx
from bs4 import BeautifulSoup

from app.config import settings
from app.ingesta.fuentes import Fuente
from app.ingesta.validacion import LecturaCruda


def _num(texto: str | None) -> float | None:
    """Normaliza '7.250,50' / '7,250.50' / '6.900' a float, o None."""
    if not texto:
        return None
    s = "".join(ch for ch in texto if ch.isdigit() or ch in ",.")
    if not s:
        return None
    # Si hay ambos separadores, el último es el decimal.
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        # coma como decimal solo si hay 1-2 dígitos después; si no, es de miles
        entero, _, dec = s.rpartition(",")
        s = f"{entero}.{dec}" if len(dec) in (1, 2) else s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def fetch_html(url: str) -> str:
    headers = {"User-Agent": settings.scraper_user_agent}
    resp = httpx.get(url, headers=headers, timeout=15.0, follow_redirects=True)
    resp.raise_for_status()
    return resp.text


def parse_html(html: str, fuente: Fuente) -> list[LecturaCruda]:
    """Parser genérico por selectores CSS. Espera filas con moneda/compra/venta."""
    sel = fuente.selectores
    soup = BeautifulSoup(html, "html.parser")
    lecturas: list[LecturaCruda] = []
    for fila in soup.select(sel.get("fila", "tr")):
        moneda_el = fila.select_one(sel.get("moneda", ""))
        compra_el = fila.select_one(sel.get("compra", ""))
        venta_el = fila.select_one(sel.get("venta", ""))
        if not (moneda_el and compra_el and venta_el):
            continue
        lecturas.append(
            LecturaCruda(
                moneda=moneda_el.get_text(strip=True).upper(),
                compra=_num(compra_el.get_text()),
                venta=_num(venta_el.get_text()),
            )
        )
    return lecturas


def fetch_y_parse(fuente: Fuente) -> list[LecturaCruda]:
    if fuente.render != "html" or not fuente.url:
        raise NotImplementedError(
            f"render '{fuente.render}' aún no implementado para {fuente.id} (ver Fase 0)"
        )
    return parse_html(fetch_html(fuente.url), fuente)
