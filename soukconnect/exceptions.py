"""Exceptions métier de SoukConnect."""


class ErreurSoukConnect(Exception):
    """Racine de toutes les erreurs métier de SoukConnect."""


class StockInsuffisant(ErreurSoukConnect):
    """Le stock disponible ne couvre pas la quantité demandée."""

    def __init__(self, sku: str, demande: int, disponible: int) -> None:
        self.sku = sku
        self.demande = demande
        self.disponible = disponible
        super().__init__(
            f"Stock insuffisant pour {sku} : {demande} demandé(s), {disponible} disponible(s)"
        )


class QuantiteInvalide(ErreurSoukConnect):
    """Une quantité doit être un entier strictement positif."""


class PanierVide(ErreurSoukConnect):
    """On ne peut pas commander un panier vide."""


class TransitionInterdite(ErreurSoukConnect):
    """Le statut actuel de la commande n'autorise pas cette action."""


class PaiementRefuse(ErreurSoukConnect):
    """Le moyen de paiement a refusé le débit."""


class CodePromoInvalide(ErreurSoukConnect):
    """Le code promo ne peut pas s'appliquer : expiré ou minimum non atteint."""
