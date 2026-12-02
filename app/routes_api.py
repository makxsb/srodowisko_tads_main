from decimal import Decimal
from flask import Blueprint, abort, jsonify, request

from .services import dostepne_regiony, policz_wskazniki, raporty_roku, zapisz_raport

api_bp = Blueprint("api", __name__)


def _jako_liczby(slownik):
    return {k: float(v) if isinstance(v, Decimal) else v for k, v in slownik.items()}


@api_bp.get("/kpi")
def api_kpi():
    region = request.args.get("region")
    rok = request.args.get("rok", type=int)

    if region is not None and region not in dostepne_regiony():
        abort(404, description=f"Nieznany region: {region}")

    wynik = policz_wskazniki(region, rok)
    return jsonify(_jako_liczby(wynik))


@api_bp.get("/raporty")
def api_raporty():
    rok = request.args.get("rok", default=2026, type=int)
    return jsonify({"rok": rok, "raporty": raporty_roku(rok)})


@api_bp.post("/raporty")
def api_nowy_raport():
    dane = request.get_json(silent=True) or {}
    rok = dane.get("rok")
    region = dane.get("region")
    if not isinstance(rok, int) or region not in dostepne_regiony():
        abort(400, description="Niepoprawne dane JSON")
    zapisz_raport(rok, region)
    return jsonify({"rok": rok, "region": region}), 201