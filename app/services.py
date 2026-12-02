import csv
import io
from datetime import date
from decimal import Decimal, InvalidOperation

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .models import Raport, Zamowienie

WYMAGANE_KOLUMNY = {"data", "region", "przychod", "koszt"}


def wczytaj_zbior(strumien):
    tekst = strumien.read().decode("utf-8")
    odczyt = csv.DictReader(io.StringIO(tekst))
    brak = WYMAGANE_KOLUMNY - set(odczyt.fieldnames or [])
    if brak:
        raise ValueError("brak kolumn: " + ", ".join(sorted(brak)))

    numer = 1
    try:
        for numer, w in enumerate(odczyt, start=2):
            zamowienie = Zamowienie(
                data=date.fromisoformat(w["data"].strip()),
                region=w["region"].strip(),
                przychod=Decimal(w["przychod"].strip()),
                koszt=Decimal(w["koszt"].strip()),
            )
            db.session.add(zamowienie)
        db.session.commit()
    except (ValueError, InvalidOperation) as blad:
        db.session.rollback()
        raise ValueError(f"wiersz {numer}: niepoprawna data lub liczba") from blad

    return numer - 1


def dostepne_regiony():
    zapytanie = db.select(Zamowienie.region).distinct().order_by(Zamowienie.region)
    return list(db.session.scalars(zapytanie).all())


def _zawez(zapytanie, region, rok):
    if region:
        zapytanie = zapytanie.where(Zamowienie.region == region)
    if rok is not None:
        zapytanie = zapytanie.where(
            Zamowienie.data >= date(rok, 1, 1),
            Zamowienie.data < date(rok + 1, 1, 1),
        )
    return zapytanie


def policz_wskazniki(region=None, rok=None):
    zapytanie = _zawez(
        db.select(
            func.count().label("liczba_zamowien"),
            func.coalesce(func.sum(Zamowienie.przychod), 0).label("przychod"),
            func.coalesce(func.sum(Zamowienie.koszt), 0).label("koszt"),
        ),
        region,
        rok,
    )
    wiersz = db.session.execute(zapytanie).one()
    przychod = Decimal(wiersz.przychod).quantize(Decimal("0.01"))
    koszt = Decimal(wiersz.koszt).quantize(Decimal("0.01"))
    marza = ((przychod - koszt) / przychod).quantize(Decimal("0.0001")) if przychod > 0 else Decimal("0")

    return {
        "region": region or "wszystkie",
        "liczba_zamowien": wiersz.liczba_zamowien,
        "przychod": przychod,
        "koszt": koszt,
        "marza": marza,
    }


def zestawienie_regionow():
    zapytanie = (
        db.select(
            Zamowienie.region.label("region"),
            func.count().label("liczba_zamowien"),
            func.coalesce(func.sum(Zamowienie.przychod), 0).label("przychod"),
            func.coalesce(func.sum(Zamowienie.koszt), 0).label("koszt"),
        )
        .group_by(Zamowienie.region)
        .order_by(Zamowienie.region)
    )
    wyniki = []
    for wiersz in db.session.execute(zapytanie).all():
        przychod = Decimal(wiersz.przychod).quantize(Decimal("0.01"))
        koszt = Decimal(wiersz.koszt).quantize(Decimal("0.01"))
        marza = ((przychod - koszt) / przychod).quantize(Decimal("0.0001")) if przychod > 0 else Decimal("0")
        wyniki.append(
            {
                "region": wiersz.region,
                "liczba_zamowien": wiersz.liczba_zamowien,
                "przychod": przychod,
                "koszt": koszt,
                "marza": marza,
            }
        )
    return wyniki


def zapisz_raport(rok, region, uwagi="", szczegoly=False):
    raport = Raport(rok=rok, region=region, uwagi=uwagi, szczegoly=szczegoly)
    db.session.add(raport)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None
    return raport


def wykaz_raportow():
    zapytanie = db.select(Raport).order_by(Raport.rok.desc(), Raport.region.asc())
    return list(db.session.scalars(zapytanie).all())


def raporty_roku(rok):
    zapytanie = db.select(Raport).where(Raport.rok == rok).order_by(Raport.region.asc())
    return [{"rok": r.rok, "region": r.region, "uwagi": r.uwagi} for r in db.session.scalars(zapytanie).all()]