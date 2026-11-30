import tkinter as tk
from tkinter import messagebox

import json
from datetime import date
from statistics import mean, median, pstdev

TEVEKENYSEGEK = ["Tanulás", "Telefonozás", "Közlekedés", "Munka", "Szabadidő", "Alvás"]
ADATFAJL = "Snapok.json"


def nap_ellenorzese(datum, szovegek, napok):
    try:
        datum = date.fromisoformat(datum).isoformat()
    except ValueError:
        raise ValueError("A dátum nem érvényes. Használj ÉÉÉÉ-HH-NN alakot.")

    for nap in napok:
        if nap["datum"] == datum:
            raise ValueError("Ehhez a dátumhoz már van rögzítve nap.")

    if len(szovegek) != len(TEVEKENYSEGEK):
        raise ValueError("Hibás számú tevékenység lett megadva.")

    ertekek = []

    for szoveg in szovegek:
        szoveg = str(szoveg).strip().replace(",", ".")

        try:
            ertek = float(szoveg)
        except ValueError:
            raise ValueError("Minden mezőbe számot kell írni.")

        if ertek < 0 or ertek > 100:
            raise ValueError("Minden érték 0 és 100 közé essen.")

        ertekek.append(ertek)

    osszeg = sum(ertekek)

    if osszeg > 100:
        raise ValueError("Az értékek összege nem lehet több 100 százaléknál.")

    egyeb = 100 - osszeg

    nap = {"datum": datum}

    for nev, ertek in zip(TEVEKENYSEGEK, ertekek):
        nap[nev] = ertek

    nap["Egyéb"] = egyeb

    return nap


def adatok_betoltese(fajl):
    try:
        with open(fajl, "r", encoding="utf-8") as f:
            tartalom = f.read()
    except FileNotFoundError:
        return []

    if tartalom.strip() == "":
        return []

    try:
        napok = json.loads(tartalom)
    except json.JSONDecodeError:
        raise ValueError("A napok.json fájl hibás JSON-t tartalmaz.")

    if not isinstance(napok, list):
        raise ValueError("A napok.json fájl tartalma nem lista.")

    uj_napok = []

    for nap in napok:
        uj_napok.append(nap_ellenorzese(
            nap["datum"],
            [nap[nev] for nev in TEVEKENYSEGEK],
            uj_napok
        ))

    return uj_napok


def adatok_mentese(napok, fajl):
    with open(fajl, "w", encoding="utf-8") as f:
        json.dump(napok, f, ensure_ascii=False, indent=4, allow_nan=False)


def napok_listazasa(napok):
    if len(napok) == 0:
        return "Még nincs rögzített nap."

    rendezett = sorted(napok, key=lambda nap: nap["datum"])
    szoveg = f"Rögzített napok száma: {len(napok)}\n\n"

    for nap in rendezett:
        szoveg += f"{nap['datum']}\n"

        for nev in TEVEKENYSEGEK + ["Egyéb"]:
            szoveg += f"  {nev}: {nap[nev]}%\n"

        szoveg += "\n"

    return szoveg


def statisztika_keszitese(napok):
    if len(napok) == 0:
        return "Még nincs elég adat a statisztikához."

    szoveg = f"Rögzített napok száma: {len(napok)}\n\n"
    szoveg += "Tevékenység | Átlag | Medián | Szórás\n"
    szoveg += "-" * 45 + "\n"

    for nev in TEVEKENYSEGEK + ["Egyéb"]:
        ertekek = [nap[nev] for nap in napok]
        atlag = mean(ertekek)
        median_ertek = median(ertekek)
        szoras = pstdev(ertekek)

        szoveg += f"{nev}: {atlag:.2f}% | {median_ertek:.2f}% | {szoras:.2f} sz.p.\n"

    legnagyobb = max(napok, key=lambda nap: nap["Tanulás"])
    legnagyobb_ertek = legnagyobb["Tanulás"]
    datumok = []

    for nap in napok:
        if nap["Tanulás"] == legnagyobb_ertek:
            datumok.append(nap["datum"])

    szoveg += "\nLegmagasabb tanulási arány:\n"
    szoveg += f"{legnagyobb_ertek}% - {', '.join(datumok)}"

    return szoveg


class Idonyilvantarto:
    def __init__(self, ablak):
        self.ablak = ablak
        self.ablak.title("Személyes időnyilvántartó")
        self.ablak.geometry("620x640")

        self.mezok = {}
        self.napok = []
        self.datum_mezo = None
        self.kimenet = None

        try:
            self.napok = adatok_betoltese(ADATFAJL)
        except ValueError as hiba:
            messagebox.showerror("Betöltési hiba", str(hiba))
            self.ablak.destroy()
            return

        self.felulet_letrehozasa()
        self.napok_megjelenitese()

        self.ablak.bind("<Return>", self.nap_rogzitese)


    def felulet_letrehozasa(self):
        cim = tk.Label(self.ablak, text="Személyes időnyilvántartó",
                       font=("Arial", 16, "bold"))
        cim.pack(pady=10)

        utmutato = tk.Label(self.ablak,
                            text="A nap összesen 100%. Ami nincs megadva, az Egyéb lesz.")
        utmutato.pack()

        beviteli_keret = tk.Frame(self.ablak)
        beviteli_keret.pack(pady=10)

        datum_cimke = tk.Label(beviteli_keret, text="Dátum (ÉÉÉÉ-HH-NN):")
        datum_cimke.grid(row=0, column=0, padx=5, pady=5, sticky="w")

        self.datum_mezo = tk.Entry(beviteli_keret, width=20)
        self.datum_mezo.grid(row=0, column=1, padx=5, pady=5)

        for sorszam, nev in enumerate(TEVEKENYSEGEK, start=1):
            cimke = tk.Label(beviteli_keret, text=f"{nev} (%):")
            cimke.grid(row=sorszam, column=0, padx=5, pady=5, sticky="w")

            mezo = tk.Entry(beviteli_keret, width=10)
            mezo.insert(0, "0")
            mezo.grid(row=sorszam, column=1, padx=5, pady=5)

            self.mezok[nev] = mezo

        gomb_keret = tk.Frame(self.ablak)
        gomb_keret.pack(pady=10)

        rogzes_gomb = tk.Button(gomb_keret, text="Nap rögzítése",
                                command=self.nap_rogzitese)
        rogzes_gomb.grid(row=0, column=0, padx=5)

        lista_gomb = tk.Button(gomb_keret, text="Napok listázása",
                               command=self.napok_megjelenitese)
        lista_gomb.grid(row=0, column=1, padx=5)

        statisztika_gomb = tk.Button(gomb_keret, text="Statisztika",
                                     command=self.statisztika_megjelenitese)
        statisztika_gomb.grid(row=0, column=2, padx=5)

        torles_gomb = tk.Button(gomb_keret, text="Adatok törlése",
                                command=self.adatok_torlese)
        torles_gomb.grid(row=0, column=3, padx=5)

        kimeneti_keret = tk.Frame(self.ablak)
        kimeneti_keret.pack(fill="both", expand=True, padx=10, pady=10)

        self.kimenet = tk.Text(kimeneti_keret, width=70, height=20,
                               state="disabled", wrap="word")

        gorgeto = tk.Scrollbar(kimeneti_keret, command=self.kimenet.yview)
        self.kimenet.configure(yscrollcommand=gorgeto.set)

        self.kimenet.pack(side="left", fill="both", expand=True)
        gorgeto.pack(side="right", fill="y")


    def nap_rogzitese(self, event=None):
        datum = self.datum_mezo.get()
        szovegek = []

        for nev in TEVEKENYSEGEK:
            szovegek.append(self.mezok[nev].get())

        try:
            uj_nap = nap_ellenorzese(datum, szovegek, self.napok)
        except ValueError as hiba:
            messagebox.showerror("Hibás adat", str(hiba))
            return

        self.napok.append(uj_nap)

        try:
            adatok_mentese(self.napok, ADATFAJL)
        except OSError as hiba:
            self.napok.pop()
            messagebox.showerror("Mentési hiba", f"Nem sikerült menteni az adatokat.\n{hiba}")
            return

        self.napok_megjelenitese()
        messagebox.showinfo("Sikeres rögzítés", "A nap sikeresen rögzítve lett.")

        self.datum_mezo.delete(0, tk.END)

        for nev in TEVEKENYSEGEK:
            self.mezok[nev].delete(0, tk.END)
            self.mezok[nev].insert(0, "0")


    def napok_megjelenitese(self):
        szoveg = napok_listazasa(self.napok)
        self.szoveg_kiirasa(szoveg)


    def statisztika_megjelenitese(self):
        szoveg = statisztika_keszitese(self.napok)
        self.szoveg_kiirasa(szoveg)


    def adatok_torlese(self):
        if len(self.napok) == 0:
            messagebox.showinfo("Nincs adat", "Nincs törölhető nap.")
            return

        valasz = messagebox.askyesno(
            "Adatok törlése",
            f"Biztosan törölni szeretnéd az összes, {len(self.napok)} napot?"
        )

        if not valasz:
            return

        regi_napok = self.napok
        self.napok = []

        try:
            adatok_mentese(self.napok, ADATFAJL)
        except OSError as hiba:
            self.napok = regi_napok
            messagebox.showerror("Mentési hiba", f"Nem sikerült törölni az adatokat.\n{hiba}")
            return

        self.napok_megjelenitese()
        messagebox.showinfo("Sikeres törlés", "Az összes adat törölve lett.")


    def szoveg_kiirasa(self, szoveg):
        self.kimenet.configure(state="normal")
        self.kimenet.delete("1.0", tk.END)
        self.kimenet.insert("1.0", szoveg)
        self.kimenet.configure(state="disabled")
