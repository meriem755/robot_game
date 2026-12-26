"""Interface pygame.  Lancement : python robot.py   ou   python robot.py 500"""
import sys

import pygame

import graphismes
from navigation import Partie, limite_ms

N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
if N < 60:
    sys.exit("La grille doit mesurer au moins 60 x 60.")

ECRAN = 600
TAILLE = 20                  # pixels par case en vue zoomée (10, 20 ou 30)
VUE = ECRAN // TAILLE           # nombre de cases affichées
INTERVALLE_OBSTACLE = 100       # ms au départ (plus petit = obstacles plus rapides)
INTERVALLE_ROBOT = 150          # ms

BLANC, NOIR = (255, 255, 255), (0, 0, 0)
VERT, ROUGE = (0, 120, 0), (200, 0, 0)
SABLE, ROCHE = (208, 168, 108), (60, 52, 48)
VERT_BUT, BLEU = (40, 180, 60), (30, 120, 230)


def dessiner_zoom(ecran, jeu, sol, vue, taille):
    """Vos graphismes sur la zone de vue x vue cases autour du robot.
    Renvoie la position de la caméra."""
    carte = jeu.carte
    rl, rc = carte.position(jeu.robot)
    bl, bc = carte.position(jeu.but)
    cam_l, cam_c = graphismes.calculer_camera(rl, rc, N, N, vue, vue)
    partie = [carte.cases[carte.indice(l, cam_c):carte.indice(l, cam_c) + vue]
              for l in range(cam_l, cam_l + vue)]
    chemin = [(l - cam_l, c - cam_c) for l, c in map(carte.position, jeu.chemin)]
    graphismes.dessiner_monde(ecran, partie, sol, chemin, 0, rl - cam_l, rc - cam_c,
                              bl - cam_l, bc - cam_c, taille, minimap=False)
    return cam_l, cam_c


def dessiner_global(ecran, jeu):
    """Grande grille en entier : une image d'un pixel par case, agrandie."""
    carte = jeu.carte
    pixels = b"".join(carte.cases[carte.indice(l, 0):carte.indice(l, N)] for l in range(N))
    image = pygame.image.frombuffer(pixels, (N, N), "P")
    image.set_palette([SABLE, ROCHE])
    ecran.blit(pygame.transform.scale(image, (ECRAN, ECRAN)), (0, 0))

    def pixel(case):
        l, c = carte.position(case)
        return (c + 0.5) * ECRAN / N, (l + 0.5) * ECRAN / N

    if len(jeu.chemin) > 1:
        pygame.draw.lines(ecran, graphismes.OR, False, [pixel(i) for i in jeu.chemin], 2)
    pygame.draw.circle(ecran, VERT_BUT, pixel(jeu.but), 6)
    pygame.draw.circle(ecran, BLEU, pixel(jeu.robot), 6)


def main():
    pygame.init()
    ecran = pygame.display.set_mode((ECRAN, ECRAN))
    pygame.display.set_caption("Robot")
    police = pygame.font.SysFont(None, 22)
    horloge = pygame.time.Clock()
    sol = graphismes.creer_terrain(VUE, VUE)
    # en 60 x 60, la vue globale utilise aussi vos graphismes
    sol_global = graphismes.creer_terrain(N, N) if N == 60 else None
    intervalle = INTERVALLE_OBSTACLE
    bouton_haut = pygame.Rect(440, 10, 150, 35)
    bouton_fin = pygame.Rect(175, 350, 250, 55)

    jeu = Partie(N)
    globale = False
    camera = (0, 0)
    t_robot = t_obstacle = pygame.time.get_ticks()

    def ecrire(texte, position, couleur=NOIR, fond=BLANC):
        ecran.blit(police.render(texte, True, couleur, fond), position)

    def bouton(rect):
        pygame.draw.rect(ecran, (65, 105, 65), rect, border_radius=10)
        texte = police.render("Nouvelle aventure", True, BLANC)
        ecran.blit(texte, texte.get_rect(center=rect.center))

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_TAB:
                globale = not globale
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                jeu = Partie(N, jeu.but)
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_UP:
                intervalle = max(40, intervalle - 20)        # plus rapide
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_DOWN:
                intervalle = min(1000, intervalle + 20)      # plus lent
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if bouton_haut.collidepoint(e.pos) or (
                        jeu.arrive and bouton_fin.collidepoint(e.pos)):
                    jeu = Partie(N, jeu.but)
                elif not jeu.arrive:
                    x, y = e.pos
                    if globale:
                        l, c = y * N // ECRAN, x * N // ECRAN
                    else:
                        l, c = y // TAILLE + camera[0], x // TAILLE + camera[1]
                    jeu.basculer(jeu.carte.indice(l, c))

        maintenant = pygame.time.get_ticks()
        if not jeu.arrive:
            if maintenant - t_obstacle >= intervalle:
                jeu.obstacle_aleatoire()
                t_obstacle = maintenant
            if maintenant - t_robot >= INTERVALLE_ROBOT:
                jeu.avancer()
                t_robot = maintenant

        if not globale:
            camera = dessiner_zoom(ecran, jeu, sol, VUE, TAILLE)
        elif sol_global:
            dessiner_zoom(ecran, jeu, sol_global, N, ECRAN // N)
        else:
            dessiner_global(ecran, jeu)

        bouton(bouton_haut)
        if jeu.arrive:
            ecrire("Destination atteinte !", (10, 10), VERT)
            bouton(bouton_fin)
        elif jeu.chemin:
            ecrire("Chemin disponible", (10, 10), VERT)
        else:
            ecrire("Aucun chemin : en attente", (10, 10), ROUGE)
        ecrire(f"Obstacles : toutes les {intervalle} ms (flèches haut / bas)", (8, ECRAN - 68))
        ecrire("Tab : vue globale | R : nouvelle partie | Clic : obstacle", (8, ECRAN - 46))
        ecrire(f"{jeu.methode} | {jeu.temps_ms:.2f} ms (moy. {jeu.total_ms / jeu.calculs:.2f}"
               f" / {limite_ms(N):.0f}) | {jeu.explorees} cases | "
               f"longueur {max(0, len(jeu.chemin) - 1)}", (8, ECRAN - 24))

        pygame.display.flip()
        horloge.tick(60)


if __name__ == "__main__":
    main()