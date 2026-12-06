import json
import tkinter as tk
from tkinter import messagebox


class QuizCustomManager:
    def __init__(self, root, pagina_pornire, selectie, porneste_sesiune_custom, fisier="intrebari.json"):
        self.root = root
        self.pagina_pornire = pagina_pornire
        self.selectie = selectie
        self.porneste_sesiune_custom = porneste_sesiune_custom
        self.fisier = fisier
        self.intrebari_curente = []

        self._construieste_pagina_creaza()
        self.pagina_lista = tk.Frame(self.root)

    def incarca_quizuri(self):
        with open(self.fisier, "r", encoding="utf-8") as f:
            return json.load(f)

    def salveaza_quiz_in_fisier(self, titlu, intrebari, autor):
        lista = self.incarca_quizuri()
        lista.append({
            "autor": autor,
            "titlu": titlu,
            "intrebari": intrebari
        })
        with open(self.fisier, "w", encoding="utf-8") as f:
            json.dump(lista, f, indent=4, ensure_ascii=False)

    def _construieste_pagina_creaza(self):
        self.pagina_creaza = tk.Frame(self.root)
        tk.Label(self.pagina_creaza, text="Creaza Quiz", font=("Arial", 20)).pack(pady=10)

        form = tk.Frame(self.pagina_creaza)
        form.pack(pady=5)

        tk.Label(form, text="Titlu Quiz:").grid(row=0, column=0, pady=5, sticky="w")
        self.entry_titlu = tk.Entry(form, width=40)
        self.entry_titlu.grid(row=0, column=1, pady=5, padx=10)

        tk.Label(form, text="Intrebare:").grid(row=1, column=0, pady=5, sticky="w")
        self.entry_intrebare = tk.Entry(form, width=40)
        self.entry_intrebare.grid(row=1, column=1, pady=5, padx=10)

        tk.Label(form, text="Raspuns corect:").grid(row=2, column=0, pady=5, sticky="w")
        self.entry_corect = tk.Entry(form, width=40)
        self.entry_corect.grid(row=2, column=1, pady=5, padx=10)

        tk.Label(form, text="Raspuns gresit 1:").grid(row=3, column=0, pady=5, sticky="w")
        self.entry_gresit1 = tk.Entry(form, width=40)
        self.entry_gresit1.grid(row=3, column=1, pady=5, padx=10)

        tk.Label(form, text="Raspuns gresit 2:").grid(row=4, column=0, pady=5, sticky="w")
        self.entry_gresit2 = tk.Entry(form, width=40)
        self.entry_gresit2.grid(row=4, column=1, pady=5, padx=10)

        tk.Label(form, text="Raspuns gresit 3:").grid(row=5, column=0, pady=5, sticky="w")
        self.entry_gresit3 = tk.Entry(form, width=40)
        self.entry_gresit3.grid(row=5, column=1, pady=5, padx=10)

        self.label_contor = tk.Label(self.pagina_creaza, text="Intrebari adaugate: 0", font=("Arial", 11), fg="gray")
        self.label_contor.pack(pady=5)

        butoane = tk.Frame(self.pagina_creaza)
        butoane.pack(pady=10)
        tk.Button(butoane, text="Adauga Intrebare", width=16, command=self.adauga_intrebare).grid(row=0, column=0, padx=8)
        tk.Button(butoane, text="Salveaza Quiz", width=16, command=self.salveaza_quiz).grid(row=0, column=1, padx=8)
        tk.Button(butoane, text="Inapoi", width=12, command=self.inchide_creaza).grid(row=0, column=2, padx=8)

    def adauga_intrebare(self):
        q = self.entry_intrebare.get().strip()
        c = self.entry_corect.get().strip()
        g1 = self.entry_gresit1.get().strip()
        g2 = self.entry_gresit2.get().strip()
        g3 = self.entry_gresit3.get().strip()

        if not q or not c or not g1 or not g2 or not g3:
            messagebox.showwarning("Eroare", "Completeaza toate campurile intrebarii!")
            return

        self.intrebari_curente.append({
            "question": q,
            "correctAnswer": c,
            "incorrectAnswers": [g1, g2, g3]
        })

        self.label_contor.config(text=f"Intrebari adaugate: {len(self.intrebari_curente)}")
        for entry in (self.entry_intrebare, self.entry_corect, self.entry_gresit1, self.entry_gresit2, self.entry_gresit3):
            entry.delete(0, tk.END)

    def salveaza_quiz(self):
        titlu = self.entry_titlu.get().strip()
        if not titlu:
            messagebox.showwarning("Eroare", "Scrie un titlu pentru quiz!")
            return
        if not self.intrebari_curente:
            messagebox.showwarning("Eroare", "Adauga cel putin o intrebare!")
            return

        self.salveaza_quiz_in_fisier(titlu, self.intrebari_curente.copy(), self.selectie["nume"])
        messagebox.showinfo("Succes", f"Quiz-ul '{titlu}' a fost salvat!")

        self.intrebari_curente.clear()
        self.entry_titlu.delete(0, tk.END)
        self.label_contor.config(text="Intrebari adaugate: 0")
        self.inchide_creaza()

    def deschide_creaza(self):
        self.pagina_pornire.pack_forget()
        self.pagina_creaza.pack()

    def inchide_creaza(self):
        self.pagina_creaza.pack_forget()
        self.pagina_pornire.pack()

    def deschide_quizurile_mele(self):
        for widget in self.pagina_lista.winfo_children():
            widget.destroy()

        tk.Label(self.pagina_lista, text=f"Quiz-urile lui {self.selectie['nume']}", font=("Arial", 20)).pack(pady=20)

        toate = self.incarca_quizuri()
        ale_mele = [q for q in toate if q.get("autor") == self.selectie["nume"]]

        if not ale_mele:
            tk.Label(self.pagina_lista, text="Nu ai creat niciun quiz inca.", font=("Arial", 13), fg="gray").pack(pady=15)
        else:
            for quiz in ale_mele:
                nr = len(quiz["intrebari"])
                tk.Button(
                    self.pagina_lista,
                    text=f"{quiz['titlu']} ({nr} intrebari)",
                    width=30,
                    height=2,
                    command=lambda intr=quiz["intrebari"]: self.alege_quiz(intr)
                ).pack(pady=5)

        tk.Button(self.pagina_lista, text="Inapoi", width=15, command=self.inchide_quizurile_mele).pack(pady=20)
        self.pagina_pornire.pack_forget()
        self.pagina_lista.pack()

    def alege_quiz(self, intrebari):
        self.pagina_lista.pack_forget()
        self.porneste_sesiune_custom(intrebari)

    def inchide_quizurile_mele(self):
        self.pagina_lista.pack_forget()
        self.pagina_pornire.pack()