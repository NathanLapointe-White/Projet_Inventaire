from Modele import Modele
from Vue import Vue


class Controleur:
    def __init__(self, modele=None):
        self.modele = modele if modele is not None else Modele()
        self.vue = Vue(self)

    def connecter(self, utilisateur, mot_de_passe):
        try:
            connexion_valide = self.modele.authentifier(utilisateur, mot_de_passe)
        except FileNotFoundError:
            self.vue.afficher_erreur_connexion("Fichier des utilisateurs introuvable")
            return

        if connexion_valide:
            self.vue.afficher_inventaire()
            self.rechercher()
        else:
            self.vue.afficher_erreur_connexion(
                "Nom d'utilisateur ou mot de passe incorrect"
            )

    def ajouter_utilisateur(self, nom_utilisateur, mot_de_passe):
        return self.modele.ajouter_utilisateur(nom_utilisateur, mot_de_passe)

    def deconnecter(self):
        self.vue.retour_connexion()

    def demarrer(self):
        self.vue.mainloop()

    def rechercher(self):
        elements = self.modele.rechercher_emprunteurs(self.vue.lire_recherche())
        self.vue.maj_liste(elements)

    def rechercher_inventaire(self):
        elements = self.modele.rechercher_equipements(
            self.vue.lire_recherche_inventaire()
        )
        self.vue.maj_inventaire(elements)

    def ajouter_emprunteur(self, matricule, nom, prenom, statut):
        erreur = self.modele.ajouter_emprunteur_csv(
            matricule.strip(), nom.strip(), prenom.strip(), statut
        )
        if erreur is None:
            self.rechercher()
        return erreur

    def information(self, matricule):
        return self.modele.information(matricule)

    def sortir_equipement(self, matricule, code):
        return self.modele.sortir_equipement(matricule, code)

    def retourner_equipement(self, matricule, code):
        return self.modele.retourner_equipement(matricule, code)


if __name__ == "__main__":
    app = Controleur()
    app.demarrer()
