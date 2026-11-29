import json
import statistics
from datetime import date

TEVEKENYSEGEK = ["Tanulás", "Telefonozás", "Közlekedés", "Munka", "Szabadidő", "Alvás"]
ADATFAJL = "napok.json"


def nap_ellenorzese(datum, szovegek, napok):

    try:
        datum = date.fromisoformat(datum.strip()).isoformat()
    except (ValueError, AttributeError):
        raise ValueError("Hibás dátum! Példa: 2026-11-29")
    if any(nap["datum"] == datum for nap in napok):
        raise ValueError("Ez a nap már szerepel a nyilvántartásban.")
    if len(szovegek) != len(TEVEKENYSEGEK):
        raise ValueError("Hibás számú tevékenység.")
    ertekek = []
    for szoveg in szovegek:
        try:
            ertek = float(str(szoveg).strip().replace(",", "."))
        except ValueError:
            raise ValueError("Minden tevékenységhez számot adjon meg!")
        if not 0 <= ertek <= 100:
            raise ValueError("A százalék 0 és 100 között legyen!")
        ertekek.append(round(ertek, 2))
    osszesen = round(sum(ertekek), 2)
    if osszesen > 100:
        raise ValueError("Az összes százalék nem lehet több 100-nál!")
    nap = {"datum": datum}
    nap.update(zip(TEVEKENYSEGEK, ertekek))
    nap["Egyéb"] = round(100 - osszesen, 2)
    return nap


def adatok_betoltese(fajl=ADATFAJL):
    try:
        with open(fajl, "r", encoding="utf-8") as adatfajl:
            tartalom = adatfajl.read()
    except FileNotFoundError:
        return []
    if not tartalom.strip():
        return []
    try:
        adatok = json.loads(tartalom)
    except json.JSONDecodeError as hiba:
        raise ValueError("Az adatfájl nem érvényes JSON.") from hiba
    if not isinstance(adatok, list):
        raise ValueError("Az adatfájlnak listát kell tartalmaznia.")
    napok = []
    for adat in adatok:
        try:
            nap = nap_ellenorzese(
                adat["datum"], [adat[t] for t in TEVEKENYSEGEK], napok
            )
        except (KeyError, ValueError, TypeError) as hiba:
            raise ValueError("Hibás bejegyzés az adatfájlban.") from hiba
        napok.append(nap)
    return napok


def adatok_mentese(napok, fajl=ADATFAJL):
    with open(fajl, "w", encoding="utf-8") as adatfajl:
        json.dump(napok, adatfajl, ensure_ascii=False, indent=4, allow_nan=False)


def napok_listazasa(napok):
    if not napok:
        return "Nincs rögzített nap."
    sorok = []
    for nap in sorted(napok, key=lambda adat: adat["datum"]):
        sorok.append("Dátum: " + nap["datum"])
        for tevekenyseg in TEVEKENYSEGEK + ["Egyéb"]:
            sorok.append(f"  {tevekenyseg}: {nap[tevekenyseg]:.2f}%")
        sorok.append("")
    return "\n".join(sorok)


def statisztika_keszitese(napok):
    if not napok:
        return "Nincs adat a statisztikához."
    sorok = [f"Rögzített napok száma: {len(napok)}", ""]
    for tevekenyseg in TEVEKENYSEGEK + ["Egyéb"]:
        ertekek = [nap[tevekenyseg] for nap in napok]
        sorok.extend([
            tevekenyseg,
            f"  Átlag: {statistics.mean(ertekek):.2f}%",
            f"  Medián: {statistics.median(ertekek):.2f}%",
            f"  Szórás: {statistics.pstdev(ertekek):.2f} százalékpont",
            ""
        ])
    maximum = max(nap["Tanulás"] for nap in napok)
    datumok = [nap["datum"] for nap in napok if nap["Tanulás"] == maximum]
    sorok.append(f"Legmagasabb tanulási arány: {maximum:.2f}%")
    sorok.append("Érintett napok: " + ", ".join(datumok))
    return "\n".join(sorok)
