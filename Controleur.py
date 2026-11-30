from Modele import Modele
from Vue import Vue
import Equipement
import Emprunteur
import Emprunt
import csv
FICHIEREQUIPEMENTS = "inventaire_equipements.csv"
FICHIEREMPRUNTEURS = "liste_emprunteurs.csv"
FICHIERUSAGERS = "liste_usagers.csv"
FICHIEREMPRUNTS = "liste_emprunts.csv"
equipements = []
emprunteurs = []
usagers = []
emprunts = []


class Controleur:
    def __init__(self):
        self.modele = Modele()
        self.vue = Vue(self)

    def connecter(self):
        utilisateur = self.vue.entree_utilisateur.get()
        mot_de_passe = self.vue.entree_mot_de_passe.get()

        try:
            with open(FICHIERUSAGERS, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    if (row["nom_utilisateur"] == utilisateur and
                        row["mot_de_passe"] == mot_de_passe):

                        self.vue.afficher_inventaire()
                        self.vue.maj_liste(self.modele.obtenir_liste())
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

        try:
            with open(FICHIERUSAGERS, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                utilisateurs = list(reader)

            for u in utilisateurs:
                if u["nom_utilisateur"] == nom_utilisateur:
                    return "Ce nom d'utilisateur existe déjà"

        except FileNotFoundError:
            utilisateurs = []

        nouveau_fichier = not utilisateurs

        with open(FICHIERUSAGERS, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            if nouveau_fichier:
                writer.writerow(["nom_utilisateur", "mot_de_passe"])

            writer.writerow([nom_utilisateur, mot_de_passe])


    def deconnecter(self):
        self.vue.retour_connexion()

    def demarrer(self):
        self.vue.mainloop()

    def rechercher(self):
        texte = self.vue.entree_recherche.get()
        elements = self.modele.obtenir_liste(texte)
        self.vue.maj_liste(elements)

    def ouvrir_ajout(self):
        self.vue.ouvrir_fenetre_ajout()

    def ajouter_emprunteur(self, matricule, nom, prenom, statut):
        try:
            self.modele.ajouter_usager(matricule, nom, prenom, statut)
        except ValueError as e:
            return str(e)  # la vue affiche l'erreur dans la fenêtre d'ajout
        self.vue.maj_liste(self.modele.obtenir_liste())
        return None
    
    def ouvrir_fenetre_info(self):
        self.vue.ouvrir_fenetre_info()

    def information(self, matricule):
        for u in self.modele.usagers:
            if u.matricule == matricule:
                return u

        return None

    def trouver_emprunteur(self, matricule):
        with open(FICHIERUSAGERS, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row['name'] == matricule:
                    return row
                continue
            return None
        
    def ajouter_emprunt_csv(self, matricule, code, date):
        if self.verifier_disponibilite(code):
            emprunt = Emprunt(matricule, code, date)
            self.emprunts.append(emprunt)
            liste = [
                [e.matricule, e.code, e.date]
                for e in self.emprunts
            ]
            self.mettre_a_Jour_inventaire(FICHIEREMPRUNTS, liste)
        else:
            print(f"L'équipement avec le code {code} n'est pas disponible pour l'emprunt.")

    def verifier_disponibilite(self, code):
        for equipement in self.equipements:
            if equipement[0] == code:
                return equipement[2] == "disponible"
        return False
    
    def ajouter_equipement_csv(self, numero, nom, etat):
        equipement = Equipement(numero, nom, etat)
        self.equipements.append(equipement)
        liste = [
            [e.numero, e.nom, e.etat]
            for e in self.equipements
        ]
        self.mettre_a_Jour_inventaire(FICHIEREQUIPEMENTS, liste)

    def ajouter_emprunteur_csv(self, matricule, nom, prenom, statut):
        emprunteur = Emprunteur(matricule, nom, prenom, statut)
        self.emprunteurs.append(emprunteur)
        liste = [
            [e.matricule, e.nom, e.prenom, e.statut]
            for e in self.emprunteurs
        ]
        self.mettre_a_Jour_inventaire(FICHIEREMPRUNTEURS, liste)

    def lire_csv(self,fichier):
        with open(fichier, newline="", encoding="utf-8") as f:
            return list(csv.reader(f))

    def mettre_a_Jour_inventaire(self,fichier,liste):
        with open(fichier, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(liste)

    def charger_inventaire(self,fichier):
        with open(fichier, "r", newline="", encoding="utf-8") as file:
            csv_reader = csv.reader(file)
            liste = list(csv_reader)
        return liste
    
    def sortir_equipement(self, matricule, code):
        for equipement in self.equipements:
            if equipement.matricule == matricule:
                self.equipements.remove(equipement)
                return True
        return False

if __name__ == "__main__":
    app = Controleur()
    app.demarrer()

