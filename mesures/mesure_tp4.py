"""Mesures du TP4 : recherche linéaire contre index, pop(0) contre popleft.

Lançable depuis la racine du dépôt : python -m mesures.mesure_tp4
"""

from collections import deque
from decimal import Decimal

from mesures.outils_mesure import mediane_ms, sku_numero
from soukconnect.catalogue import Catalogue
from soukconnect.produit import ProduitEnStock

TAILLES = [1_000, 10_000, 100_000]


def construire_catalogue(n: int) -> Catalogue:
    catalogue = Catalogue()
    for i in range(n):
        catalogue.ajouter(ProduitEnStock(sku_numero(i), f"Article {i}", Decimal("10"), 1))
    return catalogue


def vider_liste(n: int) -> None:
    liste = list(range(n))
    while liste:
        liste.pop(0)


def vider_deque(n: int) -> None:
    file = deque(range(n))
    while file:
        file.popleft()


def main() -> None:
    print("| n | linéaire (ms) | index (ms) | pop(0) (ms) | popleft (ms) |")
    print("|---|---|---|---|---|")
    for n in TAILLES:
        catalogue = construire_catalogue(n)
        dernier = sku_numero(n - 1)
        lineaire = mediane_ms(catalogue.rechercher_lineaire, dernier, nombre=20)
        index = mediane_ms(catalogue.trouver, dernier, nombre=20)
        pop0 = mediane_ms(vider_liste, n)
        popleft = mediane_ms(vider_deque, n)
        print(f"| {n} | {lineaire:.3f} | {index:.4f} | {pop0:.1f} | {popleft:.1f} |")


if __name__ == "__main__":
    main()
