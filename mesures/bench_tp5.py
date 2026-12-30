"""Mesures du TP5 : filtre linéaire, arbre binaire, liste triée + bisect.

Lançable depuis la racine du dépôt : python -m mesures.bench_tp5
Écrit docs/mesures/resultats_tp5.csv et docs/mesures/courbe_tp5.png.
"""

import argparse
import bisect
import csv
import random
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from mesures.outils_mesure import mediane_ms, sku_numero  # noqa: E402
from soukconnect.arbre_prix import ArbrePrix, filtrer_lineaire  # noqa: E402
from soukconnect.produit import ProduitEnStock  # noqa: E402

DOSSIER_RESULTATS = Path("docs/mesures")
NB_REQUETES = 20
RESULTATS_ATTENDUS = 10


def generer_produits(n: int, hasard: random.Random) -> list[ProduitEnStock]:
    return [
        ProduitEnStock(
            sku_numero(i),
            f"Article {i}",
            Decimal(hasard.randint(1000, 90000)) / 100,
            1,
        )
        for i in range(n)
    ]


def generer_fourchettes(n: int, hasard: random.Random) -> list[tuple[Decimal, Decimal]]:
    largeur = Decimal("890") * RESULTATS_ATTENDUS / n
    fourchettes = []
    for _ in range(NB_REQUETES):
        bas = Decimal(hasard.randint(1000, 80000)) / 100
        fourchettes.append((bas, bas + largeur))
    return fourchettes


def construire_arbre(produits: list[ProduitEnStock]) -> ArbrePrix:
    arbre = ArbrePrix()
    for produit in produits:
        arbre.inserer(produit)
    return arbre


def requetes_lineaires(
    produits: list[ProduitEnStock], fourchettes: list[tuple[Decimal, Decimal]]
) -> None:
    for bas, haut in fourchettes:
        filtrer_lineaire(produits, bas, haut)


def requetes_arbre(arbre: ArbrePrix, fourchettes: list[tuple[Decimal, Decimal]]) -> None:
    for bas, haut in fourchettes:
        arbre.rechercher_intervalle(bas, haut)


def requetes_dichotomie(
    tries: list[ProduitEnStock],
    prix_tries: list[Decimal],
    fourchettes: list[tuple[Decimal, Decimal]],
) -> None:
    for bas, haut in fourchettes:
        debut = bisect.bisect_left(prix_tries, bas)
        fin = bisect.bisect_right(prix_tries, haut)
        _ = tries[debut:fin]


def mesurer_taille(n: int) -> dict[str, float]:
    hasard = random.Random(42)
    produits = generer_produits(n, hasard)
    fourchettes = generer_fourchettes(n, hasard)
    arbre = construire_arbre(produits)
    tries = sorted(produits, key=lambda p: p.prix)
    prix_tries = [p.prix for p in tries]
    return {
        "n": n,
        "hauteur_arbre": arbre.hauteur(),
        "construction_arbre_ms": mediane_ms(construire_arbre, produits),
        "lineaire_ms": mediane_ms(requetes_lineaires, produits, fourchettes) / NB_REQUETES,
        "arbre_ms": mediane_ms(requetes_arbre, arbre, fourchettes) / NB_REQUETES,
        "dichotomie_ms": mediane_ms(requetes_dichotomie, tries, prix_tries, fourchettes)
        / NB_REQUETES,
    }


def mesurer_arbre_degenere() -> list[tuple[int, float]]:
    resultats = []
    for n in [1_000, 2_000, 4_000]:
        produits = [
            ProduitEnStock(sku_numero(i), f"Article {i}", Decimal(i + 10), 1) for i in range(n)
        ]
        resultats.append((n, mediane_ms(construire_arbre, produits)))
    return resultats


def tracer(resultats: list[dict[str, float]]) -> None:
    tailles = [r["n"] for r in resultats]
    plt.figure(figsize=(7, 4.5))
    plt.plot(
        tailles, [r["lineaire_ms"] for r in resultats], marker="o", label="Filtre linéaire O(n)"
    )
    plt.plot(
        tailles, [r["arbre_ms"] for r in resultats], marker="s", label="Arbre binaire O(h + k)"
    )
    plt.plot(
        tailles,
        [r["dichotomie_ms"] for r in resultats],
        marker="^",
        label="Liste triée + bisect O(log n + k)",
    )
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("n (produits)")
    plt.ylabel("Temps par requête (ms)")
    plt.title("Recherche par fourchette de prix")
    plt.legend()
    plt.grid(True, which="both", alpha=0.3)
    plt.tight_layout()
    plt.savefig(DOSSIER_RESULTATS / "courbe_tp5.png", dpi=150)


def main() -> None:
    analyseur = argparse.ArgumentParser()
    analyseur.add_argument("--grand", action="store_true")
    arguments = analyseur.parse_args()
    tailles = [1_000, 10_000, 100_000]
    if arguments.grand:
        tailles.append(1_000_000)
    resultats = [mesurer_taille(n) for n in tailles]
    print("| n | h | linéaire (ms) | arbre (ms) | bisect (ms) |")
    print("|---|---|---|---|---|")
    for r in resultats:
        print(
            f"| {int(r['n'])} | {int(r['hauteur_arbre'])} | {r['lineaire_ms']:.3f} "
            f"| {r['arbre_ms']:.4f} | {r['dichotomie_ms']:.4f} |"
        )
    print("\nConstruction d'un arbre dégénéré (prix déjà triés) :")
    for n, temps in mesurer_arbre_degenere():
        print(f"n = {n} : {temps:.1f} ms")
    DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)
    with open(DOSSIER_RESULTATS / "resultats_tp5.csv", "w", newline="") as fichier:
        auteur = csv.DictWriter(fichier, fieldnames=list(resultats[0]))
        auteur.writeheader()
        auteur.writerows(resultats)
    tracer(resultats)


if __name__ == "__main__":
    main()
