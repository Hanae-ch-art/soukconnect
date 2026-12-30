"""Test de la démonstration."""

import pytest

from soukconnect import demo


def test_demo(capsys: pytest.CaptureFixture[str]) -> None:
    demo.main()
    sortie = capsys.readouterr().out
    assert "payée" in sortie
    assert "Total     : 423,80 DH" in sortie
