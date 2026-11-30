from Modele import Modele
from Vue import Vue
import Equipement
import Usager
import csv
FICHIEREQ = "inventaire_equipements.csv"
FICHIERUS = "liste_usagers.csv"

class Controleur:
    def __init__(self):
        self.modele = Modele()
        self.vue = Vue(self)

    def connecter(self):
        utilisateur = self.vue.entree_utilisateur.get()
        mot_de_passe = self.vue.entree_mot_de_passe.get()

        try:
            with open(FICHIERUS, mode="r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    if (row["nom_utilisateur"] == utilisateur and
                        row["mot_de_passe"] == mot_de_passe):

                        self.vue.afficher_inventaire()
                        self.vue.maj_liste(self.modele.obtenir_liste())
                        return

            self.vue.label_erreur_connexion.config(
                text="Identifiant ou mot de passe incorrect"
            )

        except FileNotFoundError:
            self.vue.label_erreur_connexion.config(
                text="Fichier des utilisateurs introuvable"
            )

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
        with open(FICHIERUS, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row['name'] == matricule:
                    return row

    
    def lire_csv(self,fichier):
        with open(fichier, newline="", encoding="utf-8") as f:
            return list(csv.reader(f))

    def mettre_a_Jour_inventaire(self):
        with open(self.FICHIER, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(self.listeEquipement)

if __name__ == "__main__":
    app = Controleur()
    app.demarrer()

