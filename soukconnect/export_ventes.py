"""US-35 : export des ventes d'une coopérative (Template Method)."""

from abc import ABC, abstractmethod
from decimal import Decimal

from soukconnect.commande import Commande, LigneCommande, StatutCommande

STATUTS_VENDUS = {StatutCommande.PAYEE, StatutCommande.EXPEDIEE, StatutCommande.LIVREE}


class ExportVentes(ABC):
    """exporter() enchaîne selectionner (commune) puis formater (abstraite)."""

    def exporter(self, commandes: list[Commande], cooperative: str) -> str:
        return self.formater(self.selectionner(commandes, cooperative))

    def selectionner(
        self, commandes: list[Commande], cooperative: str
    ) -> list[tuple[Commande, LigneCommande]]:
        return [
            (commande, ligne)
            for commande in commandes
            if commande.statut in STATUTS_VENDUS
            for ligne in commande.lignes
            if ligne.produit.cooperative is not None
            and ligne.produit.cooperative.nom == cooperative
        ]

    @abstractmethod
    def formater(self, lignes: list[tuple[Commande, LigneCommande]]) -> str:
        raise NotImplementedError


class ExportCSV(ExportVentes):
    def formater(self, lignes: list[tuple[Commande, LigneCommande]]) -> str:
        sortie = ["commande;sku;quantite;montant"]
        for commande, ligne in lignes:
            sortie.append(
                f"{commande.numero};{ligne.produit.sku};{ligne.quantite};{ligne.sous_total():.2f}"
            )
        return "\n".join(sortie)


class ExportTexte(ExportVentes):
    def formater(self, lignes: list[tuple[Commande, LigneCommande]]) -> str:
        total = sum((ligne.sous_total() for _, ligne in lignes), Decimal("0"))
        return f"{len(lignes)} ligne(s) vendue(s), total {total:.2f} DH"
