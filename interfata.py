import tkinter as tk
from tkinter import ttk, messagebox
from stocare import get_question
from logica import pregateste_intrebari, SesiuneQuiz
from intrebari_custom import init_creaza_quiz_dani, init_quizurile_mele_dani
from clasament import init_clasament_cosmin, salveaza_scor


def porneste_aplicatia():
    # ZONA DANI
    root = tk.Tk()
    root.title("Quiz App")
    root.geometry("800x500")

    selectie = {"nume": "", "categorie": "", "dificultate": ""}

    # functii
    def go_to_pickName():
        selectie["nume"] = selectie["nume"] or "Anonim"
        pagina_pornire.pack_forget()
        pagina_categorii.pack()

    def alege_categorie(categ):
        selectie["categorie"] = categ
        pagina_categorii.pack_forget()
        pagina_dificultate.pack()

    def fa_login():
        nume = entry_login.get().strip()
        if not nume:
            messagebox.showwarning("Eroare", "Scrie un nume pentru login!")
            return
        selectie["nume"] = nume
        label_user.config(text=f"Logat ca: {nume}", fg="green")
        btn_creaza.grid(row=0, column=2, padx=10)
        btn_quiz_custom.grid(row=0, column=3, padx=10)

    def porneste_sesiune_custom(date_brute):
        intrebari = pregateste_intrebari(date_brute, numar_intrebari=len(date_brute))
        selectie["categorie"] = "Custom"
        sesiune_curenta["quiz"] = SesiuneQuiz(intrebari)
        pagina_intrebari.pack(fill="both", expand=True)
        randeaza_intrebare()

    # pagina 0(pagina de pornire)
    pagina_pornire = tk.Frame(root)
    pagina_pornire.pack()
    tk.Label(pagina_pornire, text="QUIZ", font=("Arial", 20)).pack(pady=20)

    label_user = tk.Label(pagina_pornire, text="Nelogat (Anonim)", font=("Arial", 12), fg="gray")
    label_user.pack(pady=5)

    frame_login = tk.Frame(pagina_pornire)
    frame_login.pack(pady=10)
    entry_login = tk.Entry(frame_login, width=20)
    entry_login.grid(row=0, column=0, padx=5)
    tk.Button(frame_login, text="Login", width=10, command=fa_login).grid(row=0, column=1, padx=5)

    grid_butoane_pornire = tk.Frame(pagina_pornire)
    grid_butoane_pornire.pack(pady=10)

    tk.Button(grid_butoane_pornire, text="Start Quiz", width=15, height=2, command=go_to_pickName).grid(row=0, column=0,
                                                                                                        padx=10)
    btn_ranking = tk.Button(grid_butoane_pornire, text="Ranking", width=15, height=2)
    btn_ranking.grid(row=0, column=1, padx=10)

    btn_creaza = tk.Button(grid_butoane_pornire, text="Creaza Quiz", width=15, height=2)
    btn_quiz_custom = tk.Button(grid_butoane_pornire, text="Quiz-urile mele", width=15, height=2)

    deschide_creaza = init_creaza_quiz_dani(root, pagina_pornire, selectie)
    btn_creaza.config(command=deschide_creaza)

    deschide_quizurile_mele = init_quizurile_mele_dani(root, pagina_pornire, selectie, porneste_sesiune_custom)
    btn_quiz_custom.config(command=deschide_quizurile_mele)

    # pag 1(nume) - pastrat gol pentru functia lui Cosmin
    pagina_nume = tk.Frame(root)

    # pag 2(categoriile)
    pagina_categorii = tk.Frame(root)
    tk.Label(pagina_categorii, text="Categories:", font=("Arial", 20)).pack(pady=20)

    grid_butoane = tk.Frame(pagina_categorii)
    grid_butoane.pack(pady=10)

    tk.Button(grid_butoane, text="Science", width=15, height=3, command=lambda: alege_categorie("science")).grid(row=0,
                                                                                                                 column=0,
                                                                                                                 padx=10,
                                                                                                                 pady=10)
    tk.Button(grid_butoane, text="History", width=15, height=3, command=lambda: alege_categorie("history")).grid(row=0,
                                                                                                                 column=1,
                                                                                                                 padx=10,
                                                                                                                 pady=10)
    tk.Button(grid_butoane, text="Music", width=15, height=3, command=lambda: alege_categorie("music")).grid(row=1,
                                                                                                             column=0,
                                                                                                             padx=10,
                                                                                                             pady=10)
    tk.Button(grid_butoane, text="Geography", width=15, height=3, command=lambda: alege_categorie("geography")).grid(
        row=1, column=1, padx=10, pady=10)

    # pag 3(dificultate)
    pagina_dificultate = tk.Frame(root)
    tk.Label(pagina_dificultate, text="Choose Difficulty:", font=("Arial", 20)).pack(pady=20)

    tk.Button(pagina_dificultate, text="Easy", width=15, height=2, command=lambda: alege_dificultate("easy")).pack(
        pady=5)
    tk.Button(pagina_dificultate, text="Medium", width=15, height=2, command=lambda: alege_dificultate("medium")).pack(
        pady=5)
    tk.Button(pagina_dificultate, text="Hard", width=15, height=2, command=lambda: alege_dificultate("hard")).pack(
        pady=5)

    # pag 4(intrebari)
    pagina_intrebari = tk.Frame(root)
    tk.Label(pagina_intrebari, text="Intrebari:", font=("Arial", 20)).pack(pady=20)

    # Zona lui Cosmmin
    deschide = init_clasament_cosmin(
        root,
        pagina_pornire,
        pagina_nume,
        pagina_categorii,
        pagina_dificultate,
        pagina_intrebari,
    )
    btn_ranking.config(command=deschide)

    # Zona lui Andrei
    sesiune_curenta = {"quiz": None}

    def inapoi_la_meniu():
        pagina_intrebari.pack_forget()
        pagina_pornire.pack()

    def afiseaza_ecran_final():
        for widget in pagina_intrebari.winfo_children():
            widget.destroy()

        quiz = sesiune_curenta["quiz"]
        total = len(quiz.intrebari)

        if selectie["categorie"] != "Custom":
            salveaza_scor(
                selectie["nume"],
                quiz.scor,
                selectie["categorie"],
                selectie["dificultate"],
            )

        tk.Label(pagina_intrebari, text="Quiz Finalizat!", font=("Arial", 22, "bold")).pack(pady=25)
        tk.Label(pagina_intrebari, text=f"Jucător: {selectie['nume']}", font=("Arial", 14)).pack(pady=5)
        tk.Label(
            pagina_intrebari,
            text=f"Scor obținut: {quiz.scor} / {total}",
            font=("Arial", 18, "bold"),
            fg="dark green",
        ).pack(pady=15)

        frame_butoane_final = tk.Frame(pagina_intrebari)
        frame_butoane_final.pack(pady=20)

        tk.Button(frame_butoane_final, text="Vezi Clasamentul", width=18, height=2, command=deschide).grid(row=0,
                                                                                                           column=0,
                                                                                                           padx=10)
        tk.Button(frame_butoane_final, text="Meniu Principal", width=18, height=2, command=inapoi_la_meniu).grid(row=0,
                                                                                                                 column=1,
                                                                                                                 padx=10)

    def randeaza_intrebare():
        for widget in pagina_intrebari.winfo_children():
            widget.destroy()

        quiz = sesiune_curenta["quiz"]
        if quiz.este_terminat():
            afiseaza_ecran_final()
            return

        date_intrebare = quiz.intrebare_curenta()
        nr_curent = quiz.index_curent + 1
        total = len(quiz.intrebari)

        tk.Label(
            pagina_intrebari,
            text=f"Întrebarea {nr_curent} / {total}   |   Scor: {quiz.scor}",
            font=("Arial", 12, "bold"),
            fg="gray35",
        ).pack(pady=(20, 10))

        tk.Label(
            pagina_intrebari,
            text=date_intrebare["intrebare"],
            font=("Arial", 15, "bold"),
            wraplength=680,
            justify="center",
        ).pack(pady=20, padx=20)

        butoane_optiuni = []

        def on_raspuns(idx_ales):
            for btn in butoane_optiuni:
                btn.config(state="disabled")

            este_corect, idx_corect = quiz.verifica_raspuns(idx_ales)

            butoane_optiuni[idx_corect].config(bg="green", fg="white", disabledforeground="white")
            if not este_corect:
                butoane_optiuni[idx_ales].config(bg="red", fg="white", disabledforeground="white")

            # Pauza scurta pentru a vedea raspunsul corect
            root.after(800, randeaza_intrebare)

        for idx, text_optiune in enumerate(date_intrebare["optiuni"]):
            btn = tk.Button(
                pagina_intrebari,
                text=text_optiune,
                font=("Arial", 12),
                width=45,
                pady=8,
                command=lambda i=idx: on_raspuns(i),
            )
            btn.pack(pady=6)
            butoane_optiuni.append(btn)

    def alege_dificultate(dif):
        selectie["dificultate"] = dif
        try:
            date_brute = get_question(selectie["categorie"], dif)
            intrebari = pregateste_intrebari(date_brute, numar_intrebari=5)
        except Exception as e:
            messagebox.showerror("Eroare", f"Nu s-au putut încărca întrebările:\n{e}")
            return

        if not intrebari:
            messagebox.showwarning("Atenție", "Nu s-au găsit întrebări pentru această selecție.")
            return

        sesiune_curenta["quiz"] = SesiuneQuiz(intrebari)
        pagina_dificultate.pack_forget()
        pagina_intrebari.pack(fill="both", expand=True)
        randeaza_intrebare()

    root.mainloop()