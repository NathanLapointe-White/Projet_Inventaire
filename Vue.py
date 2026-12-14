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
        self.mode_sombre = False
        self.style = ttk.Style(self)
        self.theme_clair = self.style.theme_use()

        self.ouvrir_page_connexion()

    def basculer_theme(self):
        self.mode_sombre = not self.mode_sombre
        self.bouton_theme.config(text="Mode clair" if self.mode_sombre else "Mode sombre")
        if self.mode_sombre:
            if "inventaire_sombre" not in self.style.theme_names():
                self.style.theme_create("inventaire_sombre", parent="clam")
            self.style.theme_use("inventaire_sombre")
            self.style.configure("Treeview", background="#354357", fieldbackground="#354357",
                                 foreground="#F2F5FA", bordercolor="#53647A")
            self.style.map("Treeview", background=[("selected", "#38679B")],
                           foreground=[("selected", "white")])
            self.style.configure("Treeview.Heading", background="#465971", foreground="white",
                                 bordercolor="#53647A", lightcolor="#53647A", darkcolor="#354357")
            self.style.map("Treeview.Heading", background=[("active", "#526A86")])
        else:
            self.style.theme_use(self.theme_clair)
        self.appliquer_theme(self)

    def appliquer_theme(self, widget):
        if not self.mode_sombre:
            if hasattr(widget, "_couleurs_claires"):
                widget.configure(**widget._couleurs_claires)
        elif not isinstance(widget, ttk.Widget):
            couleurs = {"background": "#2D3849"}
            if isinstance(widget, (tk.Label, tk.LabelFrame)):
                couleurs["foreground"] = "#FFA8A8" if widget.cget("foreground") == "red" else "#F2F5FA"
            elif isinstance(widget, tk.Menu):
                couleurs.update(background="#293649", foreground="white",
                                activebackground="#38679B", activeforeground="white",
                                disabledforeground="#FFCA91")
            elif isinstance(widget, (tk.Button, tk.Menubutton)):
                couleurs.update(background="#455873", foreground="#FFFFFF",
                                activebackground="#567297", activeforeground="white",
                                disabledforeground="#A9B7CB")
            elif isinstance(widget, tk.Entry):
                couleurs.update(background="#39495F", foreground="white", insertbackground="white",
                                disabledbackground="#354357", disabledforeground="#CBD5E1",
                                selectbackground="#38679B", selectforeground="white")
            if not hasattr(widget, "_couleurs_claires"):
                widget._couleurs_claires = {cle: widget.cget(cle) for cle in couleurs}
            widget.configure(**couleurs)
        for enfant in widget.winfo_children():
            self.appliquer_theme(enfant)

    def creer_popup(self, parent=None):
        fenetre = tk.Toplevel(parent if parent is not None else self)
        if self.mode_sombre:
            fenetre.after_idle(self.appliquer_theme, fenetre)
        return fenetre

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

    def soumettre_connexion(self):
        self.controleur.connecter(
            self.entree_utilisateur.get(), self.entree_mot_de_passe.get()
        )

    def afficher_erreur_connexion(self, message):
        self.label_erreur_connexion.config(text=message)

    def ouvrir_administration(self):
        if not self.controleur.est_admin():
            return
        fenetre = self.creer_popup()
        fenetre.title("Administration")
        fenetre.transient(self)
        fenetre.grab_set()
        tk.Label(fenetre, text="Administration", font=("Arial", 16)).pack(padx=40, pady=15)

        def ouvrir_formulaire(ouvrir):
            formulaire = ouvrir(fenetre)
            fenetre.wait_window(formulaire)
            if fenetre.winfo_exists():
                fenetre.grab_set()

        tk.Button(fenetre, text="Ajouter un usager", width=22, height=2,
                  command=lambda: ouvrir_formulaire(self.ouvrir_fenetre_utilisateur)).pack(pady=3)
        tk.Button(fenetre, text="Supprimer un usager", width=22, height=2,
                  command=lambda: ouvrir_formulaire(self.ouvrir_suppression_usager)).pack(pady=3)
        tk.Button(fenetre, text="Fermer", width=12, command=fenetre.destroy).pack(pady=12)

    def ouvrir_suppression_usager(self, parent):
        fenetre = self.creer_popup(parent)
        fenetre.title("Supprimer un usager")
        fenetre.transient(parent)
        fenetre.grab_set()
        tk.Label(fenetre, text="Supprimer un usager", font=("Arial", 16)).grid(
            row=0, column=0, columnspan=2, padx=30, pady=15)
        noms = self.controleur.usagers_supprimables()
        choix = tk.StringVar(fenetre, value="Choisir un usager" if noms else "Aucun usager à supprimer")

        def confirmer():
            nom = choix.get()
            if nom not in noms or not messagebox.askyesno(
                    "Confirmer la suppression", f"Supprimer définitivement le compte « {nom} » ?",
                    parent=fenetre, default=messagebox.NO):
                return
            erreur = self.controleur.supprimer_utilisateur(nom)
            if erreur:
                messagebox.showerror("Suppression impossible", erreur, parent=fenetre)
            else:
                fenetre.destroy()

        bouton = tk.Button(fenetre, text="Confirmer", width=12, state="disabled", command=confirmer)
        bouton.grid(row=2, column=0, padx=10, pady=15)
        tk.Button(fenetre, text="Annuler", width=12, command=fenetre.destroy).grid(
            row=2, column=1, padx=10, pady=15)
        if noms:
            menu = tk.OptionMenu(fenetre, choix, *noms, command=lambda nom: bouton.config(state="normal"))
        else:
            menu = tk.Label(fenetre, textvariable=choix)
        menu.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20)
        return fenetre

    def ouvrir_fenetre_utilisateur(self, parent):
        fenetre = self.creer_popup(parent)
        fenetre.title("Ajouter un usager")
        fenetre.geometry("350x250")
        fenetre.resizable(False, False)
        fenetre.transient(parent)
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
        return fenetre

    def afficher_inventaire(self, utilisateur):
        self.frame_connexion.destroy()
        self._creer_widgets(utilisateur)
        if self.mode_sombre:
            self.appliquer_theme(self)

    def _creer_widgets(self, utilisateur):
        # Section du haut + titre
        self.frame_haut = tk.Frame(self, padx=10, pady=10)
        self.frame_haut.grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(self.frame_haut, text=f"Bonjour, {utilisateur} !", font=("Arial", 16)).pack()

        # Section de gauche : bouton de navigation + Déconnexion
        self.frame_gauche = tk.LabelFrame(self, text="Saisie", padx=10, pady=10)
        self.frame_gauche.grid(row=1, column=0, sticky="ns", padx=10, pady=10)

        sections = (("Emprunteurs", self.montrer_emprunteurs),
                    ("Inventaire", self.montrer_inventaire),
                    ("Emprunts", self.montrer_emprunts))
        for rang, (titre, commande) in enumerate(sections):
            tk.Button(self.frame_gauche, text=titre, width=20, height=2, command=commande).grid(
                row=rang, column=0, pady=2, sticky="ew")
        self.frame_gauche.rowconfigure(3, weight=1)

        self.bouton_theme = tk.Button(self.frame_gauche, width=20, height=2,
                                      text="Mode clair" if self.mode_sombre else "Mode sombre",
                                      command=self.basculer_theme)
        self.bouton_theme.grid(row=4, column=0, pady=2, sticky="ew")
        if self.controleur.est_admin():
            tk.Button(self.frame_gauche, text="Administration", width=20, height=2,
                      command=self.ouvrir_administration).grid(row=5, column=0, pady=2, sticky="ew")
        tk.Button(self.frame_gauche, text="Déconnexion", command=self.controleur.deconnecter,
                  width=20, height=2).grid(row=6, column=0, pady=2, sticky="ew")

        # Les sections sont placées dans la même case de la grille
        self._creer_section_emprunteurs()
        self._creer_section_inventaire()
        self._creer_section_emprunts()
        self.frame_emprunteurs.tkraise()   # section visible au départ

        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

    def _creer_barre_recherche(self, parent, commande):
        recherche = tk.Frame(parent)
        recherche.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        tk.Label(recherche, text="Rechercher :").pack(side="left")
        entree = tk.Entry(recherche)
        entree.pack(side="left", fill="x", expand=True, padx=5)
        entree.bind("<Return>", lambda event: commande())
        tk.Button(recherche, text="Rechercher", command=commande).pack(side="left")
        return entree

    def lire_recherche(self):
        return self.entree_recherche.get()

    def lire_recherche_inventaire(self):
        return self.entree_recherche_inventaire.get()

    def _creer_section_emprunteurs(self):
        self.frame_emprunteurs = tk.LabelFrame(self, text="Liste", padx=10, pady=10)
        self.frame_emprunteurs.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)

        tk.Label(self.frame_emprunteurs, text="Emprunteurs",
                 font=("Arial", 16)).grid(row=0, column=0, columnspan=2, pady=(0, 10))

        self.entree_recherche = self._creer_barre_recherche(
            self.frame_emprunteurs, self.controleur.rechercher)
        frame_boutons = tk.Frame(self.frame_emprunteurs)
        frame_boutons.grid(row=2, column=0, sticky="n", padx=(0, 10))
        tk.Button(frame_boutons, text="Ajouter un emprunteur", width=20, height=2,
                  command=self.ouvrir_fenetre_ajout).pack(pady=2)
        tk.Button(frame_boutons, text="Information emprunteur", width=20, height=2,
                  command=self.ouvrir_fenetre_info).pack(pady=2)
        self.bouton_preter = tk.Button(frame_boutons, text="Prêter", width=20, height=2,
                                       state="disabled", command=self.ouvrir_fenetre_pret)
        self.bouton_preter.pack(pady=2)

        self.liste = ttk.Treeview(
            self.frame_emprunteurs,
            columns=("matricule", "nom", "prenom", "statut"),
            show="headings")
        for col, titre, largeur in (("matricule", "Matricule", 100), ("nom", "Nom", 150),
                                    ("prenom", "Prénom", 150), ("statut", "Statut", 100)):
            self.liste.heading(col, text=titre,
                               command=lambda c=col: self.trier_treeview(self.liste, c, False))
            self.liste.column(col, width=largeur)
        self.liste.grid(row=2, column=1, sticky="nsew")
        self.liste.bind("<<TreeviewSelect>>", self.actualiser_bouton_preter)

        self.frame_emprunteurs.columnconfigure(1, weight=1)
        self.frame_emprunteurs.rowconfigure(2, weight=1)

    def _creer_section_inventaire(self):
        self.frame_inventaire = tk.LabelFrame(self, text="Inventaire", padx=10, pady=10)
        self.frame_inventaire.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)

        tk.Label(self.frame_inventaire, text="Équipements",
                 font=("Arial", 16)).grid(row=0, column=0, columnspan=2, pady=(0, 10))

        self.entree_recherche_inventaire = self._creer_barre_recherche(
            self.frame_inventaire, self.controleur.rechercher_inventaire)
        frame_boutons = tk.Frame(self.frame_inventaire)
        frame_boutons.grid(row=2, column=0, sticky="n", padx=(0, 10))
        tk.Button(frame_boutons, text="Ajouter un équipement", width=20, height=2,
                  command=self.ouvrir_fenetre_equipement).pack(pady=2)
        tk.Button(frame_boutons, text="Modifier", width=20, height=2,
                  command=self.modifier_equipement_selectionne).pack(pady=2)
        tk.Button(frame_boutons, text="Supprimer", width=20, height=2,
                  command=self.supprimer_equipement_selectionne).pack(pady=2)
        self.bouton_info_emprunt = tk.Button(
            frame_boutons, text="Information de l'emprunt", width=20, height=2,
            state="disabled", command=self.ouvrir_fenetre_info_emprunt)
        self.bouton_info_emprunt.pack(pady=2)

        self.liste_inventaire = ttk.Treeview(
            self.frame_inventaire,
            columns=("code", "nom", "etat"),
            show="headings")
        for col, titre, largeur in (("code", "Code", 100), ("nom", "Équipement", 250),
                                    ("etat", "État", 120)):
            self.liste_inventaire.heading(col, text=titre, 
                                          command=lambda c=col: self.trier_treeview(self.liste_inventaire, c, False))
            self.liste_inventaire.column(col, width=largeur)
        self.liste_inventaire.grid(row=2, column=1, sticky="nsew")
        self.liste_inventaire.bind("<<TreeviewSelect>>", self.actualiser_bouton_info_emprunt)

        self.frame_inventaire.columnconfigure(1, weight=1)
        self.frame_inventaire.rowconfigure(2, weight=1)

    def _creer_section_emprunts(self):
        self.frame_emprunts = tk.LabelFrame(self, text="Liste", padx=10, pady=10)
        self.frame_emprunts.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
        self.frame_emprunts.columnconfigure(1, weight=1)
        self.frame_emprunts.rowconfigure(2, weight=1)
        tk.Label(self.frame_emprunts, text="Emprunts en cours", font=("Arial", 16)).grid(
            row=0, column=0, columnspan=2, pady=(0, 10))
        self.entree_recherche_emprunts = self._creer_barre_recherche(
            self.frame_emprunts, self.controleur.rechercher_emprunts)

        colonnes = ("Matricule", "Emprunteur", "Code", "Équipement", "Date du prêt")
        self.liste_emprunts = ttk.Treeview(self.frame_emprunts, columns=colonnes,
                                           show="headings", selectmode="browse")
        for titre, largeur in zip(colonnes, (85, 125, 75, 140, 100)):
            self.liste_emprunts.heading(titre, text=titre, command=lambda c=titre: self.trier_treeview(self.liste_emprunts, c, False))
            self.liste_emprunts.column(titre, width=largeur)
        self.liste_emprunts.grid(row=2, column=1, sticky="nsew")
        self.message_emprunts = tk.Label(self.frame_emprunts)
        self.message_emprunts.grid(row=3, column=1, pady=5)
        frame_boutons = tk.Frame(self.frame_emprunts)
        frame_boutons.grid(row=2, column=0, sticky="n", padx=(0, 10))
        self.bouton_retourner = tk.Button(frame_boutons, text="Retourner", width=20,
                                          height=2, state="disabled",
                                          command=self.retourner_emprunt_selectionne)
        self.bouton_retourner.pack(pady=2)
        self.bouton_information_pret = tk.Button(
            frame_boutons, text="Information", width=20, height=2, state="disabled",
            command=self.information_pret_selectionne)
        self.bouton_information_pret.pack(pady=2)
        self.liste_emprunts.bind("<<TreeviewSelect>>", self.actualiser_boutons_emprunts)

    def actualiser_boutons_emprunts(self, event=None):
        etat = "normal" if len(self.liste_emprunts.selection()) == 1 else "disabled"
        self.bouton_retourner.config(state=etat)
        self.bouton_information_pret.config(state=etat)

    def information_pret_selectionne(self):
        selection = self.liste_emprunts.selection()
        if len(selection) == 1:
            self.afficher_information_emprunt(self.liste_emprunts.set(selection[0], "Code"))

    def retourner_emprunt_selectionne(self):
        selection = self.liste_emprunts.selection()
        if len(selection) != 1:
            return
        matricule = self.liste_emprunts.set(selection[0], "Matricule")
        code = self.liste_emprunts.set(selection[0], "Code")
        if not messagebox.askyesno("Confirmation",
                                   f"Confirmer le retour de l'équipement {code} pour le matricule {matricule} ?",
                                   parent=self):
            return
        if not self.controleur.retourner_equipement(matricule, code):
            messagebox.showerror("Retour impossible", "Emprunt ou équipement introuvable.", parent=self)

    def montrer_emprunts(self):
        self.frame_emprunts.tkraise()
        self.controleur.rechercher_emprunts()
        self.trier_treeview(self.liste_emprunts, "Date du prêt", inverse=False)

    def lire_recherche_emprunts(self):
        return self.entree_recherche_emprunts.get()

    def maj_emprunts(self, lignes):
        for element in self.liste_emprunts.get_children():
            self.liste_emprunts.delete(element)
        self.actualiser_boutons_emprunts()
        for ligne in lignes:
            self.liste_emprunts.insert("", tk.END, values=ligne)
        message = "Aucun résultat" if self.lire_recherche_emprunts().strip() else "Aucun emprunt en cours"
        self.message_emprunts.config(text="" if lignes else message)

    def montrer_inventaire(self):
        self.frame_inventaire.tkraise()
        self.controleur.rechercher_inventaire()  # rafraîchit la liste à chaque affichage
        self.trier_treeview(self.liste_inventaire, "code", inverse=False) 

    def montrer_emprunteurs(self):
        self.frame_emprunteurs.tkraise()
        self.controleur.rechercher()
        self.trier_treeview(self.liste, "nom", inverse=False)

    def maj_inventaire(self, equipements):
        self.bouton_info_emprunt.config(state="disabled")
        for element in self.liste_inventaire.get_children():
            self.liste_inventaire.delete(element)
        for e in equipements:
            self.liste_inventaire.insert("", tk.END, iid=str(e.code),
                                         values=(e.code, e.info, e.etat.value))

    def actualiser_bouton_info_emprunt(self, event):
        selection = self.liste_inventaire.selection()
        actif = len(selection) == 1 and self.controleur.equipement_indisponible(selection[0])
        self.bouton_info_emprunt.config(state="normal" if actif else "disabled")

    def ouvrir_fenetre_info_emprunt(self):
        code = self.code_equipement_selectionne()
        if code is None or not self.controleur.equipement_indisponible(code):
            return
        self.afficher_information_emprunt(code)

    def afficher_information_emprunt(self, code):
        informations = self.controleur.information_emprunt(code)
        if informations is None:
            messagebox.showinfo("Information de l'emprunt",
                                f"Aucun emprunt en cours pour l'équipement {code}.", parent=self)
            return

        fenetre = self.creer_popup()
        fenetre.title("Information de l'emprunt")
        fenetre.transient(self)
        fenetre.grab_set()
        tk.Label(fenetre, text="Information de l'emprunt", font=("Arial", 16)).grid(
            row=0, column=0, columnspan=2, padx=20, pady=10)
        champs = ("Matricule", "Emprunteur", "Code", "Équipement", "Date du prêt", "Prêté par")
        for rang, (champ, valeur) in enumerate(zip(champs, informations), start=1):
            tk.Label(fenetre, text=f"{champ} :").grid(row=rang, column=0, sticky="w", padx=(20, 5), pady=2)
            tk.Label(fenetre, text=valeur).grid(row=rang, column=1, sticky="w", padx=(0, 20))
        tk.Button(fenetre, text="Fermer", width=12, command=fenetre.destroy).grid(
            row=len(champs) + 1, column=0, columnspan=2, pady=10)

    def ouvrir_fenetre_equipement(self, equipement=None):
        # equipement = None : ajout; sinon : modification de cet équipement
        modification = equipement is not None
        titre = "Modifier un équipement" if modification else "Ajout d'un équipement"

        fenetre = self.creer_popup()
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

    def code_equipement_selectionne(self):
        selection = self.liste_inventaire.selection()
        if len(selection) != 1:
            messagebox.showwarning("Sélection", "Sélectionne un équipement dans la liste.",
                                   parent=self)
            return None
        return selection[0]

    def modifier_equipement_selectionne(self):
        code = self.code_equipement_selectionne()
        if code is None:
            return
        equipement = self.controleur.trouver_equipement(code)
        if equipement is not None:
            self.ouvrir_fenetre_equipement(equipement)

    def supprimer_equipement_selectionne(self):
        code = self.code_equipement_selectionne()
        if code is None:
            return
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
        self.frame_emprunts.destroy()

        self.ouvrir_page_connexion()
        if self.mode_sombre:
            self.appliquer_theme(self.frame_connexion)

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

    def trier_treeview(self, treeview, colonne,inverse=False):
        elements = [(treeview.set(element,colonne), element)
                    for element in treeview.get_children("")
                    ]
        
        elements.sort(key = lambda x: x[0].lower(), reverse=inverse)

        for index, (_, element) in enumerate(elements):
            treeview.move(element, "", index)

        treeview.heading(
            colonne,
            command=lambda c=colonne, inv=not inverse: self.trier_treeview(treeview, c, inv),
        )

    def ouvrir_fenetre_ajout(self):
        fenetre = self.creer_popup()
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

    def actualiser_bouton_preter(self, event):
        self.bouton_preter.config(state="normal" if len(self.liste.selection()) == 1 else "disabled")

    def ouvrir_fenetre_pret(self):
        selection = self.liste.selection()
        if len(selection) != 1:
            return
        matricule = selection[0]

        fenetre = self.creer_popup()
        fenetre.title("Prêter un équipement")
        fenetre.transient(self)
        fenetre.grab_set()

        tk.Label(fenetre, text="Prêter un équipement", font=("Arial", 16)).grid(
            row=0, column=0, columnspan=2, padx=20, pady=10)
        tk.Label(fenetre, text="Matricule :").grid(row=1, column=0, sticky="w", padx=(20, 5))
        tk.Label(fenetre, text=matricule).grid(row=1, column=1, sticky="w")
        tk.Label(fenetre, text="Équipement :").grid(row=2, column=0, sticky="w", padx=(20, 5))
        choix = tk.Button(fenetre, text="Choisir un équipement  ▾", width=42, anchor="w")
        choix.grid(row=2, column=1, padx=(0, 20), pady=5, sticky="ew")
        cadre = tk.Frame(fenetre)
        cadre.grid(row=3, column=0, columnspan=2, padx=20, sticky="ew")
        cadre.grid_remove()
        liste = ttk.Treeview(cadre, show="tree", selectmode="none", height=9)
        liste.column("#0", width=420)
        barre = ttk.Scrollbar(cadre, orient="vertical", command=liste.yview)
        liste.config(yscrollcommand=barre.set)
        barre.pack(side="right", fill="y")
        liste.pack(fill="both", expand=True)
        liste.tag_configure("indisponible",
                            foreground="#FFCA91" if self.mode_sombre else "#85420C",
                            background="#293649" if self.mode_sombre else "#FFF2E4")

        def basculer_liste():
            if cadre.winfo_ismapped():
                cadre.grid_remove()
                choix.focus_set()
            else:
                cadre.grid()
                liste.focus_set()

        choix.config(command=basculer_liste)
        label_erreur = tk.Label(fenetre, text="", fg="red")
        label_erreur.grid(row=4, column=0, columnspan=2)

        def valider(code):
            if self.controleur.sortir_equipement(matricule, code):
                fenetre.destroy()
            else:
                label_erreur.config(text="Prêt impossible. Vérifiez la disponibilité de l'équipement.")

        bouton_valider = tk.Button(fenetre, text="Prêter", width=12, state="disabled")
        bouton_valider.grid(row=5, column=0, pady=10)
        tk.Button(fenetre, text="Annuler", width=12, command=fenetre.destroy).grid(
            row=5, column=1, pady=10)

        disponibles = {}

        def choisir(ligne):
            if ligne not in disponibles:
                return
            code, libelle = disponibles[ligne]
            choix.config(text=f"{libelle}  ▾")
            basculer_liste()
            label_erreur.config(text="")
            bouton_valider.config(state="normal", command=lambda: valider(code))

        indisponibles = []
        for code, nom, motif in self.controleur.equipements_pour_pret():
            libelle = f"{code} — {nom}"
            if motif is None:
                ligne = liste.insert("", "end", text=libelle)
                disponibles[ligne] = (code, libelle)
            else:
                indisponibles.append(f"[{motif.upper()}]  {libelle}")

        if not disponibles:
            label_erreur.config(text="Aucun équipement disponible.")
        else:
            liste.focus(next(iter(disponibles)))
        for libelle in indisponibles:
            liste.insert("", "end", text=libelle, tags=("indisponible",))

        liste.bind("<ButtonRelease-1>", lambda event: choisir(liste.identify_row(event.y)))
        liste.bind("<Return>", lambda event: choisir(liste.focus()))
        liste.bind("<Escape>", lambda event: basculer_liste())

    def ouvrir_fenetre_info(self):
        selection = self.liste.selection()

        if not selection:
            return
        
        matricule = selection[0]

        fenetre = self.creer_popup()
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
