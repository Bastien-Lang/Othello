"""Expériences reproductibles du TP, avec export CSV facultatif."""

from __future__ import annotations

import argparse
import csv
from itertools import combinations
from math import isfinite
from pathlib import Path
from random import Random
from statistics import mean

from board import Board
from constants import BLACK, EMPTY, FIRST_PLAYER, WHITE
from evaluation import STRATEGIES
from game import Game
from player import AI_ENGINES, AIPlayer
from view import ConsoleView


DEFAULT_DEPTHS = (2, 4)
DEFAULT_STRATEGY = "absolu"
DEFAULT_ALGORITHM = "alphabeta"
DEFAULT_MATCH_DEPTH = 2
DEFAULT_OPENINGS = 2
DEFAULT_SEED = 42


def random_positions(rng: Random) -> list[tuple[Board, int]]:
    """Positions avant chaque placement d'une partie aléatoire, passes exclues."""
    positions = []
    board = Board()
    color = FIRST_PLAYER
    while not board.is_game_over():
        moves = board.get_legal_moves(color)
        if moves:
            positions.append((board.copy(), color))
            board.apply_move(rng.choice(moves), color)
        color = -color
    return positions


def compare_algorithms(depths: list[int], strategy: str, seed: int) -> list[dict]:
    """Mesurer les algorithmes sur les mêmes positions et profondeurs."""
    positions = random_positions(Random(seed))
    samples = (("debut", 0), ("milieu", len(positions) // 2), ("fin", len(positions) * 4 // 5))
    rows = []
    for phase, played in samples:
        board, color = positions[played]
        for depth in depths:
            for name, engine in AI_ENGINES.items():
                result = engine(strategy=strategy).search(board.copy(), color, depth)
                stats = result.stats
                row = {
                    "seed": seed,
                    "phase": phase,
                    "coups_joues": played,
                    "trait": "blanc" if color == WHITE else "noir",
                    "algorithme": name,
                    "strategie": strategy,
                    "profondeur": depth,
                    "coup": ConsoleView.format_move(result.move),
                    "valeur": result.score,
                    "noeuds": stats.nodes,
                    "cache": stats.cache_hits,
                    "secondes": stats.elapsed_seconds,
                }
                rows.append(row)
                print(f"{phase:6}  profondeur {depth:2}  {name:10}  "
                      f"{stats.nodes:6} nœuds  {stats.elapsed_seconds:.4f} s  "
                      f"coup {row['coup']}  valeur {result.score:g}")
    return rows


def play_match(board: Board, color: int, black: AIPlayer, white: AIPlayer) -> dict:
    """Jouer depuis une ouverture et relever les mesures de chaque IA."""
    game = Game(black, white)
    game.board = board.copy()
    game.current_color = color
    players = {BLACK: black, WHITE: white}
    decisions = {BLACK: [], WHITE: []}
    while not game.is_over():
        turn = game.current_color
        game.play_turn()
        result = players[turn].last_result
        if game.history[-1].move is not None and result is not None:
            decisions[turn].append(result.stats)

    score = game.board.get_score()
    winner = game.board.get_winner()
    row = {"vainqueur": {BLACK: "noir", WHITE: "blanc", EMPTY: "nul"}[winner]}
    for side, color in (("noir", BLACK), ("blanc", WHITE)):
        stats = decisions[color]
        row.update({
            f"pions_{side}": score[color],
            f"noeuds_{side}": sum(item.nodes for item in stats),
            f"cache_{side}": sum(item.cache_hits for item in stats),
            f"secondes_{side}": sum(item.elapsed_seconds for item in stats),
            f"delais_atteints_{side}": sum(item.timed_out for item in stats),
            f"profondeur_moyenne_{side}": mean(item.completed_depth for item in stats) if stats else 0,
        })
    return row


def compare_strategies(algorithm: str, depth: int, time_limit: float | None,
                       openings: int, seed: int) -> list[dict]:
    """Rencontres aller-retour sur une série d'ouvertures communes."""
    rng = Random(seed)
    starts = []
    for _ in range(openings):
        positions = random_positions(rng)
        played = min(4, len(positions) - 1)
        board, color = positions[played]
        starts.append((board, color, played))

    rows = []
    for first, second in combinations(STRATEGIES, 2):
        wins = {first: 0, second: 0, "nul": 0}
        for index, (board, color, played) in enumerate(starts, start=1):
            for black, white in ((first, second), (second, first)):
                black_player = AIPlayer(BLACK, depth, time_limit=time_limit, algorithm=algorithm, strategy=black)
                white_player = AIPlayer(WHITE, depth, time_limit=time_limit, algorithm=algorithm, strategy=white)
                match = play_match(board, color, black_player, white_player)
                wins[{"noir": black, "blanc": white, "nul": "nul"}[match["vainqueur"]]] += 1
                rows.append({
                    "seed": seed,
                    "ouverture": index,
                    "coups_joues_ouverture": played,
                    "algorithme": algorithm,
                    "profondeur_max": depth,
                    "budget_secondes": time_limit,
                    "strategie_noir": black,
                    "strategie_blanc": white,
                    **match,
                })
        print(f"{first:11} contre {second:11}  {wins[first]}–{wins[second]}  "
              f"({wins['nul']} nul(s))")
    return rows


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("entier supérieur ou égal à 1 attendu")
    return number


def write_csv(path: Path, rows: list[dict], *, overwrite: bool = True) -> None:
    """Écrire les résultats avec le même format depuis les deux menus."""
    with path.open("w" if overwrite else "x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    algorithms = modes.add_parser("algorithmes", help="comparer MinMax, Alpha-bêta et NegaMax")
    algorithms.add_argument("--depths", type=positive_int, nargs="+", default=list(DEFAULT_DEPTHS),
                            help="profondeurs en demi-coups (par défaut : 2 4)")
    algorithms.add_argument("--strategy", choices=STRATEGIES, default=DEFAULT_STRATEGY)
    strategies = modes.add_parser("strategies", help="faire jouer les quatre évaluations entre elles")
    strategies.add_argument("--algorithm", choices=AI_ENGINES, default=DEFAULT_ALGORITHM)
    strategies.add_argument("--depth", type=positive_int, default=DEFAULT_MATCH_DEPTH, help="profondeur en demi-coups")
    strategies.add_argument("--openings", type=positive_int, default=DEFAULT_OPENINGS, help="nombre d'ouvertures par paire")
    strategies.add_argument("--time-limit", type=float, default=0, help="secondes par coup (0 = sans limite)")
    for mode in (algorithms, strategies):
        mode.add_argument("--seed", type=int, default=DEFAULT_SEED, help="graine des positions aléatoires")
        mode.add_argument("--csv", type=Path, help="fichier CSV à écrire")
    args = parser.parse_args()

    if args.mode == "algorithmes":
        rows = compare_algorithms(args.depths, args.strategy, args.seed)
    else:
        if not isfinite(args.time_limit) or args.time_limit < 0:
            strategies.error("--time-limit doit être un nombre fini positif ou nul")
        rows = compare_strategies(args.algorithm, args.depth, args.time_limit or None, args.openings, args.seed)

    if args.csv is not None:
        try:
            write_csv(args.csv, rows)
        except OSError as error:
            parser.exit(1, f"Impossible d’écrire le CSV ({error}).\n")
        print(f"CSV enregistré dans {args.csv}")


if __name__ == "__main__":
    main()
