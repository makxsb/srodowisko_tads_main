import logging
import os
import time
from datetime import date

from flask import Flask, g
from flask_wtf.csrf import CSRFProtect

from .commands import zarejestruj_polecenia
from .config import KONFIGURACJE
from .converters import RegionConverter
from .extensions import db, migrate
from .filters import zarejestruj_filtry
from .services import dostepne_regiony

csrf = CSRFProtect()


def create_app(nazwa_konfiguracji="rozwojowa"):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "awaryjny_klucz_123")
    app.config.from_object(KONFIGURACJE[nazwa_konfiguracji])

    @app.before_request
    def before_request():
        g.start = time.perf_counter()

    @app.after_request
    def after_request(response):
        if hasattr(g, "start"):
            czas = (time.perf_counter() - g.start) * 1000
            response.headers["X-Czas-Ms"] = f"{czas:.2f}"
        return response

    app.logger.setLevel(logging.INFO)

    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)
    csrf.init_app(app)
    zarejestruj_filtry(app)
    zarejestruj_polecenia(app)

    from . import models  # noqa: F401

    @app.context_processor
    def dane_wspolne():
        return {
            "regiony": dostepne_regiony(),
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