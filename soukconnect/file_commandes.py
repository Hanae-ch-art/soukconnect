"""Les files (FIFO) : chaînée à la main, puis la file des commandes.

On défile en tête, on enfile en queue, sans décaler : O(1) partout.
En production, collections.deque fait le travail ; la file métier
ajoute la règle : seules les commandes payées sont à préparer.
"""

from collections import deque
from collections.abc import Iterator

from soukconnect.commande import Commande, StatutCommande


class FileVide(Exception):
    """On a demandé la tête d'une file vide."""


class _Noeud[T]:
    __slots__ = ("suivant", "valeur")

    def __init__(self, valeur: T) -> None:
        self.valeur = valeur
        self.suivant: _Noeud[T] | None = None


class FileChainee[T]:
    """Une file chaînée : tête -> ... -> queue -> None."""

    def __init__(self) -> None:
        self._tete: _Noeud[T] | None = None
        self._queue: _Noeud[T] | None = None
        self._taille = 0

    def enfiler(self, valeur: T) -> None:
        noeud = _Noeud(valeur)
        if self._queue is None:
            self._tete = noeud
        else:
            self._queue.suivant = noeud
        self._queue = noeud
        self._taille += 1

    def defiler(self) -> T:
        if self._tete is None:
            raise FileVide("On a demandé la tête d'une file vide.")
        valeur = self._tete.valeur
        self._tete = self._tete.suivant
        if self._tete is None:
            self._queue = None
        self._taille -= 1
        return valeur

    def tete(self) -> T:
        if self._tete is None:
            raise FileVide("On a demandé la tête d'une file vide.")
        return self._tete.valeur

    def est_vide(self) -> bool:
        return self._tete is None

    def __len__(self) -> int:
        return self._taille

    def __iter__(self) -> Iterator[T]:
        noeud = self._tete
        while noeud is not None:
            yield noeud.valeur
            noeud = noeud.suivant


class FileCommandes:
    """Les commandes payées, à préparer dans l'ordre d'arrivée."""

    def __init__(self) -> None:
        self._file: deque[Commande] = deque()

    def ajouter(self, commande: Commande) -> None:
        if commande.statut is not StatutCommande.PAYEE:
            raise ValueError("Seules les commandes payées entrent dans la file")
        self._file.append(commande)

    def prochaine(self) -> Commande:
        if not self._file:
            raise FileVide("Aucune commande à préparer.")
        return self._file.popleft()

    def consulter(self) -> Commande | None:
        return self._file[0] if self._file else None

    def position(self, numero: str) -> int:
        for rang, commande in enumerate(self._file, start=1):
            if commande.numero == numero:
                return rang
        raise KeyError(numero)

    def __len__(self) -> int:
        return len(self._file)
