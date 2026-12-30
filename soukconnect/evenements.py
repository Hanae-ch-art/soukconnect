"""Bus d'événements minimal (Observer) : publier sans connaître les abonnés."""

from collections.abc import Callable
from typing import Any

Abonne = Callable[[Any], None]


class Evenements:
    """Registre d'abonnés par nom d'événement."""

    def __init__(self) -> None:
        self._abonnes: dict[str, list[Abonne]] = {}

    def abonner(self, nom: str, fonction: Abonne) -> None:
        self._abonnes.setdefault(nom, []).append(fonction)

    def publier(self, nom: str, donnee: Any = None) -> None:
        for fonction in self._abonnes.get(nom, []):
            fonction(donnee)
