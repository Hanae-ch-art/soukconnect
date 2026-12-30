"""Évalue l'assistant sur le jeu donnees/eval_assistant.json."""

import json
from pathlib import Path

from soukconnect.assistant import AssistantClient, evaluer

RACINE = Path(__file__).resolve().parent.parent


def main() -> None:
    assistant = AssistantClient.depuis_dossier(RACINE / "donnees" / "faq")
    cas = json.loads((RACINE / "donnees" / "eval_assistant.json").read_text(encoding="utf-8"))
    for entree in cas:
        sources = [
            f"{p.source} › {p.titre}" for p, _ in assistant.rechercher(entree["question"], 3)
        ]
        if sources and sources[0] == entree["source"]:
            marque = "1er"
        elif entree["source"] in sources:
            marque = "top3"
        else:
            marque = "RATÉ"
        print(f"[{marque}] {entree['question']} -> {sources[:1]}")
    scores = evaluer(assistant, cas)
    print(f"hit@1 = {scores['hit@1']:.0%}  hit@3 = {scores['hit@3']:.0%}  ({len(cas)} cas)")


if __name__ == "__main__":
    main()
