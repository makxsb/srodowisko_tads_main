import csv
import io


def wczytaj_zamowienia(sciezka):
    with open(sciezka, encoding="utf-8", newline="") as plik:
        return list(csv.DictReader(plik))


def dostepne_regiony(sciezka):
    return sorted({z["region"] for z in wczytaj_zamowienia(sciezka)})


def policz_wskazniki(sciezka, region=None, rok=None):
    zamowienia = wczytaj_zamowienia(sciezka)
    if region:
        zamowienia = [z for z in zamowienia if z["region"] == region]
    if rok is not None:
        zamowienia = [z for z in zamowienia if z["data"].startswith(str(rok))]

    przychod = sum(float(z["przychod"]) for z in zamowienia)
    koszt = sum(float(z["koszt"]) for z in zamowienia)
    marza = (przychod - koszt) / przychod if przychod > 0 else 0.0

    return {
        "region": region or "wszystkie",
        "przychod": przychod,
        "koszt": koszt,
        "marza": marza,
        "liczba_zamowien": len(zamowienia),
    }


def zestawienie_regionow(sciezka):
    kody = sorted(dostepne_regiony(sciezka))
    return [policz_wskazniki(sciezka, r) for r in kody]


lista_RAPORTY = []


def zapisz_raport(rok, region, uwagi=""):
    lista_RAPORTY.append({"rok": rok, "region": region, "uwagi": uwagi})


def raporty_roku(rok):
    return [r for r in lista_RAPORTY if r.get("rok") == rok]


def wykaz_raportow():
    return list(lista_RAPORTY)


def wczytaj_zbior(strumien):
    surowe = strumien.read()
    tekst = surowe.decode("utf-8")
    czytnik = csv.DictReader(io.StringIO(tekst))
    wymagane = {"data", "region", "przychod", "koszt"}
    obecne = set(czytnik.fieldnames or [])
    brakujace = sorted(wymagane - obecne)
    if brakujace:
        raise ValueError(f"brak kolumn: {', '.join(brakujace)}")
    wiersze = list(czytnik)
    return len(wiersze)