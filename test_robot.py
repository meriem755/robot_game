"""Preuve : chemins optimaux, temps sous la limite, mémoire.  python test_robot.py
Le parcours en largeur (BFS) ne sert ici que d'arbitre pour la longueur optimale."""
import random
import time
import tracemalloc
from collections import deque

from navigation import Carte, Partie, limite_ms


def longueur_optimale(carte, a, b):
    dist, file = {a: 0}, deque([a])
    while file:
        u = file.popleft()
        if u == b:
            return dist[u]
        for p in carte.pas:
            v = u + p
            if not carte.cases[v] and v not in dist:
                dist[v] = dist[u] + 1
                file.append(v)
    return -1


def verifier(jeu):
    c, chemin = jeu.carte, jeu.chemin
    assert len(chemin) - 1 == longueur_optimale(c, jeu.robot, jeu.but), jeu.methode
    if chemin:
        assert chemin[0] == jeu.robot and chemin[-1] == jeu.but
        assert all(c.distance(x, y) == 1 and not c.cases[y] for x, y in zip(chemin, chemin[1:]))


def test_optimalite(parties=100):
    """Obstacles toutes les 100 ms, robot toutes les 150 ms, comme dans le jeu."""
    controles, arrivees, methodes = 0, 0, {}
    for _ in range(parties):
        jeu = Partie(60)
        for t in range(50, 120_000, 50):
            if t % 100 == 0:
                jeu.obstacle_aleatoire()
                if random.random() < 0.05:        # clics de l'utilisateur
                    jeu.basculer(jeu.carte.indice(random.randrange(60), random.randrange(60)))
                verifier(jeu)
                controles += 1
                methodes[jeu.methode] = methodes.get(jeu.methode, 0) + 1
            if t % 150 == 0:
                jeu.avancer()
            if jeu.arrive:
                arrivees += 1
                break
    print(f"Optimalité : {controles} contrôles, 0 erreur ; arrivées {arrivees}/{parties}")
    print("Méthode du dernier calcul :", methodes)


def test_temps():
    """Coin à coin ; 1 essai sur 10 a un mur qui coupe la grille (pire cas)."""
    for n, essais in ((60, 200), (200, 50), (500, 20), (1000, 10)):
        temps = []
        for essai in range(essais):
            carte = Carte(n)
            a, b = carte.indice(1, 1), carte.indice(n - 2, n - 2)
            if essai % 10 == 0:
                m = carte.indice(n // 2, 0)
                carte.cases[m:m + n] = bytes([1]) * n
            carte.cases[a] = carte.cases[b] = 0
            t = time.perf_counter()
            carte.chercher(a, b)
            temps.append((time.perf_counter() - t) * 1000)
        print(f"{n:5} x {n:<5} moyenne {sum(temps) / essais:7.1f} ms | "
              f"maximum {max(temps):7.1f} ms | limite {limite_ms(n):5.0f} ms")


def test_memoire():
    for n in (60, 500, 1000):
        carte = Carte(n, densite=0)
        a, b = carte.indice(0, 0), carte.indice(n - 1, n - 1)
        tracemalloc.start()
        carte.a_etoile_2_piles(a, b)
        pic = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        carte = Carte(n)
        carte.cases[a] = carte.cases[b] = 0
        tracemalloc.start()
        carte.a_etoile_2_piles(a, b)
        pic = max(pic, tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
        print(f"{n:5} x {n:<5} grille {len(carte.cases) / 1024:6.0f} Ko | "
              f"pic pendant A* {pic / 1024:6.0f} Ko")


if __name__ == "__main__":
    random.seed(1)
    test_optimalite()
    test_temps()
    test_memoire()