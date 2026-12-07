from Modele import Modele
from Vue import Vue



class Controleur:

    ETATS_PERMIS = Modele.ETATS_PERMIS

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
    


    def ajouter_equipement(self, code, nom, etat):
        if etat not in self.ETATS_PERMIS:
            return "État invalide"
        erreur = self.ajouter_equipement_csv(code.strip(), nom.strip(), etat)
        if erreur is None:
            self.rechercher_inventaire()
        return erreur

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
        self.rechercher_inventaire()
        return None

    def supprimer_equipement(self, code):
        equipement = self.trouver_equipement(code)
        if equipement is None:
            return "Cet équipement n'existe pas"
        if self.equipement_en_pret(code):
            return "Impossible de supprimer un équipement en prêt"

        self.equipements.remove(equipement)
        self.sauvegarder_equipements()
        self.rechercher_inventaire()
        return None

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
