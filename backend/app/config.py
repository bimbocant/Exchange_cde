"""Configuración de la app (lee de entorno / .env)."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent  # .../backend


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./cde.db"
    ciudad_mvp: str = "ciudad_del_este"
    moneda_local: str = "PYG"
    scheduler_enabled: bool = True
    scraper_user_agent: str = "CotizacionesTripleFrontera/0.1"

    # Token para autorizar la carga directa de tasas (canal partnership).
    # Vacío en dev = endpoint abierto (se loguea advertencia). Definir en prod.
    admin_token: str = ""

    # Ruta a las configs de fuentes por ciudad.
    fuentes_dir: Path = BASE_DIR / "fuentes"


settings = Settings()
