from classe.Equipement import Equipement, Etat
from classe.Emprunteur import Emprunteur
from classe.Emprunt import Emprunt
from classe.Usager import Usager
from datetime import date
from pathlib import Path
import csv

DOSSIER_DONNEES = Path(__file__).resolve().parent

class Modele:
    
    ETATS_PERMIS = (Etat.DISPO.value, Etat.NON_DISPO.value, Etat.EN_PANNE.value)

    def __init__(self, dossier_donnees=DOSSIER_DONNEES):
        dossier = Path(dossier_donnees)
        self.fichier_equipements = dossier / "inventaire_equipements.csv"
        self.fichier_emprunteurs = dossier / "liste_emprunteurs.csv"
        self.fichier_usagers = dossier / "liste_usagers.csv"
        self.fichier_emprunts = dossier / "liste_emprunts.csv"
        self.charger_donnees()

    def authentifier(self, utilisateur, mot_de_passe):
        with self.fichier_usagers.open(encoding="utf-8", newline="") as fichier:
            return any(
                ligne["nom_utilisateur"] == utilisateur
                and ligne["mot_de_passe"] == mot_de_passe
                for ligne in csv.DictReader(fichier)
            )

    def rechercher_emprunteurs(self, texte=""):
        filtre = texte.strip().casefold()
        return [
            emprunteur for emprunteur in self.emprunteurs
            if filtre in str(emprunteur.matricule).casefold()
        ]

    def rechercher_equipements(self, texte=""):
        filtre = texte.strip().casefold()
        return [
            equipement for equipement in self.equipements
            if filtre in str(equipement.code).casefold()
        ]

    def charger_donnees(self):
        self.convertir_liste_equipement(
            self.lire_csv(self.fichier_equipements)[1:]
        )

        self.convertir_liste_emprunteur(
            self.lire_csv(self.fichier_emprunteurs)[1:]
        )

        self.convertir_liste_usagers(
            self.lire_csv(self.fichier_usagers)[1:]
        )

        self.convertir_liste_emprunts(
            self.lire_csv(self.fichier_emprunts)[1:]
        )

    def ajouter_utilisateur(self, nom_utilisateur, mot_de_passe):

        if not nom_utilisateur.strip() or not mot_de_passe.strip():
            return "Tous les champs sont obligatoires"

        usagers = self.lire_csv(self.fichier_usagers)

        if not usagers:
            usagers = [["nom_utilisateur", "mot_de_passe"]]

        for u in usagers[1:]:
            if u[0] == nom_utilisateur:
                return "Ce nom d'utilisateur existe déjà"

        usager = Usager(nom_utilisateur, mot_de_passe)

        self.usagers.append(usager)
        usagers.append([nom_utilisateur, mot_de_passe])

        self.mettre_a_Jour_inventaire(
            self.fichier_usagers, usagers
        )

        return None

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


        emprunteur = Emprunteur(matricule, nom, prenom, statut)


        liste = [["matricule", "nom", "prenom", "status"]]
        liste.extend(
            [e.matricule, e.nom, e.prenom, e.status.value]
            for e in [*self.emprunteurs, emprunteur]
        )
        self.mettre_a_Jour_inventaire(self.fichier_emprunteurs, liste)
        self.emprunteurs.append(emprunteur)

        return None
    
    def supprimer_emprunteur_csv(self,matricule):
        emprunteur = self.trouver_emprunteur(matricule)
        if emprunteur is None:
            return "Utilisateur introuvable"
        
        self.emprunteurs.remove(emprunteur)
        
        liste = [["matricule", "nom", "prenom", "status"]]
        liste.extend(
            [e.matricule, e.nom, e.prenom, e.status.value]
            for e in [*self.emprunteurs, emprunteur]
        )
        self.mettre_a_Jour_inventaire(self.fichier_emprunteurs, liste)
        self.emprunteurs.append(emprunteur)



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
            self.fichier_equipements, liste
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
            self.fichier_emprunts, liste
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

    def equipement_en_pret(self, code):
        equipement = self.trouver_equipement(code)
        if equipement is not None and equipement.etat == Etat.EMPRUNTE:
            return True
        return any(str(emprunt.code) == str(code) for emprunt in self.emprunts)

    def ajouter_equipement(self, code, nom, etat):
        if etat not in self.ETATS_PERMIS:
            return "État invalide"
        return self.ajouter_equipement_csv(code.strip(), nom.strip(), etat)

    def modifier_equipement(self, code, nom, etat):
        equipement = self.trouver_equipement(code)
        if equipement is None:
            return "Cet équipement n'existe pas"
        if self.equipement_en_pret(code):
            return "Impossible de modifier un équipement en prêt"
        if not nom.strip():
            return "Tous les champs sont obligatoires"
        if etat not in self.ETATS_PERMIS:
            return "État invalide"

        equipement.info = nom.strip()
        equipement.modifier_etat(etat)
        self.sauvegarder_equipements()
        return None

    def supprimer_equipement(self, code):
        equipement = self.trouver_equipement(code)
        if equipement is None:
            return "Cet équipement n'existe pas"
        if self.equipement_en_pret(code):
            return "Impossible de supprimer un équipement en prêt"

        self.equipements.remove(equipement)
        self.sauvegarder_equipements()
        return None

    def sauvegarder_emprunteurs(self):
        liste = [["matricule", "nom", "prenom", "status"]]
        liste.extend(
            [e.matricule, e.nom, e.prenom, e.status.value]
            for e in self.emprunteurs
        )
        self.mettre_a_Jour_inventaire(self.fichier_emprunteurs, liste)

    def supprimer_emprunteur(self, matricule):
        emprunteur = self.trouver_emprunteur(matricule)
        if emprunteur is None:
            return "Cet emprunteur n'existe pas"
        if any(str(emprunt.matricule) == str(matricule) for emprunt in self.emprunts):
            return "Impossible de supprimer un emprunteur qui a des emprunts en cours"

        self.emprunteurs.remove(emprunteur)
        self.sauvegarder_emprunteurs()
        return None

if __name__ == "__main__":
    from Controleur import Controleur

    Controleur(Modele()).demarrer()
