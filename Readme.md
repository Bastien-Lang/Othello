# Othello — TP Intelligence artificielle

Jeu en console avec humain, joueur aléatoire, MinMax, Alpha-bêta ou NegaMax.
Python 3.10 ou plus récent et NumPy sont requis.

## Installation et lancement

Depuis le dossier du projet :

```powershell
python -m pip install -r requirements.txt
python main.py
```

Pour utiliser un environnement isolé sous PowerShell (sans activation nécessaire) :

```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.12-64\python.exe" -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe main.py
```

Le menu principal permet de jouer une partie, de comparer les algorithmes ou
de comparer les stratégies. Après chaque activité, le menu s’affiche de nouveau.

Pour une partie, choisissez séparément le joueur noir puis le joueur blanc.

1. Humain
2. MinMax
3. Alpha-bêta
4. Aléatoire
5. NegaMax

Toutes les combinaisons sont possibles : humain contre IA avec la couleur de
votre choix, deux humains, deux algorithmes différents ou un algorithme contre
lui-même. Les parties entre IA sont automatiques, avec une mémoire propre à chaque IA.

Les Blancs commencent,
conformément au TP. Les cases `*` indiquent les coups autorisés. Saisissez une
coordonnée comme `d3`, puis Entrée. Tapez `q` ou Ctrl+C pour quitter.
Les passes sont automatiques ; le score et le gagnant s'affichent à la fin.

Pour chaque IA, le menu demande une profondeur en demi-coups (2 par défaut),
un budget par coup en secondes (2 par défaut, 0 pour désactiver la limite)
et une stratégie d'évaluation (absolue par défaut). Deux demi-coups
correspondent à un coup et une réponse, soit la profondeur 1 du TP.
Vous pouvez quitter le menu avec `q`.

## Stratégies d'évaluation

- **Absolue** calcule l'écart de pions.
- **Positionnelle** calcule l'écart des poids des cases occupées avec la
  deuxième matrice de la figure 66 du cours (p. 97).
- **Mobilité** calcule l'écart de coups légaux avec un bonus de 5 points par
  coin occupé.
- **Mixte** utilise l'évaluation positionnelle avant 24 coups joués, la mobilité
  ensuite et l'évaluation absolue dès qu'il reste 12 cases vides ou moins.

Chaque IA garde son cache pendant la partie. Les évaluations sont réutilisées
à la même profondeur, et les résultats terminaux à toute profondeur.
Alpha-bêta conserve uniquement des valeurs exactes dans son cache.

## Comparaisons

Depuis `main.py`, choisissez **2. Comparer les algorithmes** ou **3. Comparer
les stratégies**. Entrée accepte les réglages proposés. À la fin, saisissez
un nom de fichier pour exporter les résultats, ou appuyez sur Entrée pour
revenir au menu.

Les mêmes comparaisons sont disponibles en ligne de commande.

```powershell
python benchmark.py algorithmes --depths 2 4 --strategy absolu --csv algorithmes.csv
python benchmark.py strategies --algorithm alphabeta --depth 2 --openings 2 --csv strategies.csv
```

Le premier mode compare les trois algorithmes sur les mêmes positions de début,
milieu et fin de partie à profondeur fixe. Chaque mesure utilise un moteur neuf.
Le nombre de nœuds correspond aux appels récursifs, accès au cache compris.
Le temps mesure la recherche d'un coup.

Le second mode joue chaque paire de stratégies avec les deux attributions de
couleurs à partir des mêmes ouvertures aléatoires de quatre coups. Il affiche
les victoires et les nuls. Le CSV contient aussi les scores finaux et les
mesures de recherche par joueur. Utilisez `--seed` pour changer les positions
de manière reproductible et `--time-limit` pour définir le budget par coup du tournoi.
Les mesures de temps varient selon la machine et sa charge.

Sous Windows, si `python` pointe sur le Python de WAPT, sélectionnez votre
interpréteur Python 3.10+ dans l'IDE. Sur cette machine, vous pouvez aussi lancer :

```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.12-64\python.exe" main.py
```

## Tests

Les tests couvrent les règles, les parties, le menu, les algorithmes, les
stratégies d'évaluation, les délais et la mémoire. Installez les dépendances de
test avec `python -m pip install -r requirements-dev.txt`, puis lancez Pytest.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Fichiers

- `main.py` : menu principal, configuration des joueurs et lancement des comparaisons.
- `board.py`, `constants.py` : plateau et règles.
- `game.py` : tours, passes, résultat et sauvegarde de l'historique (texte pour `.txt`, JSON sinon).
- `player.py`, `view.py` : joueurs et interface console.
- `minmax.py` : moteur MinMax utilisé par l'IA.
- `alphabeta.py` : moteur avec élagage alpha-bêta, délai et mémoire des valeurs exactes.
- `negamax.py` : moteur NegaMax.
- `evaluation.py` : les quatre stratégies d'évaluation.
- `benchmark.py` : comparaison des algorithmes et tournoi de stratégies.
- `tests/` : tests du jeu et des moteurs de recherche.
- `pytest.ini` : découverte des tests et imports depuis la racine du projet.
- `requirements.txt`, `requirements-dev.txt` : dépendances du jeu et des tests.
