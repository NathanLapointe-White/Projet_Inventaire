import tkinter as tk
from tkinter import ttk

class Vue(tk.Tk):
    def __init__(self, controleur):
        super().__init__()
        self.controleur = controleur
        self.title("Inventaire")
        self.geometry("970x1000")

        self.ouvrir_page_connexion()

    def ouvrir_page_connexion(self):
        self.frame_connexion = tk.Frame(self, padx=20, pady=15)
        self.frame_connexion.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            self.frame_connexion,
            text="Connexion",
            font=("Arial", 24, "bold")
        ).pack(pady=20)

        tk.Label(self.frame_connexion, text="Nom d'utilisateur").pack(anchor="w")
        self.entree_utilisateur = tk.Entry(self.frame_connexion, width=30)
        self.entree_utilisateur.pack(pady=5)

        tk.Label(self.frame_connexion, text="Mot de passe").pack(anchor="w")
        self.entree_mot_de_passe = tk.Entry(
            self.frame_connexion,
            width=30,
            show="*"
        )
        self.entree_mot_de_passe.pack(pady=5)

        self.label_erreur_connexion = tk.Label(
            self.frame_connexion,
            text="",
            fg="red"
        )
        self.label_erreur_connexion.pack(pady=5)

        tk.Button(
            self.frame_connexion,
            text="Se connecter",
            width=20,
            command=self.controleur.connecter
        ).pack(pady=15)

        tk.Button(
            self.frame_connexion,
            text="Ajouter un utilisateur",
            width=20,
            command=self.ouvrir_fenetre_utilisateur
        ).pack(pady=5)

    def ouvrir_fenetre_utilisateur(self):
        fenetre = tk.Toplevel(self)
        fenetre.title("Ajouter un utilisateur")
        fenetre.geometry("350x250")
        fenetre.resizable(False, False)
        fenetre.transient(self)
        fenetre.grab_set()

        tk.Label(
            fenetre,
            text="Créer un compte",
            font=("Arial", 18, "bold")
        ).pack(pady=15)

        tk.Label(fenetre, text="Nom d'utilisateur").pack()

        entree_utilisateur = tk.Entry(fenetre, width=30)
        entree_utilisateur.pack(pady=5)

        tk.Label(fenetre, text="Mot de passe").pack()

        entree_mot_de_passe = tk.Entry(fenetre, width=30, show="*")
        entree_mot_de_passe.pack(pady=5)

        erreur = tk.Label(fenetre, text="", fg="red")
        erreur.pack()

        def valider():
            resultat = self.controleur.ajouter_utilisateur(
                entree_utilisateur.get(),
                entree_mot_de_passe.get()
            )

            if resultat:
                erreur.config(text=resultat)
            else:
                fenetre.destroy()

        tk.Button(
            fenetre,
            text="Créer le compte",
            command=valider
        ).pack(pady=10)

    def afficher_inventaire(self):
        self.frame_connexion.destroy()
        self._creer_widgets()

    def _creer_widgets(self):
        # Section du haut + titre
        self.frame_haut = tk.Frame(self, padx=10, pady=10)
        self.frame_haut.grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(self.frame_haut, text="Bonjour!", font=("Arial", 16)).pack()

        # Section de gauche + Inventaire + Admin + Paramètres + Déconnexion + Aide
        self.frame_gauche = tk.LabelFrame(self, text="Saisie", padx=10, pady=10)
        self.frame_gauche.grid(row=1, column=0, sticky="ns", padx=10, pady=10)

        # Bouton Inventaire
        tk.Button(self.frame_gauche, text="Inventaire", width=20, height=2).grid(row=0, column=0, pady=2, sticky="ew")
        self.frame_gauche.rowconfigure(1, weight=1)

        # Bouton Admin, Paramètres, Déconnexion, Aide
        tk.Button(self.frame_gauche, text="Déconnexion", command=self.controleur.deconnecter, width=20, height=2).grid(row=4, column=0, pady=2, sticky="ew")
        
        # Section de droite + Titre liste + Recherche + Ajouter + Information
        self.frame_droite = tk.LabelFrame(self, text="Liste", padx=10, pady=10)
        self.frame_droite.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)

        # Titre fenêtre
        tk.Label(self.frame_droite, text="Emprunteurs",
                 font=("Arial", 16)).grid(row=0, column=0, columnspan=2, pady=(0, 10))

        # Barre de recherche
        frame_recherche = tk.Frame(self.frame_droite)
        frame_recherche.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        tk.Label(frame_recherche, text="Rechercher (matricule) :        ").pack(side="left")
        self.entree_recherche = tk.Entry(frame_recherche)
        self.entree_recherche.pack(side="left", fill="x", expand=True, padx=(5, 0))
        tk.Button(frame_recherche, text="Rechercher", command=self.controleur.rechercher).pack(side="left")


        # Espace entre Saisie et liste - Ajouter un emprunteur, Information sur emprunteur
        frame_boutons = tk.Frame(self.frame_droite)
        frame_boutons.grid(row=2, column=0, sticky="n", padx=(0, 10))
        tk.Button(frame_boutons, text="Ajouter un emprunteur", width=20, height=2, command=self.controleur.ouvrir_ajout).pack(pady=2)
        tk.Button(frame_boutons, text="Information emprunteur", width=20, height=2, command=self.controleur.ouvrir_fenetre_info).pack(pady=2)

        # Espace pour liste emprunteur ou liste équipement
        self.liste = ttk.Treeview(
                self.frame_droite,
                columns=("matricule", "nom", "prenom", "statut"),
                show="headings")

        self.liste.heading(
            "matricule",
            text="Matricule",
            command=lambda: self.trier_liste("matricule", False)
        )
        self.liste.heading(
            "nom",
            text="Nom",
            command=lambda: self.trier_liste("nom", False)
        )
        self.liste.heading(
            "prenom",
            text="Prénom",
            command=lambda: self.trier_liste("prenom", False)
        )
        self.liste.heading(
            "statut",
            text="Statut",
            command=lambda: self.trier_liste("statut", False)
        )

        self.liste.column("matricule", width=100)
        self.liste.column("nom", width=150)
        self.liste.column("prenom", width=150)
        self.liste.column("statut", width=100)

        self.liste.grid(row=2, column=1, sticky="nsew")

        # Ajustement de la page
        self.frame_droite.columnconfigure(1, weight=1)
        self.frame_droite.rowconfigure(2, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

    def retour_connexion(self):
        self.frame_haut.destroy()
        self.frame_gauche.destroy()
        self.frame_droite.destroy()

        self.ouvrir_page_connexion()

    def maj_liste(self, elements):
        for element in self.liste.get_children():
            self.liste.delete(element)

        for u in elements:
            self.liste.insert("", tk.END, values=(
                u.matricule,
                u.nom,
                u.prenom,
                u.status.value
            ))

    def trier_liste(self,colonne,inverse):
        elements = [(self.liste.set(element,colonne), element)
                    for element in self.liste.get_children("")
                    ]
        
        elements.sort(key = lambda x: x[0].lower(), reverse=inverse)

        for index, (valeur, element) in enumerate(elements):
            self.liste.move(element, "", index)

        self.liste.heading(
            colonne,
            command=lambda: self.trier_liste(colonne, not inverse)
        )

    def ouvrir_fenetre_ajout(self):
        fenetre = tk.Toplevel(self)
        fenetre.title("Ajout d'un emprunteur")
        fenetre.transient(self)  # reste au-dessus de la fenêtre principale
        fenetre.grab_set()  # bloque la fenêtre principale tant qu'elle est ouverte

        tk.Label(fenetre, text="Ajout d'un emprunteur",
                 font=("Arial", 16)).grid(row=0, column=0, columnspan=2, padx=20, pady=10)

        tk.Label(fenetre, text="Matricule :").grid(row=1, column=0, sticky="w", padx=(20, 5), pady=2)
        entree_matricule = tk.Entry(fenetre)
        entree_matricule.grid(row=1, column=1, padx=(0, 20), pady=2)

        tk.Label(fenetre, text="Nom :").grid(row=2, column=0, sticky="w", padx=(20, 5), pady=2)
        entree_nom = tk.Entry(fenetre)
        entree_nom.grid(row=2, column=1, padx=(0, 20), pady=2)

        tk.Label(fenetre, text="Prénom :").grid(row=3, column=0, sticky="w", padx=(20, 5), pady=2)
        entree_prenom = tk.Entry(fenetre)
        entree_prenom.grid(row=3, column=1, padx=(0, 20), pady=2)

        tk.Label(fenetre, text="Statut :").grid(row=4, column=0, sticky="w", padx=(20, 5), pady=2)
        statut = tk.StringVar(value="etudiant")
        tk.OptionMenu(fenetre, statut, "etudiant", "professeur", "employé").grid(
            row=4, column=1, sticky="ew", padx=(0, 20), pady=2)

        label_erreur = tk.Label(fenetre, text="", fg="red")
        label_erreur.grid(row=5, column=0, columnspan=2)

        def valider():
            erreur = self.controleur.ajouter_emprunteur(
                entree_matricule.get(), entree_nom.get(),
                entree_prenom.get(), statut.get())
            if erreur:
                label_erreur.config(text=erreur)
            else:
                fenetre.destroy()

        tk.Button(fenetre, text="Ajouter", width=12, command=valider).grid(
            row=6, column=0, pady=10)
        tk.Button(fenetre, text="Annuler", width=12, command=fenetre.destroy).grid(
            row=6, column=1, pady=10)

    def ouvrir_fenetre_info(self):
        selection = self.liste.selection()

        if not selection:
            return
        
        matricule = self.liste.item(selection[0], "values")[0]

        fenetre = tk.Toplevel(self)
        fenetre.title("Information d'un emprunteur")
        fenetre.transient(self)
        fenetre.grab_set()

        tk.Label(fenetre, text="Information d'un emprunteur",
                font=("Arial", 16)).grid(row=0, column=0, columnspan=2, padx=20, pady=10)
        
        tk.Label(fenetre, text="Matricule :").grid(row=1, column=0, sticky="w", padx=(20, 5), pady=2)
        tk.Label(fenetre, text=matricule).grid(row=1, column=1, sticky="w", padx=(20, 5), pady=2)

        informations = self.controleur.information(matricule)

        if informations is None:
            fenetre.destroy()
            return
        
        tk.Label(fenetre, text="Nom :").grid(row=2, column=0, sticky="w", padx=(20, 5), pady=2)
        tk.Label(fenetre, text=informations.nom).grid(row=2, column=1, sticky="w")

        tk.Label(fenetre, text="Prénom :").grid(row=3, column=0, sticky="w", padx=(20, 5), pady=2)
        tk.Label(fenetre, text=informations.prenom).grid(row=3, column=1, sticky="w")

        tk.Label(fenetre, text="Statut :").grid(row=4, column=0, sticky="w", padx=(20, 5), pady=2)
        tk.Label(fenetre, text=informations.status.value).grid(row=4, column=1, sticky="w")

        tk.Label(fenetre, text="Emprunts en cours :").grid(row=5, column=0, sticky="w", padx=(20, 5), pady=2)
        tk.Label(fenetre, text=informations.emprunts).grid(row=5, column=1, sticky="w")

        tk.Button(fenetre, text="Fermer", command=fenetre.destroy).grid(row=6, column=0, columnspan=2, pady=10)
