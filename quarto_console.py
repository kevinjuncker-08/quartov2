"""Quarto en mode console. Lancer :  python quarto_console.py"""
from quarto_core import (code_piece, nom_piece, ligne_gagnante, plateau_plein,
                         cases_libres, ia_choisir_case, ia_choisir_piece)


def afficher(plateau, disponibles):
    print()
    print("Plateau (les numeros 1-16 sont les cases libres) :")
    print("+------+------+------+------+")
    for l in range(4):
        ligne = "|"
        for c in range(4):
            i = 4 * l + c
            texte = code_piece(plateau[i]) if plateau[i] is not None else "%2d" % (i + 1)
            ligne += " %-4s |" % texte
        print(ligne)
        print("+------+------+------+------+")
    print("Pieces disponibles :")
    for p in disponibles:
        print("  %2d : %s  (%s)" % (p, code_piece(p), nom_piece(p)))
    print("(G/P = grand/petit, C/N = clair/noir, R/Q = rond/carre, T/U = troue/plein)")


def demander_entier(question, valeurs_ok):
    while True:
        rep = input(question).strip()
        if rep.isdigit() and int(rep) in valeurs_ok:
            return int(rep)
        print("Entree invalide, essayez encore.")


def partie(types, malin):
    """types : liste de 2 elements 'humain' ou 'ordi' (joueur 0 commence)."""
    plateau = [None] * 16
    disponibles = list(range(16))
    donneur = 0                      # celui qui choisit la piece
    while True:
        poseur = 1 - donneur         # celui qui la pose
        afficher(plateau, disponibles)

        # 1. le donneur choisit une piece pour le poseur
        if types[donneur] == "humain":
            piece = demander_entier("Joueur %d, quelle piece donnez-vous a l'adversaire ? " % (donneur + 1),
                                    disponibles)
        else:
            piece = ia_choisir_piece(plateau, disponibles, malin)
            print("\nL'ordinateur (joueur %d) vous donne la piece %d : %s" % (donneur + 1, piece, code_piece(piece)))
        disponibles.remove(piece)

        # 2. le poseur la place
        if types[poseur] == "humain":
            print("\nJoueur %d, vous devez placer la piece %s." % (poseur + 1, code_piece(piece)))
            case = demander_entier("Case (1-16) ? ", [i + 1 for i in cases_libres(plateau)]) - 1
        else:
            case = ia_choisir_case(plateau, piece, malin)
            print("\nL'ordinateur (joueur %d) place %s en case %d." % (poseur + 1, code_piece(piece), case + 1))
        plateau[case] = piece

        # 3. fin de partie ?
        if ligne_gagnante(plateau):
            afficher(plateau, disponibles)
            print("\n*** Joueur %d (%s) gagne la partie ! ***" % (poseur + 1, types[poseur]))
            return
        if plateau_plein(plateau):
            afficher(plateau, disponibles)
            print("\n*** Plateau plein : match nul. ***")
            return
        donneur = poseur             # le poseur donnera la piece suivante


def main():
    print("=== QUARTO ===")
    print("1. Deux joueurs humains")
    print("2. Humain contre ordinateur (l'humain commence)")
    print("3. Humain contre ordinateur (l'ordinateur commence)")
    print("4. Deux ordinateurs")
    choix = demander_entier("Votre choix (1-4) : ", [1, 2, 3, 4])
    types = {1: ["humain", "humain"], 2: ["humain", "ordi"],
             3: ["ordi", "humain"], 4: ["ordi", "ordi"]}[choix]
    malin = False
    if "ordi" in types:
        malin = demander_entier("Ordinateur : 0 = hasard, 1 = un peu malin : ", [0, 1]) == 1
    partie(types, malin)


if __name__ == "__main__":
    main()
