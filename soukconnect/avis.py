"""US-31 : avis clients, réservés aux clients livrés du produit."""

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

from soukconnect.client import Client
from soukconnect.commande import Commande, StatutCommande
from soukconnect.exceptions import ErreurSoukConnect
from soukconnect.produit import Produit


class AvisRefuse(ErreurSoukConnect):
    """L'avis ne peut pas être publié."""


@dataclass
class Avis:
    client: Client
    produit: Produit
    note: int
    commentaire: str
    signalements: set[str] = field(default_factory=set)

    @property
    def masque(self) -> bool:
        return len(self.signalements) >= 3


class ServiceAvis:
    """Publie, signale et agrège les avis."""

    def __init__(self) -> None:
        self._avis: list[Avis] = []

    def publier(
        self,
        client: Client,
        produit: Produit,
        note: int,
        commentaire: str,
        commandes: list[Commande],
    ) -> Avis:
        recu = any(
            c.client.email == client.email
            and c.statut is StatutCommande.LIVREE
            and any(ligne.produit.sku == produit.sku for ligne in c.lignes)
            for c in commandes
        )
        if not recu:
            raise AvisRefuse("Seul un client qui a reçu ce produit peut le noter")
        if not 1 <= note <= 5:
            raise AvisRefuse("La note doit être entre 1 et 5")
        if len(commentaire) > 500:
            raise AvisRefuse("Le commentaire ne peut pas dépasser 500 caractères")
        if any(a.client.email == client.email and a.produit.sku == produit.sku for a in self._avis):
            raise AvisRefuse("Un seul avis par client et par produit")
        avis = Avis(client, produit, note, commentaire)
        self._avis.append(avis)
        return avis

    def signaler(self, avis: Avis, client: Client) -> None:
        avis.signalements.add(client.email)

    def avis_visibles(self, produit: Produit) -> list[Avis]:
        return [a for a in self._avis if a.produit.sku == produit.sku and not a.masque]

    def note_moyenne(self, produit: Produit) -> Decimal | None:
        visibles = self.avis_visibles(produit)
        if not visibles:
            return None
        moyenne = Decimal(sum(a.note for a in visibles)) / len(visibles)
        return moyenne.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
