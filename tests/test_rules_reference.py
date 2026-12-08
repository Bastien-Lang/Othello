"""Exactitude des règles : nombres de positions connus et implémentation de référence."""
import random

import pytest

from board import Board
from constants import WHITE, opponent

# Nombre de positions atteignables depuis le départ standard d'Othello (perft).
PERFT = {1: 4, 2: 12, 3: 56, 4: 244, 5: 1396, 6: 8200, 7: 55092}


def perft(board, color, depth):
    """Compte les positions atteignables en depth demi-coups, passes comprises."""
    if depth == 0:
        return 1
    moves = board.get_legal_moves(color)
    if not moves:
        if not board.has_legal_move(opponent(color)):
            return 1
        return perft(board, opponent(color), depth - 1)
    total = 0
    for move in moves:
        child = board.copy()
        child.apply_move(move, color)
        total += perft(child, opponent(color), depth - 1)
    return total


@pytest.mark.parametrize('depth', sorted(PERFT))
def test_perft(depth):
    """Vérifie les coups légaux et les captures sur toutes les positions du début."""
    assert perft(Board(), WHITE, depth) == PERFT[depth]


def reference_flips(grid, row, col, color):
    """Captures calculées par une implémentation indépendante de Board."""
    if grid[row][col] != 0:
        return set()
    flips = set()
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == dc == 0:
                continue
            line = []
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8 and grid[r][c] == -color:
                line.append((r, c))
                r, c = r + dr, c + dc
            if line and 0 <= r < 8 and 0 <= c < 8 and grid[r][c] == color:
                flips.update(line)
    return flips


def test_same_moves_and_captures_as_reference():
    """Compare Board à la référence à chaque tour de 300 parties aléatoires."""
    rng = random.Random(1)
    for _ in range(300):
        board, color = Board(), WHITE
        while not board.is_game_over():
            grid = board.grid.tolist()
            expected = [(r, c) for r in range(8) for c in range(8)
                        if reference_flips(grid, r, c, color)]
            legal = board.get_legal_moves(color)
            assert legal == expected
            if legal:
                move = rng.choice(legal)
                assert set(board.apply_move(move, color)) == reference_flips(grid, *move, color)
            color = opponent(color)
