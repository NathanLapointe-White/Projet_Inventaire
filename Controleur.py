from Vue import Vue
from Equipement import Equipement, Etat
from Emprunteur import Emprunteur
from Emprunt import Emprunt
from Usager import Usager
from datetime import date
from pathlib import Path
import csv

DOSSIER_DONNEES = Path(__file__).resolve().parent
FICHIEREQUIPEMENTS = DOSSIER_DONNEES / "inventaire_equipements.csv"
FICHIEREMPRUNTEURS = DOSSIER_DONNEES / "liste_emprunteurs.csv"
FICHIERUSAGERS = DOSSIER_DONNEES / "liste_usagers.csv"
FICHIEREMPRUNTS = DOSSIER_DONNEES / "liste_emprunts.csv"


class Controleur:

    def __init__(self):
        self.equipements = []
        self.emprunteurs = []
        self.usagers = []
        self.emprunts = []

        self.charger_donnees()

        self.vue = Vue(self)

    def charger_donnees(self):
        self.convertir_liste_equipement(
            self.lire_csv(FICHIEREQUIPEMENTS)[1:]
        )

        self.convertir_liste_emprunteur(
            self.lire_csv(FICHIEREMPRUNTEURS)[1:]
        )

        self.convertir_liste_usagers(
            self.lire_csv(FICHIERUSAGERS)[1:]
        )

        self.convertir_liste_emprunts(
            self.lire_csv(FICHIEREMPRUNTS)[1:]
        )

    def connecter(self):
        utilisateur = self.vue.entree_utilisateur.get()
        mot_de_passe = self.vue.entree_mot_de_passe.get()

        try:
            with open(FICHIERUSAGERS, "r",
                      newline="", encoding="utf-8") as file:

                reader = csv.DictReader(file)

                for row in reader:
                    if (row["nom_utilisateur"] == utilisateur
                            and row["mot_de_passe"] == mot_de_passe):

                        self.vue.afficher_inventaire()
                        self.rechercher()
                        return

            self.vue.label_erreur_connexion.config(
                text="Nom d'utilisateur ou mot de passe incorrect"
            )

        except FileNotFoundError:
            self.vue.label_erreur_connexion.config(
                text="Fichier des utilisateurs introuvable"
            )

    def ajouter_utilisateur(self, nom_utilisateur, mot_de_passe):

        if not nom_utilisateur.strip() or not mot_de_passe.strip():
            return "Tous les champs sont obligatoires"

        usagers = self.lire_csv(FICHIERUSAGERS)

        if not usagers:
            usagers = [["nom_utilisateur", "mot_de_passe"]]

        for u in usagers[1:]:
            if u[0] == nom_utilisateur:
                return "Ce nom d'utilisateur existe déjà"

        usager = Usager(nom_utilisateur, mot_de_passe)

        self.usagers.append(usager)
        usagers.append([nom_utilisateur, mot_de_passe])

        self.mettre_a_Jour_inventaire(
            FICHIERUSAGERS, usagers
        )

        return None

    def deconnecter(self):
        self.vue.retour_connexion()

    def demarrer(self):
        self.vue.mainloop()

    def rechercher(self):
        texte = self.vue.entree_recherche.get().strip().casefold()
        self.vue.maj_liste([
            emprunteur for emprunteur in self.emprunteurs
            if texte in str(emprunteur.matricule).casefold()
        ])

    def rechercher_inventaire(self):
        texte = self.vue.entree_recherche_inventaire.get().strip().casefold()
        self.vue.maj_inventaire([
            equipement for equipement in self.equipements
            if texte in str(equipement.code).casefold()
        ])

    def ajouter_emprunteur(self, matricule, nom, prenom, statut):
        erreur = self.ajouter_emprunteur_csv(
            matricule.strip(), nom.strip(), prenom.strip(), statut
        )
        if erreur is None:
            self.rechercher()
        return erreur

    def ouvrir_ajout(self):
        self.vue.ouvrir_fenetre_ajout()

    def ouvrir_fenetre_info(self):
        self.vue.ouvrir_fenetre_info()

    def information(self, matricule):
        emprunteur = self.trouver_emprunteur(matricule)
        if emprunteur is not None:
            emprunteur.emprunts = sum(
                str(emprunt.matricule) == str(matricule)
                for emprunt in self.emprunts
            )
        return emprunteur

    def trouver_emprunteur(self, matricule):

        for emprunteur in self.emprunteurs:
            if str(emprunteur.matricule) == str(matricule):
                return emprunteur

        return None

    def ajouter_emprunteur_csv(self, matricule, nom, prenom, statut):

        if not all(str(v).strip() for v in
                   [matricule, nom, prenom, statut]):
            return "Tous les champs sont obligatoires"

        if self.trouver_emprunteur(matricule) is not None:
            return "Ce matricule existe déjà"

        try:
            emprunteur = Emprunteur(matricule, nom, prenom, statut)
        except ValueError:
            return "Statut invalide"

        liste = [["matricule", "nom", "prenom", "status"]]
        liste.extend(
            [e.matricule, e.nom, e.prenom, e.status.value]
            for e in [*self.emprunteurs, emprunteur]
        )
        self.mettre_a_Jour_inventaire(FICHIEREMPRUNTEURS, liste)
        self.emprunteurs.append(emprunteur)

        return None

    def trouver_equipement(self, code):

        for equipement in self.equipements:
            if str(equipement.code) == str(code):
                return equipement

        return None

    def verifier_disponibilite(self, code):

        equipement = self.trouver_equipement(code)

        if equipement is None:
            return False

        return equipement.etat == Etat.DISPO and all(
            str(emprunt.code) != str(code) for emprunt in self.emprunts
        )

    def ajouter_equipement_csv(self, numero, nom, etat):

        if not all(str(v).strip() for v in [numero, nom, etat]):
            return "Tous les champs sont obligatoires"

        if self.trouver_equipement(numero) is not None:
            return "Ce numéro d'équipement existe déjà"

        try:
            equipement = Equipement(numero, nom, etat)
        except ValueError:
            return "État invalide"

        self.equipements.append(equipement)

        self.sauvegarder_equipements()

        return None

    def sauvegarder_equipements(self):

        liste = [
            [e.code, e.info, e.etat.value]
            for e in self.equipements
        ]

        liste.insert(0, ["no_équipement", "nom_équipement", "état"])

        self.mettre_a_Jour_inventaire(
            FICHIEREQUIPEMENTS, liste
        )

    def ajouter_emprunt_csv(self, matricule, code, date):

        if self.trouver_emprunteur(matricule) is None:
            return "Cet emprunteur n'existe pas"

        if not self.verifier_disponibilite(code):
            return "Cet équipement n'est pas disponible"

        emprunt = Emprunt(matricule, code, date)

        self.emprunts.append(emprunt)

        self.sauvegarder_emprunts()

        equipement = self.trouver_equipement(code)
        equipement.modifier_etat(Etat.EMPRUNTE)

        self.sauvegarder_equipements()

        return None

    def sauvegarder_emprunts(self):

        liste = [
            [e.matricule, e.code, e.date]
            for e in self.emprunts
        ]

        liste.insert(0, ["matricule", "code", "date"])

        self.mettre_a_Jour_inventaire(
            FICHIEREMPRUNTS, liste
        )

    def sortir_equipement(self, matricule, code):

        resultat = self.ajouter_emprunt_csv(
            matricule, code, date.today().isoformat()
        )

        return resultat is None

    def retourner_equipement(self, matricule, code):

        for emprunt in self.emprunts:

            if (str(emprunt.matricule) == str(matricule)
                    and str(emprunt.code) == str(code)):

                equipement = self.trouver_equipement(code)

                if equipement is None:
                    return False

                self.emprunts.remove(emprunt)

                equipement.modifier_etat(Etat.DISPO)

                self.sauvegarder_emprunts()
                self.sauvegarder_equipements()

                return True

        return False

    def convertir_liste_equipement(self, liste):

        self.equipements = []

        for element in liste:
            self.equipements.append(
                Equipement(element[0], element[1], element[2])
            )

    def convertir_liste_emprunteur(self, liste):

        self.emprunteurs = []

        for element in liste:
            self.emprunteurs.append(
                Emprunteur(
                    element[0],
                    element[1],
                    element[2],
                    element[3]
                )
            )

    def convertir_liste_emprunts(self, liste):

        self.emprunts = []

        for element in liste:
            self.emprunts.append(
                Emprunt(element[0], element[1], element[2])
            )

    def convertir_liste_usagers(self, liste):

        self.usagers = []

        for element in liste:
            self.usagers.append(
                Usager(element[0], element[1])
            )

    def lire_csv(self, fichier):

        try:
            with open(fichier, "r",
                      newline="", encoding="utf-8") as f:

                return [
                    ligne for ligne in csv.reader(f)
                    if ligne
                ]

        except FileNotFoundError:
            return []

    def mettre_a_Jour_inventaire(self, fichier, liste):

        with open(fichier, "w",
                  newline="", encoding="utf-8") as f:

            csv.writer(f).writerows(liste)


if __name__ == "__main__":
    app = Controleur()
    app.demarrer()
