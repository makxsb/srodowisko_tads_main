import logging
import os
import time
from datetime import date

from flask import Flask, g
from flask_wtf.csrf import CSRFProtect

from .config import KONFIGURACJE
from .converters import RegionConverter
from .filters import zarejestruj_filtry
from .services import dostepne_regiony

csrf = CSRFProtect()


def create_app(nazwa_konfiguracji="rozwojowa"):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "awaryjny_klucz_123")

    @app.before_request
    def before_request():
        g.start = time.perf_counter()

    @app.after_request
    def after_request(response):
        if hasattr(g, "start"):
            czas = (time.perf_counter() - g.start) * 1000
            response.headers["X-Czas-Ms"] = f"{czas:.2f}"
        return response

    app.config.from_object(KONFIGURACJE[nazwa_konfiguracji])
    app.logger.setLevel(logging.INFO)

    csrf.init_app(app)
    zarejestruj_filtry(app)

    @app.context_processor
    def dane_wspolne():
        return {
            "regiony": dostepne_regiony(app.config["SCIEZKA_DANYCH"]),
            "rok_biezacy": date.today().year,
        }

    from .routes_api import api_bp
    from .routes_panel import panel_bp

    app.url_map.converters["region"] = RegionConverter

    app.register_blueprint(panel_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(api_bp, url_prefix="/api/v2", name="api_v2")

    from .errors import zarejestruj_obsluge_bledow

    zarejestruj_obsluge_bledow(app)

    return app