"""Tests du client."""

import pytest

from soukconnect.client import Client


def test_client_email_en_minuscules() -> None:
    client = Client("Youssef Alaoui", "Youssef@Example.ma", "Casablanca")
    assert client.email == "youssef@example.ma"
    assert client.nom == "Youssef Alaoui"
    assert client.ville == "Casablanca"
    assert client.est_pro() is False


@pytest.mark.parametrize("email", ["youssef", "youssef@", "@example.ma", "y ou@ex.ma"])
def test_emails_invalides(email: str) -> None:
    with pytest.raises(ValueError):
        Client("Youssef Alaoui", email, "Casablanca")


def test_egalite_insensible_a_la_casse() -> None:
    assert Client("Y. A.", "y@ex.ma", "Rabat") == Client("Youssef", "Y@EX.MA", "Fès")
    assert hash(Client("Y. A.", "y@ex.ma", "Rabat")) == hash(Client("Youssef", "Y@EX.MA", "Fès"))
