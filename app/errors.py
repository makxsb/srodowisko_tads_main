from flask import request, jsonify, render_template
from werkzeug.exceptions import HTTPException

def zarejestruj_obsluge_bledow(app):
    @app.errorhandler(HTTPException)
    def obsluga_wyjatkow(blad):
        if request.path.startswith("/api"):
            return jsonify(blad=blad.description, kod=blad.code), blad.code
            
        # Zastępujemy surowy string wywołaniem szablonu:
        return render_template("errors/error.html", kod=blad.code, opis=blad.description), blad.code
