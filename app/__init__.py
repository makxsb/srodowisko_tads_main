import os
import time
import logging
from datetime import date
from .filters import zarejestruj_filtry
from .services import dostepne_regiony

from flask import Flask, g

from .config import KONFIGURACJE
from .converters import RegionConverter

import os
from flask import Flask

def create_app(nazwa_konfiguracji="rozwojowa"):
    app = Flask(__name__)
    
    # DODAJ TĘ LINIJKĘ (odpowiada za wczytanie klucza sesji):
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'awaryjny_klucz_123')
    
    # ... reszta Twojego kodu (app.config.from_object, rejestracja filtrów, blueprintów itd.) ...

    zarejestruj_filtry(app)
    
    @app.context_processor
    def dane_wspolne():
            return {
            "regiony": dostepne_regiony(app.config["SCIEZKA_DANYCH"]),
            "rok_biezacy": date.today().year,
        }
    

    @app.before_request
    def before_request():
        g.start = time.perf_counter()

    @app.after_request
    def after_request(response):
        if hasattr(g, 'start'):
            czas = (time.perf_counter() - g.start) * 1000
            response.headers['X-Czas-Ms'] = f"{czas:.2f}"
        return response

    app.config.from_object(KONFIGURACJE[nazwa_konfiguracji])
    app.logger.setLevel(logging.INFO)

    from .routes_api import api_bp
    from .routes_panel import panel_bp

    app.url_map.converters["region"] = RegionConverter

    app.register_blueprint(panel_bp)
    app.register_blueprint(api_bp, url_prefix="/api")


    app.register_blueprint(api_bp, url_prefix="/api/v2", name="api_v2")

    # Rejestracja ujednoliconej obsługi błędów
    from .errors import zarejestruj_obsluge_bledow
    zarejestruj_obsluge_bledow(app)

    return app