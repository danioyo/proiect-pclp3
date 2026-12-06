import json
import os
import tkinter as tk
from tkinter import ttk

CLASAMENT_FILE = "clasament.json"

CATEGORII = [
    ("science", "Science"),
    ("history", "History"),
    ("music", "Music"),
    ("geography", "Geography"),
]

DIFICULTATI = [
    ("easy", "Easy"),
    ("medium", "Medium"),
    ("hard", "Hard"),
]


def _normalizeaza_text(valoare, default):
    text = (valoare or default).strip()
    return text if text else default


def sorteaza_clasament(intrari):
    return sorted(
        intrari,
        key=lambda item: (-int(item.get("scor", 0)), str(item.get("nume", "")).lower()),
    )


def incarca_clasament(fisier=CLASAMENT_FILE):
    if not os.path.exists(fisier):
        return []

    try:
        with open(fisier, "r", encoding="utf-8") as f:
            date = json.load(f)
        if not isinstance(date, list):
            return []
    except (json.JSONDecodeError, OSError):
        return []

    # Curata si deduplica inclusiv eventuale intrari vechi din fisier:
    # pastreaza doar scorul maxim per (nume_lower, categorie_lower, dificultate_lower)
    cele_mai_bune = {}
    for item in date:
        if not isinstance(item, dict):
            continue
        nume = _normalizeaza_text(item.get("nume"), "Anonim")
        categorie = _normalizeaza_text(item.get("categorie"), "science").lower()
        dificultate = _normalizeaza_text(item.get("dificultate"), "easy").lower()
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

    return sorteaza_clasament(list(cele_mai_bune.values()))


def salveaza_scor(nume, scor, categorie="science", dificultate="easy", fisier=CLASAMENT_FILE):
    nume_curat = _normalizeaza_text(nume, "Anonim")
    categorie_curata = _normalizeaza_text(categorie, "science").lower()
    dificultate_curata = _normalizeaza_text(dificultate, "easy").lower()

    try:
        scor_int = int(scor)
    except (TypeError, ValueError):
        scor_int = 0

    clasament = incarca_clasament(fisier)

    gasit = False
    for intrare in clasament:
        if (
            intrare["nume"].lower() == nume_curat.lower()
            and intrare["categorie"].lower() == categorie_curata
            and intrare["dificultate"].lower() == dificultate_curata
        ):
            gasit = True
            if scor_int > intrare["scor"]:
                intrare["scor"] = scor_int
                intrare["nume"] = nume_curat
            break

    if not gasit:
        clasament.append({
            "nume": nume_curat,
            "scor": scor_int,
            "categorie": categorie_curata,
            "dificultate": dificultate_curata,
        })

    clasament_sortat = sorteaza_clasament(clasament)

    with open(fisier, "w", encoding="utf-8") as f:
        json.dump(clasament_sortat, f, indent=4, ensure_ascii=False)

    return clasament_sortat


def obtine_clasament_filtrat(categorie, dificultate, fisier=CLASAMENT_FILE):
    cat = categorie.strip().lower()
    dif = dificultate.strip().lower()
    toate = incarca_clasament(fisier)
    filtrate = [
        item for item in toate
        if item.get("categorie", "").lower() == cat
        and item.get("dificultate", "").lower() == dif
    ]
    return sorteaza_clasament(filtrate)


def init_clasament_cosmin(root, pagina_pornire, *alte_pagini):
    """
    Creeaza sistemul de clasament pe 2 pagini:
      1. Pagina de selectare a categoriei (Science, History, Music, Geography)
      2. Pagina categoriei selectate, cu 3 tabele alaturate (Easy, Medium, Hard)
    """
    pagina_selectie_categorie = tk.Frame(root)
    pagina_tabele_categorie = tk.Frame(root)

    def ascunde_tot():
        pagina_pornire.pack_forget()
        pagina_selectie_categorie.pack_forget()
        pagina_tabele_categorie.pack_forget()
        for pagina in alte_pagini:
            if pagina is not None:
                pagina.pack_forget()

    def inapoi_la_meniu():
        ascunde_tot()
        pagina_pornire.pack()

    def inapoi_la_categorii():
        ascunde_tot()
        pagina_selectie_categorie.pack(fill="both", expand=True)

    # ---------------------------------------------------------
    # PAGINA 1: Alegerea categoriei de clasament
    # ---------------------------------------------------------
    tk.Label(
        pagina_selectie_categorie,
        text="Clasament - Alege Categoria",
        font=("Arial", 20, "bold"),
    ).pack(pady=(30, 10))

    tk.Label(
        pagina_selectie_categorie,
        text="Selecteaza categoria pentru a vedea topul pe cele 3 dificultati:",
        font=("Arial", 11),
        fg="gray35",
    ).pack(pady=(0, 20))

    grid_categorii = tk.Frame(pagina_selectie_categorie)
    grid_categorii.pack(pady=10)

    for idx, (cheie_cat, nume_cat) in enumerate(CATEGORII):
        rand = idx // 2
        col = idx % 2
        tk.Button(
            grid_categorii,
            text=nume_cat,
            font=("Arial", 13, "bold"),
            width=18,
            height=3,
            command=lambda c=cheie_cat, n=nume_cat: deschide_categorie_clasament(c, n),
        ).grid(row=rand, column=col, padx=15, pady=12)

    tk.Button(
        pagina_selectie_categorie,
        text="Inapoi la Meniu",
        width=18,
        height=2,
        command=inapoi_la_meniu,
    ).pack(pady=25)

    # ---------------------------------------------------------
    # PAGINA 2: Cele 3 tabele (Easy / Medium / Hard) pe categorie
    # ---------------------------------------------------------
    titlu_categorie_var = tk.StringVar(value="Clasament")
    tk.Label(
        pagina_tabele_categorie,
        textvariable=titlu_categorie_var,
        font=("Arial", 19, "bold"),
    ).pack(pady=(15, 5))

    tk.Label(
        pagina_tabele_categorie,
        text="Se afiseaza cel mai mare scor obtinut de fiecare jucator",
        font=("Arial", 10),
        fg="gray35",
    ).pack(pady=(0, 10))

    container_tabele = tk.Frame(pagina_tabele_categorie)
    container_tabele.pack(fill="both", expand=True, padx=15, pady=5)

    tabele_dificultate = {}

    for col_idx, (cheie_dif, nume_dif) in enumerate(DIFICULTATI):
        container_tabele.columnconfigure(col_idx, weight=1)

        coloana_frame = tk.LabelFrame(
            container_tabele,
            text=f"  {nume_dif}  ",
            font=("Arial", 12, "bold"),
            padx=6,
            pady=6,
        )
        coloana_frame.grid(row=0, column=col_idx, sticky="nsew", padx=6, pady=5)

        coloane = ("loc", "nume", "scor")
        tree = ttk.Treeview(
            coloana_frame,
            columns=coloane,
            show="headings",
            height=11,
        )
        tree.heading("loc", text="#")
        tree.heading("nume", text="Jucator")
        tree.heading("scor", text="Scor")

        tree.column("loc", width=35, anchor="center", stretch=False)
        tree.column("nume", width=130, anchor="center")
        tree.column("scor", width=55, anchor="center", stretch=False)

        tree.pack(fill="both", expand=True)
        tabele_dificultate[cheie_dif] = tree

    frame_nav_jos = tk.Frame(pagina_tabele_categorie)
    frame_nav_jos.pack(pady=12)

    tk.Button(
        frame_nav_jos,
        text="Schimba Categoria",
        width=18,
        height=2,
        command=inapoi_la_categorii,
    ).grid(row=0, column=0, padx=10)

    tk.Button(
        frame_nav_jos,
        text="Meniu Principal",
        width=18,
        height=2,
        command=inapoi_la_meniu,
    ).grid(row=0, column=1, padx=10)

    def deschide_categorie_clasament(cheie_cat, nume_cat):
        titlu_categorie_var.set(f"Clasament - {nume_cat}")

        for cheie_dif, _ in DIFICULTATI:
            tree = tabele_dificultate[cheie_dif]
            for rand in tree.get_children():
                tree.delete(rand)

            intrari = obtine_clasament_filtrat(cheie_cat, cheie_dif)
            for pozitie, item in enumerate(intrari, start=1):
                tree.insert(
                    "",
                    "end",
                    values=(pozitie, item["nume"], item["scor"]),
                )

        ascunde_tot()
        pagina_tabele_categorie.pack(fill="both", expand=True)

    def deschide_clasament():
        inapoi_la_categorii()

    return deschide_clasament