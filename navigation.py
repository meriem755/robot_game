"""Logique du robot (sans pygame) : la grille, la recherche et la partie."""
import math
import random
import time


def limite_ms(n):
    """Limite du professeur : T(m) = 60 + m ln(m / 60)."""
    return 60 + n * math.log(n / 60)


class Carte:
    """Grille rangée dans UN bytearray : 1 octet par case (0 = libre, 1 = obstacle).
    Une bordure de murs évite de tester les sorties de grille."""

    def __init__(self, n, densite=0.20):
        self.n = n
        self.w = n + 2
        self.cases = bytearray([1]) * (self.w * self.w)
        for l in range(n):
            debut = self.indice(l, 0)
            self.cases[debut:debut + n] = bytes(random.random() < densite for _ in range(n))
        self.pas = (-self.w, self.w, -1, 1)        # haut, bas, gauche, droite

    def indice(self, l, c):
        return (l + 1) * self.w + c + 1

    def position(self, i):
        l, c = divmod(i, self.w)
        return l - 1, c - 1

    def distance(self, a, b):
        """Distance de Manhattan."""
        al, ac = divmod(a, self.w)
        bl, bc = divmod(b, self.w)
        return abs(al - bl) + abs(ac - bc)

    # ---------- 1. trajet direct ----------
    def trajet_en_l(self, a, b):
        """Essaie les 2 trajets en L. S'il y en a un libre, il est forcément optimal."""
        w = self.w
        al, ac = divmod(a, w)
        bl, bc = divmod(b, w)
        for coin in (bl * w + ac, al * w + bc):
            chemin = [a]
            for fin in (coin, b):
                debut = chemin[-1]
                if fin == debut:
                    continue
                pas = w if abs(fin - debut) >= w else 1
                if fin < debut:
                    pas = -pas
                segment = range(debut + pas, fin + pas, pas)
                if any(self.cases[i] for i in segment):
                    break
                chemin.extend(segment)
            else:
                return chemin
        return []

    # ---------- 2. réparation locale ----------
    def reparer(self, chemin, i, portee=8):
        """Contourne chemin[i] SANS allonger le chemin. Un obstacle en plus ne peut
        pas raccourcir le plus court chemin : à longueur égale, il reste optimal."""
        for k in range(1, portee + 1):
            a, b = max(0, i - k), min(len(chemin) - 1, i + k)
            if self.distance(chemin[a], chemin[b]) != b - a:
                break
            detour = self.trajet_en_l(chemin[a], chemin[b])
            if detour:
                return chemin[:a] + detour + chemin[b + 1:]
        return []

    # ---------- 3. impossibilité évidente ----------
    def zone_fermee(self, source, cible, maximum=200):
        """Petite exploration : True si source est enfermée loin de cible."""
        vues, pile = {source}, [source]
        while pile and len(vues) < maximum:
            u = pile.pop()
            for p in self.pas:
                v = u + p
                if not self.cases[v] and v not in vues:
                    vues.add(v)
                    pile.append(v)
        return not pile and cible not in vues

    # ---------- 4. cas général ----------
    def a_etoile_2_piles(self, depart, but):
        """A* sans tas ni tableau des coûts.
        Sur une grille, f = coût + Manhattan reste égal ou augmente de 2 :
        deux piles suffisent (ajout et retrait en O(1)). La première fois qu'une
        case sort d'une pile, son coût est minimal : 1 octet suffit pour noter
        par quelle direction on y est arrivé."""
        cases, pas, w = self.cases, self.pas, self.w
        parent = bytearray(len(cases))      # 0 = pas vue, 1 à 4 = direction
        parent[depart] = 5
        bl, bc = divmod(but, w)
        maintenant, apres = [], []
        courant, explorees = depart, 1
        while courant != but:
            l, c = divmod(courant, w)
            rapproche = (l > bl, l < bl, c > bc, c < bc)
            for d in range(4):
                v = courant + pas[d]
                if not cases[v] and not parent[v]:
                    (maintenant if rapproche[d] else apres).append(v * 4 + d)
            while True:                     # prochaine case pas encore vue
                if not maintenant:
                    if not apres:
                        return [], explorees
                    maintenant, apres = apres, maintenant
                code = maintenant.pop()
                courant = code >> 2
                if not parent[courant]:
                    break
            parent[courant] = (code & 3) + 1
            explorees += 1
        chemin = [but]
        while chemin[-1] != depart:
            chemin.append(chemin[-1] - pas[parent[chemin[-1]] - 1])
        chemin.reverse()
        return chemin, explorees

    # ---------- sélection dynamique ----------
    def chercher(self, depart, but):
        chemin = self.trajet_en_l(depart, but)
        if chemin:
            return chemin, "direct", 0
        if self.zone_fermee(but, depart) or self.zone_fermee(depart, but):
            return [], "enfermé", 0
        chemin, explorees = self.a_etoile_2_piles(depart, but)
        return chemin, "A* 2 piles" if chemin else "aucun chemin", explorees


class Partie:
    MAX_MOBILES = 30

    def __init__(self, n, ancien_but=None):
        while True:       # on recommence tant que le but est refusé
            self.carte = Carte(n)
            self.robot = self.carte.indice(1, 1)
            self.but = self.carte.indice(random.randrange(n), random.randrange(n))
            if self.but == ancien_but or self.carte.distance(self.robot, self.but) < n // 2:
                continue
            self.carte.cases[self.robot] = self.carte.cases[self.but] = 0
            self.total_ms, self.calculs, self.chemin = 0.0, 0, []
            self.calculer()
            if self.chemin:
                break
        self.mobiles = []

    @property
    def arrive(self):
        return self.robot == self.but

    def calculer(self, coupure=None):
        """coupure = position dans le chemin de la case qui vient d'être bouchée."""
        debut = time.perf_counter()
        chemin = [] if coupure is None else self.carte.reparer(self.chemin, coupure)
        if chemin:
            self.chemin, self.methode, self.explorees = chemin, "réparation", 0
        else:
            self.chemin, self.methode, self.explorees = self.carte.chercher(self.robot, self.but)
        self.temps_ms = (time.perf_counter() - debut) * 1000
        self.total_ms += self.temps_ms
        self.calculs += 1

    def basculer(self, case):
        """Ajoute ou retire un obstacle ; recalcule seulement si c'est utile."""
        if case in (self.robot, self.but):
            return
        self.carte.cases[case] ^= 1
        if self.carte.cases[case]:
            self.mobiles.append(case)
            if case in self.chemin:                       # chemin coupé
                self.calculer(self.chemin.index(case))
        else:
            if case in self.mobiles:
                self.mobiles.remove(case)
            d = self.carte.distance
            # un chemin plus court peut-il passer par la case libérée ?
            if not self.chemin or d(self.robot, case) + d(case, self.but) < len(self.chemin) - 1:
                self.calculer()

    def obstacle_aleatoire(self):
        cibles = self.chemin[3:-1]     # pas juste devant le robot
        if cibles and len(self.mobiles) < self.MAX_MOBILES and random.random() < 0.5:
            self.basculer(random.choice(cibles))
        elif self.mobiles:
            self.basculer(random.choice(self.mobiles))

    def avancer(self):
        if len(self.chemin) > 1:
            self.chemin.pop(0)              # chemin[0] = position du robot
            self.robot = self.chemin[0]