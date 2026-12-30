"""Façade commandes : passer, expédier, annuler, sans règle dans l'API."""

from soukconnect.commande import Commande
from soukconnect.depots import DepotCommandes
from soukconnect.evenements import Evenements
from soukconnect.exceptions import PaiementRefuse
from soukconnect.paiement import MoyenPaiement
from soukconnect.panier import Panier


class ServiceCommande:
    def __init__(self, commandes: DepotCommandes, evenements: Evenements) -> None:
        self._commandes = commandes
        self._evenements = evenements

    def passer_commande(self, panier: Panier, moyen: MoyenPaiement) -> Commande:
        lignes = list(panier.lignes)
        commande = Commande.depuis_panier(panier)
        try:
            commande.payer(moyen)
        except PaiementRefuse:
            commande.annuler()
            for ligne in lignes:
                panier.ajouter(ligne.produit, ligne.quantite)
            raise
        self._commandes.ajouter(commande)
        self._evenements.publier("commande_payee", commande)
        return commande

    def expedier(self, numero: str) -> Commande:
        commande = self._commandes.obtenir(numero)
        commande.expedier()
        return commande

    def annuler(self, numero: str) -> Commande:
        commande = self._commandes.obtenir(numero)
        commande.annuler()
        return commande
