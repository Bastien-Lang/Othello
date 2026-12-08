"""Menu console pour les parties et les comparaisons du TP."""

from math import isfinite
from pathlib import Path

import benchmark
from constants import BLACK, WHITE
from game import Game
from player import HumanPlayer, AIPlayer, RandomPlayer, Player
from view import ConsoleView


ALGORITHM_OPTIONS = {
    "2": ("minimax", "MinMax"),
    "3": ("alphabeta", "Alpha-bêta"),
    "5": ("negamax", "NegaMax"),
}
STRATEGY_OPTIONS = {
    "1": ("absolu", "Absolu"),
    "2": ("positionnel", "Positionnel"),
    "3": ("mobilite", "Mobilité"),
    "4": ("mixte", "Mixte"),
}


def read_input(prompt: str) -> str:
    """Lire une réponse en conservant la casse des chemins de fichiers."""
    answer = input(prompt).strip()
    if answer.lower() in ("q", "quit", "quitter"):
        raise KeyboardInterrupt
    return answer


def read_choice(view: ConsoleView, options: dict[str, str], default: str = "") -> str:
    view.show_message("\n".join(f"{key}. {label}" for key, label in options.items()))
    prompt = f"Votre choix [{default}] : " if default else "Votre choix : "
    while True:
        choice = read_input(prompt) or default
        if choice in options:
            return choice
        view.show_message(f"Choisissez parmi {', '.join(options)}.")


def read_integer(view: ConsoleView, label: str, default: int, *, positive: bool = True) -> int:
    while True:
        try:
            number = int(read_input(f"{label} [{default}] : ") or default)
            if not positive or number >= 1:
                return number
        except ValueError:
            pass
        requirement = " supérieur ou égal à 1" if positive else ""
        view.show_message(f"Entrez un entier{requirement}.")


def read_time_limit(view: ConsoleView, default: int) -> float | None:
    while True:
        try:
            answer = read_input(f"Temps par coup en secondes, 0 sans limite [{default}] : ")
            seconds = float(answer.replace(",", ".") or default)
            if isfinite(seconds) and seconds >= 0:
                return seconds or None
        except ValueError:
            pass
        view.show_message("Entrez un nombre fini positif ou nul.")


def choose_strategy(view: ConsoleView) -> tuple[str, str]:
    view.show_message("Évaluation")
    labels = {key: label for key, (_, label) in STRATEGY_OPTIONS.items()}
    return STRATEGY_OPTIONS[read_choice(view, labels, default="1")]


def choose_player(color: int, view: ConsoleView) -> Player:
    name = "Noir" if color == BLACK else "Blanc"
    view.show_message(f"\nJoueur {name}")
    choice = read_choice(view, {
        "1": "Humain",
        "2": ALGORITHM_OPTIONS["2"][1],
        "3": ALGORITHM_OPTIONS["3"][1],
        "4": "Aléatoire",
        "5": ALGORITHM_OPTIONS["5"][1],
    })
    if choice == "1":
        return HumanPlayer(color, view, name=f"{name} (Humain)")
    if choice == "4":
        return RandomPlayer(color, name=f"{name} (Aléatoire)")

    depth = read_integer(view, "Profondeur en demi-coups (2 = un coup et une réponse)", 2)
    time_limit = read_time_limit(view, 2)
    strategy, strategy_label = choose_strategy(view)
    algorithm, label = ALGORITHM_OPTIONS[choice]
    return AIPlayer(color, depth=depth, name=f"{name} ({label}, {strategy_label})",
                    time_limit=time_limit, algorithm=algorithm, strategy=strategy)


def play_game(view: ConsoleView) -> None:
    black = choose_player(BLACK, view)
    white = choose_player(WHITE, view)
    view.show_message(f"\n{black.name} contre {white.name}.")
    view.show_message("Les Blancs commencent. Les * indiquent les coups possibles.")
    Game(black, white, view).run()


def export_results(view: ConsoleView, rows: list[dict], example: str) -> None:
    while True:
        answer = read_input(f"Fichier CSV (ex. {example}, Entrée pour passer) : ")
        if not answer:
            return
        path = Path(answer)
        try:
            benchmark.write_csv(path, rows, overwrite=False)
        except FileExistsError:
            view.show_message("Ce fichier existe déjà. Choisissez un autre nom.")
        except OSError as error:
            view.show_message(f"Impossible d’écrire le CSV ({error}).")
        else:
            view.show_message(f"CSV enregistré dans {path}")
            return


def run_algorithm_comparison(view: ConsoleView) -> None:
    default = " ".join(map(str, benchmark.DEFAULT_DEPTHS))
    while True:
        answer = read_input(f"Profondeurs en demi-coups, séparées par des espaces [{default}] : ")
        try:
            depths = [int(value) for value in (answer or default).split()]
            if all(depth >= 1 for depth in depths):
                break
        except ValueError:
            pass
        view.show_message("Entrez des profondeurs entières supérieures ou égales à 1.")

    strategy, _ = choose_strategy(view)
    seed = read_integer(view, "Graine aléatoire", benchmark.DEFAULT_SEED, positive=False)
    rows = benchmark.compare_algorithms(depths, strategy, seed)
    export_results(view, rows, "algorithmes.csv")


def run_strategy_comparison(view: ConsoleView) -> None:
    algorithms = dict(zip(("1", "2", "3"), ALGORITHM_OPTIONS.values()))
    labels = {key: label for key, (_, label) in algorithms.items()}
    default = next(key for key, (name, _) in algorithms.items() if name == benchmark.DEFAULT_ALGORITHM)
    view.show_message("Algorithme commun aux quatre stratégies")
    algorithm, _ = algorithms[read_choice(view, labels, default=default)]
    depth = read_integer(view, "Profondeur en demi-coups", benchmark.DEFAULT_MATCH_DEPTH)
    time_limit = read_time_limit(view, 0)
    openings = read_integer(view, "Nombre d’ouvertures par paire", benchmark.DEFAULT_OPENINGS)
    seed = read_integer(view, "Graine aléatoire", benchmark.DEFAULT_SEED, positive=False)
    rows = benchmark.compare_strategies(algorithm, depth, time_limit, openings, seed)
    export_results(view, rows, "strategies.csv")


def main() -> None:
    view = ConsoleView()
    options = {
        "1": "Jouer une partie",
        "2": "Comparer les algorithmes",
        "3": "Comparer les stratégies",
        "0": "Quitter",
    }
    actions = {"1": play_game, "2": run_algorithm_comparison, "3": run_strategy_comparison}
    try:
        while True:
            view.show_message("\nOthello")
            choice = read_choice(view, options, default="1")
            if choice == "0":
                return
            try:
                actions[choice](view)
            except (KeyboardInterrupt, EOFError):
                activity = "Partie" if choice == "1" else "Comparaison"
                view.show_message(f"\n{activity} interrompue.")
                return
    except (KeyboardInterrupt, EOFError):
        return


if __name__ == "__main__":
    main()
