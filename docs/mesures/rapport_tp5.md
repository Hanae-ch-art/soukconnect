# Rapport de mesures · TP5

Binôme : Hanae (pilote) · Date : 2026-12-30 · Machine : processeur 4 cœurs, mémoire 7 Go, Python 3.12

## 1. Prédictions (écrites AVANT de lancer le script, IA éteinte)

| Opération | Complexité prédite | Temps prédit pour n = 100 000 si n = 1 000 prend 1 unité |
|---|---|---|
| Filtre linéaire d'une fourchette de prix | O(n) | 100 unités |
| Recherche dans l'arbre binaire (prix aléatoires) | O(h + k), h ≈ log n | environ 1 à 2 unités |
| Liste triée + bisect | O(log n + k) | environ 1 à 2 unités |
| Construction de l'arbre avec des prix déjà triés | O(n²) : doubler n multiplie le temps par 4 | — |

## 2. Mesures

| n | h | linéaire (ms) | arbre (ms) | bisect (ms) |
|---|---|---|---|---|
| 1000 | 22 | 0.081 | 0.0029 | 0.0007 |
| 10000 | 31 | 0.831 | 0.0034 | 0.0009 |
| 100000 | 38 | 8.887 | 0.0031 | 0.0011 |

Construction d'un arbre dégénéré (prix déjà triés) :
n = 1 000 : 69,8 ms · n = 2 000 : 277,5 ms · n = 4 000 : 1 124,4 ms.

![Courbe temps = f(n)](courbe_tp5.png)

## 3. Interprétation

Le filtre linéaire suit la prédiction : quand n est multiplié par 10,
le temps par requête est multiplié par environ 10 (0,081 → 0,831 →
8,887 ms), soit environ 110 fois entre 1 000 et 100 000 produits,
proche des 100 unités prédites. C'est bien du O(n), et en log-log sa
courbe a une pente de 1.

L'arbre binaire et la liste triée + bisect restent quasi constants :
l'arbre passe de 0,0029 à 0,0031 ms et bisect de 0,0007 à 0,0011 ms
entre 1 000 et 100 000 produits, alors que la hauteur de l'arbre ne
grandit que de 22 à 38 niveaux. C'est conforme à O(h + k) et
O(log n + k) avec k ≈ 10 résultats : le coût est dominé par les
constantes (comparaisons de Decimal, appels de fonction), pas par n.
Bisect est environ 3 fois plus rapide que l'arbre, car la liste triée
est contiguë en mémoire et profite du cache, là où l'arbre suit des
pointeurs d'objet en objet.

La construction dégénérée confirme aussi la prédiction : doubler n
multiplie le temps par environ 4 (69,8 → 277,5 → 1 124,4 ms), c'est
du O(n²) quand les prix arrivent déjà triés.

Recommandation pour l'écran « produits entre 100 et 300 DH » : la
liste triée + bisect si le catalogue change rarement, l'arbre binaire
si les insertions sont fréquentes — à condition de l'équilibrer (ou
de le reconstruire depuis la liste triée), sinon un import de produits
déjà triés par prix le fait dégénérer en liste et tout redevient O(n).
