"""Tests d'intégration de l'API /api/v1, un par code HTTP."""

import pytest
from fastapi.testclient import TestClient

from soukconnect.api import creer_app
from soukconnect.donnees_demo import creer_etat_demo

CARTE = "4111 1111 1111 1111"


@pytest.fixture
def client() -> TestClient:
    return TestClient(creer_app(creer_etat_demo()))


def panier_avec(client: TestClient, lignes: list[tuple[str, int]]) -> str:
    panier_id = client.post("/api/v1/paniers", json={}).json()["id"]
    for sku, quantite in lignes:
        client.post(f"/api/v1/paniers/{panier_id}/lignes", json={"sku": sku, "quantite": quantite})
    return panier_id


def test_liste_produits(client: TestClient) -> None:
    reponse = client.get("/api/v1/produits")
    assert reponse.status_code == 200
    assert len(reponse.json()) == 12


def test_fourchette_de_prix(client: TestClient) -> None:
    reponse = client.get("/api/v1/produits", params={"prixMin": 10000, "prixMax": 30000})
    assert [p["sku"] for p in reponse.json()] == [
        "ARG-260",
        "ARG-250",
        "ATL-01",
        "CUI-07",
        "POT-12",
        "ARG-500",
    ]


def test_categorie_et_texte(client: TestClient) -> None:
    reponse = client.get("/api/v1/produits", params={"categorie": "Argan", "q": "cosmetique"})
    assert [p["sku"] for p in reponse.json()] == ["ARG-250", "ARG-500"]


def test_detail_produit(client: TestClient) -> None:
    produit = client.get("/api/v1/produits/ARG-250").json()
    assert produit["prix"] == 14990
    assert produit["stock"] == 40
    assert produit["categorie"] == "Huiles"
    assert produit["cooperative"] == "Coopérative Argan Mogador"
    assert produit["delai_livraison_jours"] == 3


def test_404_produit_inconnu(client: TestClient) -> None:
    reponse = client.get("/api/v1/produits/XXX-99")
    assert reponse.status_code == 404
    assert "XXX-99" in reponse.json()["detail"]


def test_categories(client: TestClient) -> None:
    arbre = client.get("/api/v1/categories").json()
    assert arbre["nombre_produits"] == 12
    assert arbre["enfants"][0]["nom"] == "Terroir"


def test_panier_creation_et_ajout(client: TestClient) -> None:
    reponse = client.post("/api/v1/paniers", json={})
    assert reponse.status_code == 201
    panier_id = reponse.json()["id"]
    panier = client.post(
        f"/api/v1/paniers/{panier_id}/lignes", json={"sku": "ARG-250", "quantite": 2}
    ).json()
    assert panier["sous_total"] == 29980


def test_422_quantite_zero(client: TestClient) -> None:
    panier_id = client.post("/api/v1/paniers", json={}).json()["id"]
    reponse = client.post(
        f"/api/v1/paniers/{panier_id}/lignes", json={"sku": "ARG-250", "quantite": 0}
    )
    assert reponse.status_code == 422


def test_409_stock_insuffisant(client: TestClient) -> None:
    panier_id = client.post("/api/v1/paniers", json={}).json()["id"]
    reponse = client.post(
        f"/api/v1/paniers/{panier_id}/lignes", json={"sku": "TAP-01", "quantite": 4}
    )
    assert reponse.status_code == 409


def test_retirer_ligne_puis_404(client: TestClient) -> None:
    panier_id = panier_avec(client, [("ARG-250", 1)])
    panier = client.delete(f"/api/v1/paniers/{panier_id}/lignes/ARG-250").json()
    assert panier["nombre_articles"] == 0
    assert client.delete(f"/api/v1/paniers/{panier_id}/lignes/ARG-250").status_code == 404


def test_404_panier_inconnu(client: TestClient) -> None:
    assert client.get("/api/v1/paniers/inconnu").status_code == 404


def test_201_commande_carte(client: TestClient) -> None:
    panier_id = panier_avec(client, [("ARG-250", 2), ("POT-12", 1)])
    reponse = client.post(
        "/api/v1/commandes",
        json={"panier_id": panier_id, "moyen": "carte", "numero_carte": CARTE},
    )
    assert reponse.status_code == 201
    commande = reponse.json()
    assert commande["statut"] == "payée"
    assert commande["total"] == 51980
    assert commande["reference_paiement"].startswith("TX-")
    assert client.get("/api/v1/produits/ARG-250").json()["stock"] == 38


def test_400_panier_vide(client: TestClient) -> None:
    panier_id = client.post("/api/v1/paniers", json={}).json()["id"]
    reponse = client.post(
        "/api/v1/commandes",
        json={"panier_id": panier_id, "moyen": "carte", "numero_carte": CARTE},
    )
    assert reponse.status_code == 400


def test_400_carte_invalide(client: TestClient) -> None:
    panier_id = panier_avec(client, [("ARG-250", 1)])
    reponse = client.post(
        "/api/v1/commandes",
        json={"panier_id": panier_id, "moyen": "carte", "numero_carte": "1234"},
    )
    assert reponse.status_code == 400


def test_402_paiement_refuse_panier_restitue(client: TestClient) -> None:
    panier_id = panier_avec(client, [("TAP-01", 3)])
    reponse = client.post("/api/v1/commandes", json={"panier_id": panier_id, "moyen": "livraison"})
    assert reponse.status_code == 402
    assert client.get(f"/api/v1/paniers/{panier_id}").json()["nombre_articles"] == 3
    assert client.get("/api/v1/produits/TAP-01").json()["stock"] == 3


def test_204_annuler_puis_409_apres_expedition(client: TestClient) -> None:
    panier_id = panier_avec(client, [("ARG-250", 1)])
    numero = client.post(
        "/api/v1/commandes",
        json={"panier_id": panier_id, "moyen": "carte", "numero_carte": CARTE},
    ).json()["numero"]
    assert client.delete(f"/api/v1/commandes/{numero}").status_code == 204

    panier_id = panier_avec(client, [("ARG-250", 1)])
    numero = client.post(
        "/api/v1/commandes",
        json={"panier_id": panier_id, "moyen": "carte", "numero_carte": CARTE},
    ).json()["numero"]
    expedition = client.post(f"/api/v1/commandes/{numero}/expedition")
    assert expedition.status_code == 200
    assert expedition.json()["statut"] == "expédiée"
    assert client.delete(f"/api/v1/commandes/{numero}").status_code == 409


def test_403_commande_d_un_autre_client(client: TestClient) -> None:
    panier_id = panier_avec(client, [("ARG-250", 1)])
    numero = client.post(
        "/api/v1/commandes",
        json={"panier_id": panier_id, "moyen": "carte", "numero_carte": CARTE},
    ).json()["numero"]
    reponse = client.get(
        f"/api/v1/commandes/{numero}", headers={"X-Client-Email": "pirate@example.ma"}
    )
    assert reponse.status_code == 403


def test_alerte_stock_declenchee() -> None:
    etat = creer_etat_demo()
    client = TestClient(creer_app(etat))
    panier_id = panier_avec(client, [("ARG-500", 2)])
    client.post(
        "/api/v1/commandes",
        json={"panier_id": panier_id, "moyen": "carte", "numero_carte": CARTE},
    )
    assert [(a.sku, a.stock_restant) for a in etat.alertes.alertes] == [("ARG-500", 4)]


def test_assistant_question_code_promo(client: TestClient) -> None:
    reponse = client.post(
        "/api/v1/assistant/questions", json={"question": "Comment utiliser un code promo ?"}
    )
    assert reponse.status_code == 200
    assert reponse.json()["sources"] == ["paiement.md › Codes promo"]


def test_interface_et_openapi(client: TestClient) -> None:
    assert "SoukConnect" in client.get("/").text
    assert "/api/v1/commandes" in client.get("/openapi.json").text
