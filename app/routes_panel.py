from datetime import date
from flask import Blueprint, abort, current_app, request, render_template, redirect, url_for
from flask import flash
from .services import (
    dostepne_regiony,
    policz_wskazniki,
    zestawienie_regionow,
    raporty_roku,
    zapisz_raport
)

panel_bp = Blueprint("panel", __name__)

@panel_bp.get("/")
def index():
    return "Panel wskaźników"

@panel_bp.get("/kpi")
def kpi():
    sciezka = current_app.config["SCIEZKA_DANYCH"]
    region = request.args.get("region", "PL")
    
    if region is not None and region not in dostepne_regiony(sciezka):
        abort(404, description=f"Nieznany region: {region}")
        
    # Wyliczenie zmiennych do przekazania
    wskazniki = policz_wskazniki(sciezka, region)
    zestawienie = zestawienie_regionow(sciezka)
    
    current_app.logger.info("Obliczono wskaźniki dla regionu %s", wskazniki["region"])
    
    return render_template("panel.html", wskazniki=wskazniki, zestawienie=zestawienie, dzisiaj=date.today())

@panel_bp.get("/regiony/<region:kod>")
def region(kod):
    sciezka = current_app.config["SCIEZKA_DANYCH"]
    if kod not in dostepne_regiony(sciezka):
        abort(404, description=f"Nieznany region: {kod}")
    
    # Wyliczenie zmiennych do przekazania
    wskazniki = policz_wskazniki(sciezka, kod)
    zestawienie = zestawienie_regionow(sciezka)
    
    return render_template("panel.html", wskazniki=wskazniki, zestawienie=zestawienie, dzisiaj=date.today())


ROK_DOMYSLNY = 2026
@panel_bp.get("/raporty/", defaults={"rok": ROK_DOMYSLNY})
@panel_bp.get("/raporty/<int(min=2020, max=2030):rok>")
def raport(rok):
    # Zwracamy szablon zamiast surowego HTML
    return render_template("report.html", rok=rok, zapisane=raporty_roku(rok))



@panel_bp.route("/raporty/nowy", methods=["GET", "POST"])
def nowy_raport():
    if request.method == "GET":
        return "<p>Instrukcja: Wyślij żądanie POST, aby zapisać raport.</p>"
    
    # Odczyt danych z formularza (właśnie tego Ci brakowało)
    rok = request.form.get("rok", type=int)
    region = request.form.get("region")
    
    if rok is None or region not in dostepne_regiony(current_app.config["SCIEZKA_DANYCH"]):
        abort(400, description="Niepoprawne dane formularza")
        
    if not (2020 <= rok <= 2030):
        abort(422, description="Rok poza zakresem 2020-2030")
        
    zapisz_raport(rok, region)
    
    # Komunikat flash z Zadania 3
    flash(f"Raport za rok {rok} został zapisany", "sukces")
    
    return redirect(url_for("panel.raport", rok=rok), 303)


@panel_bp.get("/stary-panel")
def stary_panel():
    return redirect(url_for("panel.kpi"), 301)
