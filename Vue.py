import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from Controleur import Controleur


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
            command=self.soumettre_connexion
        ).pack(pady=15)

        tk.Button(
            self.frame_connexion,
            text="Ajouter un utilisateur",
            width=20,
            command=self.ouvrir_fenetre_utilisateur
        ).pack(pady=5)

    def soumettre_connexion(self):
        self.controleur.connecter(
            self.entree_utilisateur.get(), self.entree_mot_de_passe.get()
        )

    def afficher_erreur_connexion(self, message):
        self.label_erreur_connexion.config(text=message)

    def lire_recherche(self):
        return self.entree_recherche.get()

    def lire_recherche_inventaire(self):
        return self.entree_recherche_inventaire.get()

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

        # Section de gauche : bouton de navigation + Déconnexion
        self.frame_gauche = tk.LabelFrame(self, text="Saisie", padx=10, pady=10)
        self.frame_gauche.grid(row=1, column=0, sticky="ns", padx=10, pady=10)

        # Gardé dans une variable pour pouvoir changer son texte et sa commande
        self.bouton_navigation = tk.Button(self.frame_gauche, text="Inventaire", width=20, height=2,
                                           command=self.montrer_inventaire)
        self.bouton_navigation.grid(row=0, column=0, pady=2, sticky="ew")
        self.frame_gauche.rowconfigure(1, weight=1)

        tk.Button(self.frame_gauche, text="Déconnexion", command=self.controleur.deconnecter,
                  width=20, height=2).grid(row=4, column=0, pady=2, sticky="ew")

        # Les deux sections sont placées dans la même case de la grille
        self._creer_section_emprunteurs()
        self._creer_section_inventaire()
        self.frame_emprunteurs.tkraise()   # section visible au départ

        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

    def _creer_section_emprunteurs(self):
        self.frame_emprunteurs = tk.LabelFrame(self, text="Liste", padx=10, pady=10)
        self.frame_emprunteurs.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)

        tk.Label(self.frame_emprunteurs, text="Emprunteurs",
                 font=("Arial", 16)).grid(row=0, column=0, columnspan=2, pady=(0, 10))

        frame_recherche = tk.Frame(self.frame_emprunteurs)
        frame_recherche.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        tk.Label(frame_recherche, text="Rechercher (matricule) :        ").pack(side="left")
        self.entree_recherche = tk.Entry(frame_recherche)
        self.entree_recherche.pack(side="left", fill="x", expand=True, padx=(5, 0))
        tk.Button(frame_recherche, text="Rechercher",
                  command=self.controleur.rechercher).pack(side="left")

        frame_boutons = tk.Frame(self.frame_emprunteurs)
        frame_boutons.grid(row=2, column=0, sticky="n", padx=(0, 10))
        tk.Button(frame_boutons, text="Ajouter un emprunteur", width=20, height=2,
                  command=self.ouvrir_fenetre_ajout).pack(pady=2)
        tk.Button(frame_boutons, text="Information emprunteur", width=20, height=2,
                  command=self.ouvrir_fenetre_info).pack(pady=2)

        self.liste = ttk.Treeview(
            self.frame_emprunteurs,
            columns=("matricule", "nom", "prenom", "statut"),
            show="headings")
        for col, titre, largeur in (("matricule", "Matricule", 100), ("nom", "Nom", 150),
                                    ("prenom", "Prénom", 150), ("statut", "Statut", 100)):
            self.liste.heading(col, text=titre,
                               command=lambda c=col: self.trier_liste(c, False))
            self.liste.column(col, width=largeur)
        self.liste.grid(row=2, column=1, sticky="nsew")

        self.frame_emprunteurs.columnconfigure(1, weight=1)
        self.frame_emprunteurs.rowconfigure(2, weight=1)

    def _creer_section_inventaire(self):
        self.frame_inventaire = tk.LabelFrame(self, text="Inventaire", padx=10, pady=10)
        self.frame_inventaire.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)

        tk.Label(self.frame_inventaire, text="Équipements",
                 font=("Arial", 16)).grid(row=0, column=0, columnspan=2, pady=(0, 10))

        frame_recherche = tk.Frame(self.frame_inventaire)
        frame_recherche.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        tk.Label(frame_recherche, text="Rechercher (code) :").pack(side="left")
        self.entree_recherche_inventaire = tk.Entry(frame_recherche)
        self.entree_recherche_inventaire.pack(side="left", fill="x", expand=True, padx=(5, 5))
        tk.Button(frame_recherche, text="Rechercher",
                  command=self.controleur.rechercher_inventaire).pack(side="left")

        frame_boutons = tk.Frame(self.frame_inventaire)
        frame_boutons.grid(row=2, column=0, sticky="n", padx=(0, 10))
        tk.Button(frame_boutons, text="Ajouter un équipement", width=20, height=2,
                  command=self.ouvrir_fenetre_equipement).pack(pady=2)
        tk.Button(frame_boutons, text="Modifier", width=20, height=2,
                  command=self.modifier_equipement_selectionne).pack(pady=2)
        tk.Button(frame_boutons, text="Supprimer", width=20, height=2,
                  command=self.supprimer_equipement_selectionne).pack(pady=2)

        self.liste_inventaire = ttk.Treeview(
            self.frame_inventaire,
            columns=("code", "nom", "etat"),
            show="headings")
        for col, titre, largeur in (("code", "Code", 100), ("nom", "Équipement", 250),
                                    ("etat", "État", 120)):
            self.liste_inventaire.heading(col, text=titre)
            self.liste_inventaire.column(col, width=largeur)
        self.liste_inventaire.grid(row=2, column=1, sticky="nsew")

        self.frame_inventaire.columnconfigure(1, weight=1)
        self.frame_inventaire.rowconfigure(2, weight=1)

    def montrer_inventaire(self):
        self.frame_inventaire.tkraise()
        self.bouton_navigation.config(text="Emprunteurs", command=self.montrer_emprunteurs)
        self.controleur.rechercher_inventaire()   # rafraîchit la liste à chaque affichage

    def montrer_emprunteurs(self):
        self.frame_emprunteurs.tkraise()
        self.bouton_navigation.config(text="Inventaire", command=self.montrer_inventaire)

    def maj_inventaire(self, equipements):
        for element in self.liste_inventaire.get_children():
            self.liste_inventaire.delete(element)
        for e in equipements:
            self.liste_inventaire.insert("", tk.END, iid=str(e.code),
                                         values=(e.code, e.info, e.etat.value))

    def ouvrir_fenetre_equipement(self, equipement=None):
        # equipement = None : ajout; sinon : modification de cet équipement
        modification = equipement is not None
        titre = "Modifier un équipement" if modification else "Ajout d'un équipement"

        fenetre = tk.Toplevel(self)
        fenetre.title(titre)
        fenetre.transient(self)
        fenetre.grab_set()

        tk.Label(fenetre, text=titre,
                 font=("Arial", 16)).grid(row=0, column=0, columnspan=2, padx=20, pady=10)

        tk.Label(fenetre, text="Code :").grid(row=1, column=0, sticky="w", padx=(20, 5), pady=2)
        entree_code = tk.Entry(fenetre)
        entree_code.grid(row=1, column=1, padx=(0, 20), pady=2)

        tk.Label(fenetre, text="Nom :").grid(row=2, column=0, sticky="w", padx=(20, 5), pady=2)
        entree_nom = tk.Entry(fenetre)
        entree_nom.grid(row=2, column=1, padx=(0, 20), pady=2)

        tk.Label(fenetre, text="État :").grid(row=3, column=0, sticky="w", padx=(20, 5), pady=2)
        etat = tk.StringVar(value=self.controleur.ETATS_PERMIS[0])
        tk.OptionMenu(fenetre, etat, *self.controleur.ETATS_PERMIS).grid(
            row=3, column=1, sticky="ew", padx=(0, 20), pady=2)

        if modification:
            entree_code.insert(0, equipement.code)
            entree_code.config(state="disabled")   # le code est l'identifiant : non modifiable
            entree_nom.insert(0, equipement.info)
            etat.set(equipement.etat.value)

        label_erreur = tk.Label(fenetre, text="", fg="red")
        label_erreur.grid(row=4, column=0, columnspan=2)

        def valider():
            if modification:
                erreur = self.controleur.modifier_equipement(
                    equipement.code, entree_nom.get(), etat.get())
            else:
                erreur = self.controleur.ajouter_equipement(
                    entree_code.get(), entree_nom.get(), etat.get())
            if erreur:
                label_erreur.config(text=erreur)
            else:
                fenetre.destroy()

        tk.Button(fenetre, text="Enregistrer" if modification else "Ajouter",
                  width=12, command=valider).grid(row=5, column=0, pady=10)
        tk.Button(fenetre, text="Annuler", width=12,
                  command=fenetre.destroy).grid(row=5, column=1, pady=10)

    def modifier_equipement_selectionne(self):
        selection = self.liste_inventaire.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Sélectionne un équipement dans la liste.",
                                   parent=self)
            return
        equipement = self.controleur.trouver_equipement(selection[0])
        if equipement is not None:
            self.ouvrir_fenetre_equipement(equipement)

    def supprimer_equipement_selectionne(self):
        selection = self.liste_inventaire.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Sélectionne un équipement dans la liste.",
                                   parent=self)
            return
        code = selection[0]
        if not messagebox.askyesno("Confirmation",
                                   f"Voulez-vous vraiment supprimer l'équipement {code} ?",
                                   parent=self):
            return
        erreur = self.controleur.supprimer_equipement(code)
        if erreur:
            messagebox.showerror("Suppression impossible", erreur, parent=self)

    def retour_connexion(self):
        self.frame_haut.destroy()
        self.frame_gauche.destroy()
        self.frame_emprunteurs.destroy()
        self.frame_inventaire.destroy()

        self.ouvrir_page_connexion()

    def maj_liste(self, elements):
        for element in self.liste.get_children():
            self.liste.delete(element)

        for u in elements:
            self.liste.insert("", tk.END, iid=str(u.matricule), values=(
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
        
        matricule = selection[0]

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

        def supprimer():
            if not messagebox.askyesno(
                    "Confirmation",
                    f"Voulez-vous vraiment supprimer l'emprunteur {matricule} ?",
                    parent=fenetre):
                return
            erreur = self.controleur.supprimer_emprunteur(matricule)
            if erreur:
                messagebox.showerror("Suppression impossible", erreur, parent=fenetre)
            else:
                fenetre.destroy()

        tk.Button(fenetre, text="Supprimer", width=12, command=supprimer).grid(row=6, column=0, pady=10)
        tk.Button(fenetre, text="Fermer", width=12, command=fenetre.destroy).grid(row=6, column=1, pady=10)
