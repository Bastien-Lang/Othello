"""Lancement des deux comparaisons depuis le menu principal."""

import csv
from unittest.mock import patch

from main import main


def test_comparisons_can_run_in_the_same_session(tmp_path):
    existing = tmp_path / "Mes Mesures.csv"
    existing.write_text("à conserver", encoding="utf-8")
    destination = tmp_path / "Autres Mesures.csv"
    answers = [
        "2", "0", "1 3", "4", "", str(existing), str(destination),
        "3", "", "3", "0,5", "1", "12", "",
        "0",
    ]
    with (
        patch("builtins.input", side_effect=answers),
        patch("benchmark.compare_algorithms", return_value=[{"noeuds": 42}]) as algorithms,
        patch("benchmark.compare_strategies", return_value=[{"vainqueur": "nul"}]) as strategies,
    ):
        main()

    algorithms.assert_called_once_with([1, 3], "mixte", 42)
    strategies.assert_called_once_with("alphabeta", 3, 0.5, 1, 12)
    assert existing.read_text(encoding="utf-8") == "à conserver"
    with destination.open(encoding="utf-8-sig", newline="") as stream:
        assert list(csv.DictReader(stream)) == [{"noeuds": "42"}]
