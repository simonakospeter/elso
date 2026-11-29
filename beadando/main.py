import tkinter as tk
from tkinter import messagebox
import ido_modul_SAP


class Idonyilvantarto:
    def __init__(self, ablak):
        self.ablak = ablak
        self.mezok = {}
        self.ablak.title("Személyes időnyilvántartó")
        self.ablak.geometry("760x760")
        try:
            self.napok = ido_modul_SAP.adatok_betoltese()
        except (OSError, ValueError, UnicodeError) as hiba:
            messagebox.showerror(
                "Betöltési hiba",
                f"Az adatok nem tölthetők be:\n{hiba}\n\n"
                "A program leáll, hogy ne írja felül a korábbi adatokat.",
                parent=ablak
            )
            ablak.destroy()
            return
        self.felulet_letrehozasa()
        self.napok_megjelenitese()
        self.ablak.bind("<Return>", self.nap_rogzitese)

    def felulet_letrehozasa(self):
        tk.Label(self.ablak, text="Személyes időnyilvántartó",
                 font=("Arial", 16)).pack(pady=10)
        tk.Label(self.ablak, text=(
            "A teljes nap 100%. Ugyanazt az időt csak egyszer számolja!\n"
            "A maradék rész automatikusan az Egyéb kategóriába kerül."
        )).pack(pady=5)
        keret = tk.Frame(self.ablak)
        keret.pack(pady=10)
        tk.Label(keret, text="Dátum (ÉÉÉÉ-HH-NN):").grid(
            row=0, column=0, padx=10, pady=4, sticky="w")
        self.datum_mezo = tk.Entry(keret)
        self.datum_mezo.grid(row=0, column=1, padx=10, pady=4)
        for sor, tevekenyseg in enumerate(ido_modul_SAP.TEVEKENYSEGEK, start=1):
            tk.Label(keret, text=f"{tevekenyseg} (%):").grid(
                row=sor, column=0, padx=10, pady=4, sticky="w")
            mezo = tk.Entry(keret)
            mezo.insert(0, "0")
            mezo.grid(row=sor, column=1, padx=10, pady=4)
            self.mezok[tevekenyseg] = mezo
        gombok = tk.Frame(self.ablak)
        gombok.pack(pady=10)
        for felirat, parancs in [
            ("Nap rögzítése", self.nap_rogzitese),
            ("Napok listázása", self.napok_megjelenitese),
            ("Statisztika", self.statisztika_megjelenitese),
            ("Adatok törlése", self.adatok_torlese)
        ]:
            tk.Button(gombok, text=felirat, command=parancs).pack(
                side=tk.LEFT, padx=5)
        tk.Label(self.ablak, text="Automatikus mentés: napok.json").pack()
        kimeneti_keret = tk.Frame(self.ablak)
        kimeneti_keret.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        gorgeto = tk.Scrollbar(kimeneti_keret)
        gorgeto.pack(side=tk.RIGHT, fill=tk.Y)
        self.kimenet = tk.Text(kimeneti_keret, width=80, height=20,
                              state=tk.DISABLED, yscrollcommand=gorgeto.set)
        self.kimenet.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        gorgeto.config(command=self.kimenet.yview)
        self.datum_mezo.focus_set()

    def nap_rogzitese(self, event=None):
        szovegek = [self.mezok[t].get() for t in ido_modul_SAP.TEVEKENYSEGEK]
        try:
            nap = ido_modul_SAP.nap_ellenorzese(
                self.datum_mezo.get(), szovegek, self.napok)
        except ValueError as hiba:
            messagebox.showerror("Hibás adat", str(hiba), parent=self.ablak)
            return
        uj_napok = self.napok + [nap]
        try:
            ido_modul_SAP.adatok_mentese(uj_napok)
        except (OSError, ValueError) as hiba:
            messagebox.showerror("Mentési hiba",
                                 f"A nap nincs elmentve:\n{hiba}",
                                 parent=self.ablak)
            return
        self.napok = uj_napok
        self.napok_megjelenitese()
        messagebox.showinfo("Sikeres mentés",
                            f"A nap elmentve. Egyéb: {nap['Egyéb']:.2f}%",
                            parent=self.ablak)
        self.datum_mezo.delete(0, tk.END)
        for mezo in self.mezok.values():
            mezo.delete(0, tk.END)
            mezo.insert(0, "0")
        self.datum_mezo.focus_set()

    def napok_megjelenitese(self):
        self.szoveg_kiirasa(ido_modul_SAP.napok_listazasa(self.napok))

    def statisztika_megjelenitese(self):
        self.szoveg_kiirasa(ido_modul_SAP.statisztika_keszitese(self.napok))

    def adatok_torlese(self):
        if not self.napok:
            messagebox.showinfo(
                "Nincs adat",
                "Nincs törölhető bejegyzés.",
                parent=self.ablak
            )
            return

        valasz = messagebox.askyesno(
            "Adatok törlése",
            f"Biztosan törli mind a(z) {len(self.napok)} rögzített napot?\n"
            "Ez a művelet nem vonható vissza.",
            icon="warning",
            default="no",
            parent=self.ablak
        )
        if not valasz:
            return

        try:
            ido_modul_SAP.adatok_mentese([])
        except (OSError, ValueError) as hiba:
            messagebox.showerror(
                "Törlési hiba",
                f"Az adatok nem törölhetők:\n{hiba}",
                parent=self.ablak
            )
            return

        self.napok = []
        self.napok_megjelenitese()
        messagebox.showinfo(
            "Törlés kész",
            "Az összes adat törölve lett.",
            parent=self.ablak
        )

    def szoveg_kiirasa(self, szoveg):
        self.kimenet.config(state=tk.NORMAL)
        self.kimenet.delete("1.0", tk.END)
        self.kimenet.insert(tk.END, szoveg)
        self.kimenet.config(state=tk.DISABLED)


if __name__ == "__main__":
    ablak = tk.Tk()
    program = Idonyilvantarto(ablak)
    ablak.mainloop()
