import json
import tkinter as tk
from tkinter import messagebox

INTREBARI_FILE = "intrebari.json"


def incarca_quizuri_custom():
    with open(INTREBARI_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def salveaza_quiz_custom(titlu, intrebari, autor):
    lista = incarca_quizuri_custom()
    lista.append({
        "autor": autor,
        "titlu": titlu,
        "intrebari": intrebari
    })
    with open(INTREBARI_FILE, "w", encoding="utf-8") as f:
        json.dump(lista, f, indent=4, ensure_ascii=False)


def init_creaza_quiz_dani(root, pagina_pornire, selectie):
    pagina_creaza = tk.Frame(root)
    intrebari_curente = []

    tk.Label(pagina_creaza, text="Creaza Quiz", font=("Arial", 20)).pack(pady=10)

    form = tk.Frame(pagina_creaza)
    form.pack(pady=5)

    tk.Label(form, text="Titlu Quiz:").grid(row=0, column=0, pady=5, sticky="w")
    entry_titlu = tk.Entry(form, width=40)
    entry_titlu.grid(row=0, column=1, pady=5, padx=10)

    tk.Label(form, text="Intrebare:").grid(row=1, column=0, pady=5, sticky="w")
    entry_intrebare = tk.Entry(form, width=40)
    entry_intrebare.grid(row=1, column=1, pady=5, padx=10)

    tk.Label(form, text="Raspuns corect:").grid(row=2, column=0, pady=5, sticky="w")
    entry_corect = tk.Entry(form, width=40)
    entry_corect.grid(row=2, column=1, pady=5, padx=10)

    tk.Label(form, text="Raspuns gresit 1:").grid(row=3, column=0, pady=5, sticky="w")
    entry_gresit1 = tk.Entry(form, width=40)
    entry_gresit1.grid(row=3, column=1, pady=5, padx=10)

    tk.Label(form, text="Raspuns gresit 2:").grid(row=4, column=0, pady=5, sticky="w")
    entry_gresit2 = tk.Entry(form, width=40)
    entry_gresit2.grid(row=4, column=1, pady=5, padx=10)

    tk.Label(form, text="Raspuns gresit 3:").grid(row=5, column=0, pady=5, sticky="w")
    entry_gresit3 = tk.Entry(form, width=40)
    entry_gresit3.grid(row=5, column=1, pady=5, padx=10)

    label_contor = tk.Label(pagina_creaza, text="Intrebari adaugate: 0", font=("Arial", 11), fg="gray")
    label_contor.pack(pady=5)

    def adauga_intrebare():
        q = entry_intrebare.get().strip()
        c = entry_corect.get().strip()
        g1 = entry_gresit1.get().strip()
        g2 = entry_gresit2.get().strip()
        g3 = entry_gresit3.get().strip()

        if not q or not c or not g1 or not g2 or not g3:
            messagebox.showwarning("Eroare", "Completeaza toate campurile intrebarii!")
            return

        intrebari_curente.append({
            "question": {"text": q},
            "correctAnswer": c,
            "incorrectAnswers": [g1, g2, g3]
        })

        label_contor.config(text=f"Intrebari adaugate: {len(intrebari_curente)}")
        entry_intrebare.delete(0, tk.END)
        entry_corect.delete(0, tk.END)
        entry_gresit1.delete(0, tk.END)
        entry_gresit2.delete(0, tk.END)
        entry_gresit3.delete(0, tk.END)

    def salveaza_quiz():
        titlu = entry_titlu.get().strip()
        if not titlu:
            messagebox.showwarning("Eroare", "Scrie un titlu pentru quiz!")
            return
        if not intrebari_curente:
            messagebox.showwarning("Eroare", "Adauga cel putin o intrebare!")
            return

        salveaza_quiz_custom(titlu, intrebari_curente.copy(), selectie["nume"])
        messagebox.showinfo("Succes", f"Quiz-ul '{titlu}' a fost salvat!")

        intrebari_curente.clear()
        entry_titlu.delete(0, tk.END)
        label_contor.config(text="Intrebari adaugate: 0")
        inapoi()

    def deschide():
        pagina_pornire.pack_forget()
        pagina_creaza.pack()

    def inapoi():
        pagina_creaza.pack_forget()
        pagina_pornire.pack()

    butoane = tk.Frame(pagina_creaza)
    butoane.pack(pady=10)
    tk.Button(butoane, text="Adauga Intrebare", width=16, command=adauga_intrebare).grid(row=0, column=0, padx=8)
    tk.Button(butoane, text="Salveaza Quiz", width=16, command=salveaza_quiz).grid(row=0, column=1, padx=8)
    tk.Button(butoane, text="Inapoi", width=12, command=inapoi).grid(row=0, column=2, padx=8)

    return deschide


def init_quizurile_mele_dani(root, pagina_pornire, selectie, porneste_sesiune_custom):
    pagina_lista = tk.Frame(root)

    def inapoi():
        pagina_lista.pack_forget()
        pagina_pornire.pack()

    def alege_quiz(intrebari):
        pagina_lista.pack_forget()
        porneste_sesiune_custom(intrebari)

    def deschide():
        for widget in pagina_lista.winfo_children():
            widget.destroy()

        tk.Label(pagina_lista, text=f"Quiz-urile lui {selectie['nume']}", font=("Arial", 20)).pack(pady=20)

        toate = incarca_quizuri_custom()
        ale_mele = [q for q in toate if q.get("autor") == selectie["nume"]]

        if not ale_mele:
            tk.Label(pagina_lista, text="Nu ai creat niciun quiz inca.", font=("Arial", 13), fg="gray").pack(pady=15)
        else:
            for quiz in ale_mele:
                nr = len(quiz["intrebari"])
                tk.Button(
                    pagina_lista,
                    text=f"{quiz['titlu']} ({nr} intrebari)",
                    width=30,
                    height=2,
                    command=lambda intr=quiz["intrebari"]: alege_quiz(intr)
                ).pack(pady=5)

        tk.Button(pagina_lista, text="Inapoi", width=15, command=inapoi).pack(pady=20)

        pagina_pornire.pack_forget()
        pagina_lista.pack()

    return deschide