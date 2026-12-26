import math
import random
import pygame

# ==========================================
# AMBIANCE : Zelda x WALL-E
# Terre poussiéreuse, ferraille rouillée, une petite pousse verte
# ==========================================

FOND = (120, 85, 50)

SOL = [
    (208, 168, 108),
    (201, 161, 102),
    (214, 175, 116),
    (195, 156, 99),
]

OR = (40, 105, 120)           # chemin : bleu-vert fonce, discret
OMBRE_CHEMIN = (120, 80, 45)

# Les sprites sont dessinés une seule fois puis mis en cache
_cache = {}


# ==========================================
# CREATION DU TERRAIN (couleurs de base)
# ==========================================

def creer_terrain(lignes, colonnes):
    g = random.Random(12)
    return [[g.choice(SOL) for _ in range(colonnes)] for _ in range(lignes)]


# ==========================================
# SPRITES (dessinés en 32x32 puis redimensionnés)
# ==========================================

S = 32


def _surf():
    return pygame.Surface((S, S), pygame.SRCALPHA)


def _sprite_robot():
    s = _surf()
    pygame.draw.ellipse(s, (0, 0, 0, 80), (5, 26, 22, 5))

    # chenilles
    for x in (4, 20):
        pygame.draw.rect(s, (45, 40, 36), (x, 21, 9, 8), border_radius=3)
        pygame.draw.circle(s, (105, 95, 82), (x + 4, 25), 2)

    # bras
    pygame.draw.rect(s, (150, 112, 55), (2, 13, 4, 8), border_radius=2)
    pygame.draw.rect(s, (150, 112, 55), (26, 13, 4, 8), border_radius=2)

    # corps
    pygame.draw.rect(s, (170, 122, 36), (7, 12, 18, 11), border_radius=2)
    pygame.draw.rect(s, (222, 168, 52), (7, 12, 18, 8), border_radius=2)
    pygame.draw.rect(s, (85, 65, 38), (12, 15, 8, 4), border_radius=1)
    pygame.draw.rect(s, (120, 215, 120), (13, 16, 2, 2))

    # cou
    pygame.draw.rect(s, (85, 78, 68), (14, 9, 4, 4))

    # tête : deux yeux "jumelles"
    for cx in (12, 21):
        pygame.draw.rect(s, (125, 115, 98), (cx - 4, 2, 8, 8), border_radius=3)
        pygame.draw.circle(s, (25, 35, 40), (cx, 6), 3)
        pygame.draw.circle(s, (120, 230, 240), (cx, 6), 2)
        pygame.draw.circle(s, (255, 255, 255), (cx - 1, 5), 1)
    return s


def _sprite_cube(graine):
    """Cube de dechets compresse : sombre, contour net, dessus bleu-acier."""
    g = random.Random(graine)
    s = _surf()
    pygame.draw.ellipse(s, (60, 35, 15, 130), (1, 23, 30, 8))

    face = pygame.Surface((24, 18))
    face.fill((70, 64, 62))
    couleurs = [(185, 65, 38), (40, 105, 165), (225, 185, 50),
                (60, 60, 66), (210, 200, 180), (145, 48, 34)]
    y = 0
    while y < 18:
        h = g.randint(2, 4)
        x = 0
        while x < 24:
            w = g.randint(4, 9)
            pygame.draw.rect(face, g.choice(couleurs), (x, y, w, h))
            x += w
        pygame.draw.line(face, (35, 30, 28), (0, y), (23, y))
        y += h
    s.blit(face, (3, 9))

    dessus = [(3, 9), (7, 4), (30, 4), (27, 9)]
    cote = [(27, 9), (30, 4), (30, 22), (27, 27)]
    pygame.draw.polygon(s, (150, 168, 180), dessus)
    pygame.draw.polygon(s, (52, 58, 66), cote)
    contour = (28, 22, 18)
    pygame.draw.rect(s, contour, (3, 9, 24, 18), 1)
    pygame.draw.polygon(s, contour, dessus, 1)
    pygame.draw.polygon(s, contour, cote, 1)
    return s


def _sprite_pousse():
    s = _surf()
    pygame.draw.ellipse(s, (0, 0, 0, 80), (7, 26, 18, 5))
    # vieille botte / pot rouillé
    pygame.draw.polygon(s, (135, 70, 42), [(10, 21), (22, 21), (20, 29), (12, 29)])
    pygame.draw.rect(s, (170, 95, 55), (9, 19, 14, 3), border_radius=1)
    # tige + feuilles
    pygame.draw.line(s, (70, 150, 55), (16, 19), (16, 11), 2)
    pygame.draw.ellipse(s, (120, 225, 95), (6, 7, 10, 6))
    pygame.draw.ellipse(s, (150, 240, 110), (16, 4, 10, 6))
    pygame.draw.ellipse(s, (60, 130, 50), (6, 7, 10, 6), 1)
    pygame.draw.ellipse(s, (60, 130, 50), (16, 4, 10, 6), 1)
    return s


def _sprites(taille):
    if ("sprites", taille) not in _cache:
        def sc(x):
            return pygame.transform.scale(x, (taille, taille))
        _cache[("sprites", taille)] = {
            "robot": sc(_sprite_robot()),
            "pousse": sc(_sprite_pousse()),
            "cubes": [sc(_sprite_cube(i)) for i in range(6)],
        }
    return _cache[("sprites", taille)]


# ==========================================
# TERRAIN (dessiné une seule fois, puis mis en cache)
# ==========================================

def _construire_terrain(couleurs_sol, taille):
    lignes, colonnes = len(couleurs_sol), len(couleurs_sol[0])
    surf = pygame.Surface((colonnes * taille, lignes * taille))
    g = random.Random(7)

    for l in range(lignes):
        for c in range(colonnes):
            x, y = c * taille, l * taille
            pygame.draw.rect(surf, couleurs_sol[l][c], (x, y, taille, taille))

            # petits cailloux
            for _ in range(g.randint(0, 2)):
                px = x + g.randint(2, max(3, taille - 3))
                py = y + g.randint(2, max(3, taille - 3))
                pygame.draw.circle(surf, (168, 132, 88), (px, py), max(1, taille // 12))
                pygame.draw.circle(surf, (228, 198, 150), (px - 1, py - 1), max(1, taille // 20))

            # fissures
            if g.random() < 0.08:
                px, py = x + taille // 3, y + taille // 3
                pygame.draw.lines(surf, (165, 128, 84), False,
                                  [(px, py), (px + taille // 4, py + taille // 5),
                                   (px + taille // 3, py + taille // 2)])

            # taches de rouille
            if g.random() < 0.05:
                pygame.draw.circle(surf, (196, 118, 66),
                                   (x + taille // 2, y + taille // 2), max(2, taille // 5))

            # touffes d'herbe sèche / mousse
            if g.random() < 0.07:
                px, py = x + g.randint(3, taille - 4), y + taille - 4
                for dx in (-2, 0, 2):
                    pygame.draw.line(surf, (140, 158, 72), (px + dx, py),
                                     (px + dx, py - max(2, taille // 6)))
    return surf


def _vignette(largeur, hauteur):
    v = pygame.Surface((largeur, hauteur), pygame.SRCALPHA)
    pas = 14
    for i in range(pas):
        alpha = int(32 * (1 - i / pas) ** 2)
        pygame.draw.rect(v, (70, 35, 10, alpha),
                         (i * 6, i * 6, largeur - i * 12, hauteur - i * 12), 6)
    return v


def dessiner_terrain(ecran, couleurs_sol, taille):
    cle = ("terrain", id(couleurs_sol), taille)
    if cle not in _cache:
        _cache[cle] = _construire_terrain(couleurs_sol, taille)
    ecran.blit(_cache[cle], (0, 0))


def dessiner_grille(ecran, lignes, colonnes, taille):
    pass


# ==========================================
# CHEMIN : petites traces lumineuses
# ==========================================

def dessiner_chemin(ecran, chemin, indice_chemin, taille):
    if not chemin:
        return
    restantes = chemin[indice_chemin:]
    if len(restantes) < 2:
        return
    pts = [(c * taille + taille // 2, l * taille + taille // 2)
           for l, c in restantes]
    w = max(2, taille // 10)
    # tirets : chaque segment est dessine sur 60 % de sa longueur
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        xe = x1 + (x2 - x1) * 0.6
        ye = y1 + (y2 - y1) * 0.6
        pygame.draw.line(ecran, OR, (x1, y1), (xe, ye), w)


# ==========================================
# OBSTACLES, DESTINATION, ROBOT
# ==========================================

def dessiner_obstacles(ecran, grille, taille, zone=None):
    cubes = _sprites(taille)["cubes"]
    l0, l1, c0, c1 = zone if zone else (0, len(grille), 0, len(grille[0]))
    for l in range(l0, l1):
        for c in range(c0, c1):
            if grille[l][c] == 1:
                ecran.blit(cubes[(l * 7 + c * 3) % len(cubes)],
                           (c * taille, l * taille))


def dessiner_destination(ecran, ligne, colonne, taille):
    t = pygame.time.get_ticks() / 1000
    cx = colonne * taille + taille // 2
    cy = ligne * taille + taille // 2
    pulse = math.sin(t * 3)

    # grand halo vert qui pulse
    rayon = int(taille * (1.15 + 0.2 * pulse))
    halo = pygame.Surface((rayon * 2, rayon * 2), pygame.SRCALPHA)
    for k in range(5, 0, -1):
        pygame.draw.circle(halo, (170, 255, 110, 26 * (6 - k)),
                           (rayon, rayon), int(rayon * k / 5))
    pygame.draw.circle(halo, (255, 255, 200, 150), (rayon, rayon),
                       rayon - 1, max(1, taille // 15))
    ecran.blit(halo, (cx - rayon, cy - rayon))

    # pousse agrandie (1.5x) qui "respire"
    taille_p = int(taille * (1.5 + 0.06 * pulse))
    cle = ("pousse_grande", taille_p)
    if cle not in _cache:
        _cache[cle] = pygame.transform.scale(
            _sprite_pousse(), (taille_p, taille_p))
    ecran.blit(_cache[cle], (cx - taille_p // 2, cy - taille_p // 2 - taille // 8))


def dessiner_robot(ecran, ligne, colonne, taille):
    t = pygame.time.get_ticks() / 1000
    flottement = int(round(math.sin(t * 6) * max(1, taille // 20)))
    ecran.blit(_sprites(taille)["robot"],
               (colonne * taille, ligne * taille + flottement))


# ==========================================
# CAMERA + MINI-CARTE (pour les grandes grilles)
# ==========================================

def calculer_camera(robot_ligne, robot_colonne, lignes, colonnes,
                    vue_lignes, vue_colonnes):
    """Renvoie (cam_ligne, cam_colonne) : coin haut-gauche de la zone visible,
    centree sur le robot sans sortir de la carte."""
    cam_l = max(0, min(robot_ligne - vue_lignes // 2, lignes - vue_lignes))
    cam_c = max(0, min(robot_colonne - vue_colonnes // 2, colonnes - vue_colonnes))
    return cam_l, cam_c


def dessiner_minimap(ecran, grille, chemin, robot, but, camera, vue, px=3):
    lignes, colonnes = len(grille), len(grille[0])
    w, h = colonnes * px, lignes * px
    marge = 8
    x0 = ecran.get_width() - w - marge
    y0 = marge

    mini = pygame.Surface((w, h), pygame.SRCALPHA)
    mini.fill((235, 215, 175, 190))
    for l in range(lignes):
        for c in range(colonnes):
            if grille[l][c] == 1:
                pygame.draw.rect(mini, (60, 52, 48), (c * px, l * px, px, px))
    if chemin:
        for l, c in chemin:
            pygame.draw.rect(mini, (40, 105, 120), (c * px, l * px, px, px))
    pygame.draw.rect(mini, (120, 255, 110), (but[1] * px - 1, but[0] * px - 1, px + 2, px + 2))
    pygame.draw.rect(mini, (90, 220, 240), (robot[1] * px - 1, robot[0] * px - 1, px + 2, px + 2))
    # rectangle = ce que la camera voit
    pygame.draw.rect(mini, (255, 255, 255),
                     (camera[1] * px, camera[0] * px, vue[1] * px, vue[0] * px), 1)
    ecran.blit(mini, (x0, y0))
    pygame.draw.rect(ecran, (230, 210, 150), (x0 - 1, y0 - 1, w + 2, h + 2), 1)
    return pygame.Rect(x0, y0, w, h)   # utile pour ignorer les clics dessus


# ==========================================
# FONCTION PRINCIPALE
# ==========================================

def dessiner_monde(ecran, grille, couleurs_sol, chemin, indice_chemin,
                   robot_ligne, robot_colonne, but_ligne, but_colonne, taille,
                   camera=(0, 0), minimap=True):
    lignes, colonnes = len(grille), len(grille[0])
    w, h = ecran.get_size()
    vue_l = min(lignes, -(-h // taille))
    vue_c = min(colonnes, -(-w // taille))
    cam_l, cam_c = camera

    cle = ("monde", taille, lignes, colonnes)
    if cle not in _cache:
        _cache[cle] = pygame.Surface((colonnes * taille, lignes * taille))
    monde = _cache[cle]

    zone_px = pygame.Rect(cam_c * taille, cam_l * taille, w, h)
    monde.set_clip(zone_px)          # on ne dessine que ce qui est visible
    dessiner_terrain(monde, couleurs_sol, taille)
    dessiner_chemin(monde, chemin, indice_chemin, taille)
    zone = (cam_l, min(lignes, cam_l + vue_l + 1), cam_c, min(colonnes, cam_c + vue_c + 1))
    dessiner_obstacles(monde, grille, taille, zone)
    dessiner_destination(monde, but_ligne, but_colonne, taille)
    dessiner_robot(monde, robot_ligne, robot_colonne, taille)
    monde.set_clip(None)

    ecran.fill(FOND)
    ecran.blit(monde, (0, 0), zone_px)

    cle = ("vignette", ecran.get_size())
    if cle not in _cache:
        _cache[cle] = _vignette(*ecran.get_size())
    ecran.blit(_cache[cle], (0, 0))

    if minimap:
        dessiner_minimap(ecran, grille, chemin, (robot_ligne, robot_colonne),
                         (but_ligne, but_colonne), camera, (vue_l, vue_c))