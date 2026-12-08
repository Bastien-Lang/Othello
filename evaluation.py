"""Évaluations des positions non terminales pour les trois moteurs."""

from functools import lru_cache

import numpy as np

from board import Board
from constants import BOARD_SIZE, EMPTY


# Figure 66 (illustration 2) du cours.
POSITION_WEIGHTS = np.array([
    [100, -20, 10,  5,  5, 10, -20, 100],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [ 10,  -2, -1, -1, -1, -1,  -2,  10],
    [  5,  -2, -1, -1, -1, -1,  -2,   5],
    [  5,  -2, -1, -1, -1, -1,  -2,   5],
    [ 10,  -2, -1, -1, -1, -1,  -2,  10],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [100, -20, 10,  5,  5, 10, -20, 100],
])
CORNER_BONUS = 5


def evaluate(board: Board, ai_color: int) -> int:
    """Évaluation absolue : différence du nombre de pions."""
    return board.count(ai_color) - board.count(-ai_color)


@lru_cache(maxsize=8)
def _position_weights(size: int) -> np.ndarray:
    """Adapter la matrice aux plateaux de test de taille différente."""
    if size == BOARD_SIZE:
        return POSITION_WEIGHTS
    indices = np.rint(np.linspace(0, BOARD_SIZE - 1, size)).astype(int)
    return POSITION_WEIGHTS[np.ix_(indices, indices)]


def positional(board: Board, color: int) -> int:
    """Différence des poids des cases occupées par les deux joueurs."""
    return color * int((board.grid * _position_weights(board.size)).sum())


def mobility(board: Board, color: int) -> int:
    """Différence du nombre de coups légaux avec un bonus pour les coins acquis."""
    move_difference = len(board.get_legal_moves(color)) - len(board.get_legal_moves(-color))
    last = board.size - 1
    corners = ((0, 0), (0, last), (last, 0), (last, last))
    corner_difference = color * sum(board.get(row, col) for row, col in corners)
    return move_difference + CORNER_BONUS * corner_difference


def mixed(board: Board, color: int) -> int:
    """Positionnelle à l'ouverture, mobilité au milieu, absolue en finale."""
    empty = board.count(EMPTY)
    max_moves = board.size ** 2 - 4
    played = max_moves - empty
    # Sur 8 × 8 : ouverture avant 24 coups joués, finale dès 12 cases vides.
    if empty * 5 <= max_moves:
        return evaluate(board, color)
    if played * 5 < max_moves * 2:
        return positional(board, color)
    return mobility(board, color)


STRATEGIES = {
    "absolu": evaluate,
    "positionnel": positional,
    "mobilite": mobility,
    "mixte": mixed,
}


def terminal_score(board: Board, color: int) -> float:
    """Valeur d'une partie terminée, indépendante de la stratégie."""
    winner = board.get_winner()
    return winner * color * float("inf") if winner != EMPTY else 0
