# Prédictions · TP4 (IA éteinte)

| Besoin de SoukConnect | Structure choisie | Opération dominante | Complexité prédite |
|---|---|---|---|
| Annuler la dernière modification du panier | Pile (LIFO) | Dépiler le sommet | O(1) |
| Préparer les commandes dans l'ordre d'arrivée | File (FIFO) | Défiler en tête | O(1) |
| Retrouver un produit par sa référence (SKU) | Table de hachage (dict) | Accès par clé | O(1) moyen |
| Retirer le premier élément d'une liste Python (list.pop(0)) | — | Décalage de tous les éléments | O(n) |

Prédiction : si la recherche linéaire prend 1 unité pour 1 000 produits,
elle prendra 100 unités pour 100 000.

## Mesures

| n | linéaire (ms) | index (ms) | pop(0) (ms) | popleft (ms) |
|---|---|---|---|---|
| 1000 | 0.044 | 0.0001 | 0.1 | 0.0 |
| 10000 | 0.454 | 0.0001 | 6.6 | 0.3 |
| 100000 | 5.058 | 0.0001 | 639.2 | 3.3 |

## Interprétation

- Recherche linéaire : quand n est multiplié par 10, le temps est
  multiplié par environ 10 (0,044 → 0,454 → 5,058 ms) : c'est du O(n),
  conforme à la prédiction. Pour 100 000 produits, on est bien à
  environ 100 fois le temps de 1 000.
- Index par SKU : le temps reste constant quel que soit n, c'est du
  O(1) moyen, conforme à la prédiction.
- Vider avec `pop(0)` : quand n est multiplié par 10, le temps est
  multiplié par environ 100 (6,6 → 639,2 ms) : chaque `pop(0)` coûte
  O(n) à cause du décalage, et on le répète n fois, donc O(n²) au total.
- Vider avec `popleft()` : le temps est multiplié par environ 10 quand
  n est multiplié par 10 : chaque retrait coûte O(1), donc O(n) au total.

Pourquoi vider une liste avec `pop(0)` est-il si lent alors qu'un seul
`pop(0)` paraît instantané ? Parce qu'un seul `pop(0)` sur une grande
liste décale déjà tous les éléments restants d'une case : sur 100 000
éléments, c'est 99 999 déplacements. Répété pour vider la liste, on
arrive à environ n²/2 déplacements, soit près de 5 milliards pour
100 000 éléments. La `deque`, elle, retire en tête sans rien décaler.
