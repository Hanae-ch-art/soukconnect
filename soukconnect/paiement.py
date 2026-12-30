"""Les moyens de paiement, polymorphes.

Commande ne connaît que le contrat MoyenPaiement : ajouter un moyen
ne demande aucune modification de Commande (ouvert/fermé).
La carte reçoit sa passerelle bancaire en paramètre (inversion des
dépendances), remplaçable par une fausse passerelle en test.
"""

import itertools
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from soukconnect.exceptions import PaiementRefuse


@dataclass(frozen=True)
class RecuPaiement:
    """La preuve d'un paiement ; encaisse=False si l'argent vient plus tard."""

    moyen: str
    montant: Decimal
    reference: str
    encaisse: bool


class MoyenPaiement(ABC):
    """Le contrat de tout moyen de paiement."""

    libelle = "Moyen de paiement"

    @abstractmethod
    def payer(self, montant: Decimal) -> RecuPaiement:
        """Débite le montant ou lève PaiementRefuse."""

    @staticmethod
    def _verifier_montant(montant: Decimal) -> None:
        if montant <= 0:
            raise ValueError("Le montant à payer doit être strictement positif")


class PasserelleBancaire(Protocol):
    """Ce que PaiementCarte attend de la banque."""

    def debiter(self, jeton: str, montant: Decimal) -> str: ...


class PasserelleSimulee:
    """Une fausse passerelle, pour les tests et la démo."""

    def __init__(self, plafond: Decimal = Decimal("20000")) -> None:
        self._plafond = plafond
        self._numeros = itertools.count(1)
        self.operations: list[tuple[str, Decimal]] = []

    def debiter(self, jeton: str, montant: Decimal) -> str:
        if montant > self._plafond:
            raise PaiementRefuse("Paiement refusé par la banque : plafond dépassé")
        self.operations.append((jeton, montant))
        return f"TX-{next(self._numeros):06d}"


def numero_carte_valide(numero: str) -> bool:
    """Vérifie un numéro de carte par l'algorithme de Luhn."""
    chiffres = numero.replace(" ", "")
    if not chiffres.isdigit() or not 13 <= len(chiffres) <= 19:
        return False
    total = 0
    for rang, caractere in enumerate(reversed(chiffres)):
        valeur = int(caractere)
        if rang % 2 == 1:
            valeur *= 2
            if valeur > 9:
                valeur -= 9
        total += valeur
    return total % 10 == 0


class PaiementCarte(MoyenPaiement):
    """Paiement par carte, via une passerelle bancaire injectée.

    Le numéro complet n'est jamais conservé : seulement les
    4 derniers chiffres et un jeton.
    """

    libelle = "Carte bancaire"

    def __init__(self, numero_carte: str, passerelle: PasserelleBancaire) -> None:
        if not numero_carte_valide(numero_carte):
            raise ValueError("Numéro de carte invalide")
        self._fin = numero_carte.replace(" ", "")[-4:]
        self._jeton = f"tok-{self._fin}"
        self._passerelle = passerelle

    def payer(self, montant: Decimal) -> RecuPaiement:
        self._verifier_montant(montant)
        reference = self._passerelle.debiter(self._jeton, montant)
        return RecuPaiement(self.libelle, montant, reference, encaisse=True)

    def __repr__(self) -> str:
        return f"PaiementCarte(****{self._fin})"


class PaiementVirement(MoyenPaiement):
    """Virement bancaire : l'argent arrive plus tard."""

    libelle = "Virement bancaire"
    _references = itertools.count(1)

    def payer(self, montant: Decimal) -> RecuPaiement:
        self._verifier_montant(montant)
        reference = f"VIR-{next(self._references):06d}"
        return RecuPaiement(self.libelle, montant, reference, encaisse=False)


class PaiementLivraison(MoyenPaiement):
    """Paiement en espèces à la livraison, sous un plafond."""

    libelle = "Paiement à la livraison"
    PLAFOND = Decimal("3000")

    def payer(self, montant: Decimal) -> RecuPaiement:
        self._verifier_montant(montant)
        if montant > self.PLAFOND:
            raise PaiementRefuse("Paiement à la livraison refusé au-delà de 3 000 DH")
        return RecuPaiement(self.libelle, montant, "À encaisser par le livreur", encaisse=False)


class PaiementMobile(MoyenPaiement):
    """Paiement mobile, ajouté sans toucher à Commande."""

    libelle = "Paiement mobile"
    _references = itertools.count(1)

    def __init__(self, telephone: str) -> None:
        numero = telephone.replace(" ", "")
        if not re.fullmatch(r"0[67][0-9]{8}", numero):
            raise ValueError("Numéro de mobile marocain attendu : 06… ou 07…")
        self._telephone = numero

    def payer(self, montant: Decimal) -> RecuPaiement:
        self._verifier_montant(montant)
        reference = f"MOB-{next(self._references):06d}"
        return RecuPaiement(self.libelle, montant, reference, encaisse=True)
