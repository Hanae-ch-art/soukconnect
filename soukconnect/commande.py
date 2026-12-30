"""La commande et son cycle de vie.

La commande interroge produits, moyen de paiement et remise sans
connaître leur classe : aucun isinstance, que du polymorphisme.
- tout ou rien : si une ligne ne peut pas être réservée, les
  réservations déjà faites sont défaites ;
- prix figé : chaque ligne copie le prix au moment de la commande ;
- table de transitions : un seul endroit décrit le cycle de vie.
"""

import itertools
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from soukconnect.client import Client
from soukconnect.exceptions import PanierVide, StockInsuffisant, TransitionInterdite
from soukconnect.livraison import LivraisonStandard, PolitiqueLivraison
from soukconnect.paiement import MoyenPaiement, RecuPaiement
from soukconnect.panier import Panier
from soukconnect.produit import Produit
from soukconnect.remise import PolitiqueRemise, SansRemise


class StatutCommande(Enum):
    EN_ATTENTE = "en attente de paiement"
    PAYEE = "payée"
    EXPEDIEE = "expédiée"
    LIVREE = "livrée"
    ANNULEE = "annulée"


TRANSITIONS: dict[StatutCommande, set[StatutCommande]] = {
    StatutCommande.EN_ATTENTE: {StatutCommande.PAYEE, StatutCommande.ANNULEE},
    StatutCommande.PAYEE: {StatutCommande.EXPEDIEE, StatutCommande.ANNULEE},
    StatutCommande.EXPEDIEE: {StatutCommande.LIVREE},
    StatutCommande.LIVREE: set(),
    StatutCommande.ANNULEE: set(),
}


@dataclass(frozen=True)
class LigneCommande:
    """Une ligne de commande, au prix figé à la commande."""

    produit: Produit
    prix_unitaire: Decimal
    quantite: int

    def sous_total(self) -> Decimal:
        return self.prix_unitaire * self.quantite


class Commande:
    """Une commande créée à partir d'un panier."""

    _numeros = itertools.count(1001)

    def __init__(
        self,
        client: Client,
        lignes: list[LigneCommande],
        remise: PolitiqueRemise | None = None,
        livraison: PolitiqueLivraison | None = None,
    ) -> None:
        if not lignes:
            raise PanierVide("Une commande doit contenir au moins une ligne")
        self._numero = f"SC-{next(Commande._numeros)}"
        self._client = client
        self._lignes = tuple(lignes)
        self._remise = remise or SansRemise()
        self._livraison = livraison or LivraisonStandard()
        self._recu: RecuPaiement | None = None
        self._statut = StatutCommande.EN_ATTENTE
        self._historique = [StatutCommande.EN_ATTENTE]

    @classmethod
    def depuis_panier(
        cls,
        panier: Panier,
        remise: PolitiqueRemise | None = None,
        livraison: PolitiqueLivraison | None = None,
    ) -> "Commande":
        """Crée la commande, réserve le stock (tout ou rien) et vide le panier."""
        if panier.est_vide():
            raise PanierVide("Le panier est vide")
        reservees: list[tuple[Produit, int]] = []
        try:
            for ligne in panier.lignes:
                ligne.produit.reserver(ligne.quantite)
                reservees.append((ligne.produit, ligne.quantite))
        except StockInsuffisant:
            for produit, quantite in reservees:
                produit.liberer(quantite)
            raise
        lignes = [
            LigneCommande(ligne.produit, ligne.produit.prix, ligne.quantite)
            for ligne in panier.lignes
        ]
        commande = cls(panier.client, lignes, remise, livraison)
        panier.vider()
        return commande

    @property
    def numero(self) -> str:
        return self._numero

    @property
    def client(self) -> Client:
        return self._client

    @property
    def lignes(self) -> tuple[LigneCommande, ...]:
        return self._lignes

    @property
    def statut(self) -> StatutCommande:
        return self._statut

    @property
    def historique(self) -> tuple[StatutCommande, ...]:
        return tuple(self._historique)

    @property
    def recu(self) -> RecuPaiement | None:
        return self._recu

    def sous_total(self) -> Decimal:
        """Sous-total après remise."""
        brut = sum((ligne.sous_total() for ligne in self._lignes), Decimal("0"))
        return self._remise.appliquer(brut)

    def poids_kg(self) -> Decimal:
        return sum(
            (ligne.produit.poids_kg * ligne.quantite for ligne in self._lignes),
            Decimal("0"),
        )

    def frais_livraison(self) -> Decimal:
        return self._livraison.frais(self)

    def total(self) -> Decimal:
        return self.sous_total() + self.frais_livraison()

    def delai_livraison_jours(self) -> int:
        return max(ligne.produit.delai_livraison_jours() for ligne in self._lignes)

    def _verifier_transition(self, nouveau: StatutCommande) -> None:
        if nouveau not in TRANSITIONS[self._statut]:
            raise TransitionInterdite(
                f"{self._numero} : impossible de passer de "
                f"« {self._statut.value} » à « {nouveau.value} »"
            )

    def _changer_statut(self, nouveau: StatutCommande) -> None:
        self._verifier_transition(nouveau)
        self._statut = nouveau
        self._historique.append(nouveau)

    def payer(self, moyen: MoyenPaiement) -> RecuPaiement:
        """Paie avec le moyen donné ; un refus laisse la commande en attente."""
        self._verifier_transition(StatutCommande.PAYEE)
        recu = moyen.payer(self.total())
        self._recu = recu
        self._changer_statut(StatutCommande.PAYEE)
        return recu

    def expedier(self) -> None:
        self._changer_statut(StatutCommande.EXPEDIEE)

    def livrer(self) -> None:
        self._changer_statut(StatutCommande.LIVREE)

    def annuler(self) -> None:
        self._changer_statut(StatutCommande.ANNULEE)
        for ligne in self._lignes:
            ligne.produit.liberer(ligne.quantite)

    def __repr__(self) -> str:
        return f"Commande({self._numero}, statut={self._statut.value!r}, total={self.total()})"
