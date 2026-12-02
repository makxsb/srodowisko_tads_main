import os
from pathlib import Path

BAZA_KATALOGU = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "awaryjny_klucz_123")
    SCIEZKA_DANYCH = str(BAZA_KATALOGU / "dane" / "zamowienia.csv")
    WTF_I18N_ENABLED = False
    MAX_CONTENT_LENGTH = 1024 * 1024
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///panel.db")
    SQLALCHEMY_ECHO = False


class RozwojowaConfig(Config):
    DEBUG = True


class ProdukcyjnaConfig(Config):
    DEBUG = False


KONFIGURACJE = {
    "rozwojowa": RozwojowaConfig,
    "produkcyjna": ProdukcyjnaConfig,
}