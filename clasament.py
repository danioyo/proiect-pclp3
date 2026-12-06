import json
import tkinter as tk
from tkinter import ttk


class ManagerClasament:
    def __init__(self, fisier="clasament.json"):
        self.fisier = fisier
        self.categorii = [
            ("science", "Science"),
            ("history", "History"),
            ("music", "Music"),
            ("geography", "Geography"),
        ]
        self.dificultati = [
            ("easy", "Easy"),
            ("medium", "Medium"),
            ("hard", "Hard"),
        ]

    def sorteaza(self, intrari):
        # Scor mare primul, apoi numele alfabetic
        return sorted(
            intrari,
            key=lambda x: (-int(x.get("scor", 0)), str(x.get("nume", "")).lower()),
        )

    def incarca(self):
        try:
            with open(self.fisier, "r", encoding="utf-8") as f:
                date = json.load(f)
            if not isinstance(date, list):
                return []
        except (OSError, json.JSONDecodeError):
            return []

        # Pastram doar cel mai bun scor pentru fiecare (nume, categorie, dificultate)
        cele_mai_bune = {}
        for item in date:
            if not isinstance(item, dict):
                continue

            nume = (item.get("nume") or "Anonim").strip() or "Anonim"
            categorie = (item.get("categorie") or "science").strip().lower()
            dificultate = (item.get("dificultate") or "easy").strip().lower()

            try:
                scor = int(item.get("scor", 0))
            except (TypeError, ValueError):
                scor = 0

            cheie = (nume.lower(), categorie, dificultate)
            if cheie not in cele_mai_bune or scor > cele_mai_bune[cheie]["scor"]:
                cele_mai_bune[cheie] = {
                    "nume": nume,
                    "scor": scor,
                    "categorie": categorie,
                    "dificultate": dificultate,
                }

        return self.sorteaza(list(cele_mai_bune.values()))

    def salveaza_scor(self, nume, scor, categorie="science", dificultate="easy"):
        nume = (nume or "Anonim").strip() or "Anonim"
        categorie = (categorie or "science").strip().lower()
        dificultate = (dificultate or "easy").strip().lower()

        try:
            scor = int(scor)
        except (TypeError, ValueError):
            scor = 0

        clasament = self.incarca()
        gasit = False

        for intrare in clasament:
            if (
                intrare["nume"].lower() == nume.lower()
                and intrare["categorie"] == categorie
                and intrare["dificultate"] == dificultate
            ):
                gasit = True
                if scor > intrare["scor"]:
                    intrare["scor"] = scor
                    intrare["nume"] = nume
                break

        if not gasit:
            clasament.append({
                "nume": nume,
                "scor": scor,
                "categorie": categorie,
                "dificultate": dificultate,
            })

        clasament_sortat = self.sorteaza(clasament)
        with open(self.fisier, "w", encoding="utf-8") as f:
            json.dump(clasament_sortat, f, indent=4, ensure_ascii=False)

        return clasament_sortat

    def obtine_filtrat(self, categorie, dificultate):
        cat = categorie.strip().lower()
        dif = dificultate.strip().lower()
        filtrate = [
            item for item in self.incarca()
            if item["categorie"] == cat and item["dificultate"] == dif
        ]
        return self.sorteaza(filtrate)


class PaginaClasament:
    def __init__(self, root, pagina_pornire, *alte_pagini, manager=None):
        self.root = root
        self.pagina_pornire = pagina_pornire
        self.alte_pagini = alte_pagini
        self.manager = manager or ManagerClasament()
        self.tabele = {}

        # Pagina 1: alegerea categoriei
        self.pagina_categorii = tk.Frame(self.root)
        tk.Label(self.pagina_categorii, text="Clasament - Alege Categoria", font=("Arial", 20, "bold")).pack(pady=(30, 10))
        tk.Label(
            self.pagina_categorii,
            text="Selecteaza categoria pentru a vedea topul pe cele 3 dificultati:",
            font=("Arial", 11),
            fg="gray35",
        ).pack(pady=(0, 20))

        grid_cat = tk.Frame(self.pagina_categorii)
        grid_cat.pack(pady=10)

        for i, (cheie_cat, nume_cat) in enumerate(self.manager.categorii):
            tk.Button(
                grid_cat,
                text=nume_cat,
                font=("Arial", 13, "bold"),
                width=18,
                height=3,
                command=lambda c=cheie_cat, n=nume_cat: self.deschide_categorie(c, n),
            ).grid(row=i // 2, column=i % 2, padx=15, pady=12)

        tk.Button(
            self.pagina_categorii,
            text="Inapoi la Meniu",
            width=18,
            height=2,
            command=self.inapoi_la_meniu,
        ).pack(pady=25)

        # Pagina 2: 3 tabele alaturate (Easy, Medium, Hard)
        self.pagina_tabele = tk.Frame(self.root)
        self.titlu_var = tk.StringVar(value="Clasament")
        tk.Label(self.pagina_tabele, textvariable=self.titlu_var, font=("Arial", 19, "bold")).pack(pady=(15, 5))
        tk.Label(
            self.pagina_tabele,
            text="Se afiseaza cel mai mare scor obtinut de fiecare jucator",
            font=("Arial", 10),
            fg="gray35",
        ).pack(pady=(0, 10))

        container = tk.Frame(self.pagina_tabele)
        container.pack(fill="both", expand=True, padx=15, pady=5)

        for col, (cheie_dif, nume_dif) in enumerate(self.manager.dificultati):
            container.columnconfigure(col, weight=1)
            box = tk.LabelFrame(container, text=f"  {nume_dif}  ", font=("Arial", 12, "bold"), padx=6, pady=6)
            box.grid(row=0, column=col, sticky="nsew", padx=6, pady=5)

            tree = ttk.Treeview(box, columns=("loc", "nume", "scor"), show="headings", height=11)
            tree.heading("loc", text="#")
            tree.heading("nume", text="Jucator")
            tree.heading("scor", text="Scor")

            tree.column("loc", width=35, anchor="center", stretch=False)
            tree.column("nume", width=130, anchor="center")
            tree.column("scor", width=55, anchor="center", stretch=False)

            tree.pack(fill="both", expand=True)
            self.tabele[cheie_dif] = tree

        butoane_jos = tk.Frame(self.pagina_tabele)
        butoane_jos.pack(pady=12)
        tk.Button(butoane_jos, text="Schimba Categoria", width=18, height=2, command=self.deschide).grid(row=0, column=0, padx=10)
        tk.Button(butoane_jos, text="Meniu Principal", width=18, height=2, command=self.inapoi_la_meniu).grid(row=0, column=1, padx=10)

    def ascunde_tot(self):
        self.pagina_pornire.pack_forget()
        self.pagina_categorii.pack_forget()
        self.pagina_tabele.pack_forget()
        for pagina in self.alte_pagini:
            if pagina is not None:
                pagina.pack_forget()

    def inapoi_la_meniu(self):
        self.ascunde_tot()
        self.pagina_pornire.pack()

    def deschide(self):
        self.ascunde_tot()
        self.pagina_categorii.pack(fill="both", expand=True)

    def deschide_categorie(self, cheie_cat, nume_cat):
        self.titlu_var.set(f"Clasament - {nume_cat}")

        for cheie_dif, _ in self.manager.dificultati:
            tree = self.tabele[cheie_dif]
            for rand in tree.get_children():
                tree.delete(rand)

            intrari = self.manager.obtine_filtrat(cheie_cat, cheie_dif)
            for loc, item in enumerate(intrari, start=1):
                tree.insert("", "end", values=(loc, item["nume"], item["scor"]))

        self.ascunde_tot()
        self.pagina_tabele.pack(fill="both", expand=True)


# Pastrate pentru compatibilitate cu interfata.py
def init_clasament_cosmin(root, pagina_pornire, *alte_pagini):
    ui = PaginaClasament(root, pagina_pornire, *alte_pagini)
    return ui.deschide


def salveaza_scor(nume, scor, categorie="science", dificultate="easy", fisier="clasament.json"):
    return ManagerClasament(fisier).salveaza_scor(nume, scor, categorie, dificultate)