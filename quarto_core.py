"""Noyau du jeu de Quarto : pieces, plateau, regles et ordinateur.

Une piece est un entier de 0 a 15 : chacun de ses 4 bits est une caracteristique.
  bit 0 : grand (1) / petit (0)
  bit 1 : clair (1) / noir (0)
  bit 2 : rond (1) / carre (0)
  bit 3 : troue (1) / plein (0)
Le plateau est une liste de 16 cases (0 a 15) : None si vide, sinon la piece posee.
"""
import random

# Les 10 lignes gagnantes : 4 lignes, 4 colonnes, 2 diagonales
LIGNES = (
    [[4 * l + c for c in range(4)] for l in range(4)]
    + [[4 * l + c for l in range(4)] for c in range(4)]
    + [[0, 5, 10, 15], [3, 6, 9, 12]]
)


def code_piece(p):
    """Code de 4 lettres, ex. 'GCRT' = Grand, Clair, Rond, Troue."""
    return (
        ("G" if p & 1 else "P")
        + ("C" if p & 2 else "N")
        + ("R" if p & 4 else "Q")
        + ("T" if p & 8 else "U")
    )


def nom_piece(p):
    return "%s, %s, %s, %s" % (
        "grande" if p & 1 else "petite",
        "claire" if p & 2 else "noire",
        "ronde" if p & 4 else "carree",
        "trouee" if p & 8 else "pleine",
    )


def ligne_gagnante(plateau):
    """Renvoie la ligne (liste de 4 cases) qui fait gagner, ou None."""
    for ligne in LIGNES:
        pieces = [plateau[i] for i in ligne]
        if None in pieces:
            continue
        et, ou = 15, 0
        for p in pieces:
            et &= p   # bits communs a 1 (caracteristique commune "1")
            ou |= p   # si un bit reste a 0 partout : caracteristique commune "0"
        if et != 0 or ou != 15:
            return ligne
    return None


def plateau_plein(plateau):
    return None not in plateau


def cases_libres(plateau):
    return [i for i in range(16) if plateau[i] is None]


# ----------------------------------------------------------------- ordinateur
def peut_gagner(plateau, piece):
    """Vrai si poser 'piece' quelque part fait gagner."""
    for c in cases_libres(plateau):
        plateau[c] = piece
        gagne = ligne_gagnante(plateau) is not None
        plateau[c] = None
        if gagne:
            return True
    return False


def ia_choisir_case(plateau, piece, malin=True):
    """Case ou l'ordinateur pose la piece. Hasard, ou coup gagnant si malin."""
    libres = cases_libres(plateau)
    if malin:
        for c in libres:
            plateau[c] = piece
            gagne = ligne_gagnante(plateau) is not None
            plateau[c] = None
            if gagne:
                return c
    return random.choice(libres)


def ia_choisir_piece(plateau, disponibles, malin=True):
    """Piece que l'ordinateur donne a l'adversaire. Hasard, ou piece sans danger si malin."""
    if malin:
        sures = [p for p in disponibles if not peut_gagner(plateau, p)]
        if sures:
            return random.choice(sures)
    return random.choice(disponibles)
