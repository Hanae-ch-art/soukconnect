"""La pile (LIFO), adossée à une liste : tout se fait à la fin, en O(1)."""


class PileVide(Exception):
    """On a demandé le sommet d'une pile vide."""


class Pile[T]:
    """Une pile générique : dernier entré, premier sorti."""

    def __init__(self) -> None:
        self._elements: list[T] = []

    def empiler(self, element: T) -> None:
        self._elements.append(element)

    def depiler(self) -> T:
        if self.est_vide():
            raise PileVide("On a demandé le sommet d'une pile vide.")
        return self._elements.pop()

    def sommet(self) -> T:
        if self.est_vide():
            raise PileVide("On a demandé le sommet d'une pile vide.")
        return self._elements[-1]

    def est_vide(self) -> bool:
        return not self._elements

    def vider(self) -> None:
        self._elements.clear()

    def __len__(self) -> int:
        return len(self._elements)
