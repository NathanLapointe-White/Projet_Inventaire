from Modele import Modele
from Vue import Vue



class Controleur:

    ETATS_PERMIS = Modele.ETATS_PERMIS

    def __init__(self, modele=None):
        self.utilisateur_connecte = ""
        self.modele = modele if modele is not None else Modele()
        self.vue = Vue(self)

    def connecter(self, utilisateur, mot_de_passe):
        try:
            connexion_valide = self.modele.authentifier(utilisateur, mot_de_passe)
        except FileNotFoundError:
            self.vue.afficher_erreur_connexion("Fichier des utilisateurs introuvable")
            return

        if connexion_valide:
            self.utilisateur_connecte = utilisateur
            self.vue.afficher_inventaire(utilisateur)
            self.rechercher()
        else:
            self.vue.afficher_erreur_connexion(
                "Nom d'utilisateur ou mot de passe incorrect"
            )

    def est_admin(self):
        return self.utilisateur_connecte == "admin"

    def ajouter_utilisateur(self, nom_utilisateur, mot_de_passe):
        if not self.est_admin():
            return "Seul le compte admin peut ajouter un usager."
        return self.modele.ajouter_utilisateur(nom_utilisateur, mot_de_passe)

    def usagers_supprimables(self):
        return self.modele.usagers_supprimables() if self.est_admin() else []

    def supprimer_utilisateur(self, nom):
        if not self.est_admin():
            return "Seul le compte admin peut supprimer un usager."
        return self.modele.supprimer_utilisateur(nom)

    def deconnecter(self):
        self.utilisateur_connecte = ""
        self.vue.retour_connexion()

    def demarrer(self):
        self.vue.mainloop()

    def rechercher(self):
        elements = self.modele.rechercher_emprunteurs(self.vue.lire_recherche())
        self.vue.maj_liste(elements)

    def rechercher_emprunts(self):
        lignes = self.modele.rechercher_emprunts(self.vue.lire_recherche_emprunts())
        self.vue.maj_emprunts(lignes)

    def rechercher_inventaire(self):
        elements = self.modele.rechercher_equipements(self.vue.lire_recherche_inventaire())
        self.vue.maj_inventaire(elements)

    def ajouter_emprunteur(self, matricule, nom, prenom, statut):
        erreur = self.modele.ajouter_emprunteur_csv(
            matricule.strip(), nom.strip(), prenom.strip(), statut
        )
        if erreur is None:
            self.rechercher()
        return erreur

    def supprimer_emprunteur(self, matricule):
        erreur = self.modele.supprimer_emprunteur(matricule)
        if erreur is None:
            self.rechercher()
        return erreur

    def information(self, matricule):
        return self.modele.information(matricule)

    def equipements_pour_pret(self):
        return [
            (e.code, e.info, self.modele.motif_indisponibilite(e))
            for e in self.modele.rechercher_equipements()
        ]

    def sortir_equipement(self, matricule, code):
        succes = self.modele.sortir_equipement(matricule, code, self.utilisateur_connecte)
        if succes:
            self.rechercher_inventaire()
        return succes

    def retourner_equipement(self, matricule, code):
        succes = self.modele.retourner_equipement(matricule, code)
        if succes:
            self.rechercher_emprunts()
            self.rechercher_inventaire()
        return succes

    def equipement_indisponible(self, code):
        return self.modele.equipement_indisponible(code)

    def information_emprunt(self, code):
        return self.modele.information_emprunt(code)

    def trouver_equipement(self, code):
        return self.modele.trouver_equipement(code)

    def ajouter_equipement(self, code, nom, etat):
        erreur = self.modele.ajouter_equipement(code, nom, etat)
        if erreur is None:
            self.rechercher_inventaire()
        return erreur

    def modifier_equipement(self, code, nom, etat):
        erreur = self.modele.modifier_equipement(code, nom, etat)
        if erreur is None:
            self.rechercher_inventaire()
        return erreur

    def supprimer_equipement(self, code):
        erreur = self.modele.supprimer_equipement(code)
        if erreur is None:
            self.rechercher_inventaire()
        return erreur


if __name__ == "__main__":
    app = Controleur()
    app.demarrer()
