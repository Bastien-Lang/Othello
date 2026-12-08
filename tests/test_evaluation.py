"""Formules des stratégies et intégration dans les trois moteurs."""

import pytest

from board import Board
from constants import BLACK, EMPTY, WHITE
from evaluation import STRATEGIES, evaluate, mixed, mobility, positional
from player import AI_ENGINES


def test_scores_and_sign_on_a_known_position():
    board = Board()
    board.grid.fill(EMPTY)
    board.grid[0, 0], board.grid[0, 1] = BLACK, WHITE
    assert evaluate(board, BLACK) == 0
    assert positional(board, BLACK) == 120
    assert mobility(board, BLACK) == 6
    for strategy in STRATEGIES.values():
        assert strategy(board, WHITE) == -strategy(board, BLACK)


@pytest.mark.parametrize("occupied, expected", [
    (27, positional), (28, mobility), (51, mobility), (52, evaluate),
])
def test_mixed_switches_at_phase_boundaries(occupied, expected):
    board = Board()
    board.grid.fill(EMPTY)
    board.grid.flat[:occupied] = BLACK
    board.grid[0, 1] = WHITE
    assert mixed(board, BLACK) == expected(board, BLACK)


@pytest.mark.parametrize("strategy", STRATEGIES)
def test_all_engines_use_the_selected_heuristic(strategy):
    board = Board()
    board.apply_move((2, 4), WHITE)
    values = {}
    for move in board.get_legal_moves(BLACK):
        child = board.copy()
        child.apply_move(move, BLACK)
        values[move] = STRATEGIES[strategy](child, BLACK)
    for engine in AI_ENGINES.values():
        result = engine(strategy=strategy).search(board, BLACK, 1)
        assert result.move == max(values, key=values.get)
        assert result.score == max(values.values())


@pytest.mark.parametrize("engine", AI_ENGINES.values())
def test_terminal_scoring_uses_real_piece_count(engine):
    board = Board()
    board.grid.fill(BLACK)
    for row, col in ((0, 0), (0, 7), (7, 0), (7, 7)):
        board.grid[row, col] = WHITE
    board.grid[0, 3] = WHITE
    board.grid[0, 2] = EMPTY
    assert board.get_legal_moves(BLACK) == [(0, 2)]
    result = engine(strategy="positionnel").search(board, BLACK, 1)
    assert result.move == (0, 2)
    assert result.score == float("inf")
    board.apply_move(result.move, BLACK)
    assert positional(board, BLACK) < 0
