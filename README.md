# robot_game
# Navigation intelligente d'un robot (Thème 2, niveau 3)

Bounecer Meriem

Un robot suit le plus court chemin sur une grille, avec des obstacles qui
apparaissent et disparaissent.

## Installation

    pip install pygame

## Lancement

    python robot.py          # grille 60 x 60
    python robot.py 200      # grille 200 x 200

## Commandes

| Touche | Action |
|---|---|
| Clic | ajouter ou retirer un obstacle |
| Tab | vue globale |
| R | nouvelle partie |
| Flèches haut / bas | vitesse des obstacles |

## Tests (optimalité, temps, mémoire)

    python test_robot.py

## Fichiers

- `navigation.py` : grille, recherche de chemin, déroulement d'une partie
- `robot.py` : interface Pygame
- `graphismes.py` : dessins
- `test_robot.py` : tests
- `rapport_PA_Bounecer_Meriem.pdf` : rapport technique
