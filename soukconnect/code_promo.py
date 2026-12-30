"""Les codes promo : un pourcentage de remise, avec expiration possible."""

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from soukconnect.exceptions import CodePromoInvalide
from soukconnect.outils import arrondir

MOTIF_CODE = re.compile(r"^[A-Z0-9]{4,20}$")


@dataclass(frozen=True)
class CodePromo:
    """Un code promo : pourcentage entre 1 et 50, expiration et minimum."""

    code: str
    pourcentage: int
    expire_le: date | None = None
    montant_minimum: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        code = self.code.strip().upper()
        object.__setattr__(self, "code", code)
        if not MOTIF_CODE.match(code):
            raise ValueError(
                "Code promo invalide : 4 à 20 caractères, lettres majuscules et chiffres seulement"
            )
        if not 1 <= self.pourcentage <= 50:
            raise ValueError("Le pourcentage doit être entre 1 et 50")

    def remise(self, sous_total: Decimal, aujourd_hui: date) -> Decimal:
        """Montant de la remise, ou CodePromoInvalide si inapplicable."""
        if self.expire_le is not None and aujourd_hui > self.expire_le:
            raise CodePromoInvalide(f"Le code {self.code} est expiré")
        if sous_total < self.montant_minimum:
            raise CodePromoInvalide(
                f"Le code {self.code} exige un montant minimum de {self.montant_minimum} DH"
            )
        return arrondir(sous_total * self.pourcentage / 100)


class RemiseCodePromo:
    """Adaptateur vers le contrat PolitiqueRemise du TP3."""

    def __init__(self, code_promo: CodePromo, aujourd_hui: date) -> None:
        self._code_promo = code_promo
        self._aujourd_hui = aujourd_hui

    def appliquer(self, montant: Decimal) -> Decimal:
        return montant - self._code_promo.remise(montant, self._aujourd_hui)
