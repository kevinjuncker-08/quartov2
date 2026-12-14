"""Quarto avec interface graphique (tkinter), humain contre ordinateur.
Lancer :  python quarto_gui.py
"""
import tkinter as tk
from quarto_core import (ligne_gagnante, plateau_plein, ia_choisir_case,
                         ia_choisir_piece, code_piece)

CASE = 100                 # taille d'une case du plateau
BX, BY = 20, 20            # coin haut-gauche du plateau
RESERVE = 60               # taille d'une case de la reserve
RX, RY = 470, 20           # coin haut-gauche de la reserve
CLAIR, NOIR = "#f2c879", "#6b3e17"


class Quarto:
    def __init__(self, racine):
        self.racine = racine
        racine.title("Quarto")
        haut = tk.Frame(racine)
        haut.pack(pady=4)
        tk.Button(haut, text="Je commence", command=lambda: self.nouvelle(True)).pack(side="left", padx=4)
        tk.Button(haut, text="L'ordinateur commence", command=lambda: self.nouvelle(False)).pack(side="left", padx=4)
        self.malin = tk.IntVar(value=1)
        tk.Checkbutton(haut, text="Ordinateur malin", variable=self.malin).pack(side="left", padx=8)
        self.canvas = tk.Canvas(racine, width=740, height=440, bg="#f5efe6")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.clic)
        self.message = tk.Label(racine, text="", font=("Arial", 12))
        self.message.pack(pady=4)
        self.nouvelle(True)

    # ------------------------------------------------------------ etat du jeu
    def nouvelle(self, humain_commence):
        self.plateau = [None] * 16
        self.disponibles = list(range(16))
        self.piece_en_main = None
        self.ligne = None
        self.fini = False
        if humain_commence:
            self.phase = "donner"
            self.message.config(text="Choisissez une piece (a droite) pour l'ordinateur.")
        else:
            self.piece_en_main = ia_choisir_piece(self.plateau, self.disponibles, self.malin.get() == 1)
            self.disponibles.remove(self.piece_en_main)
            self.phase = "poser"
            self.message.config(text="L'ordinateur vous donne la piece : placez-la sur le plateau.")
        self.dessiner()

    def clic(self, event):
        if self.fini:
            return
        if self.phase == "donner":
            col, lig = (event.x - RX) // RESERVE, (event.y - RY) // RESERVE
            if 0 <= col < 4 and 0 <= lig < 4 and 4 * lig + col in self.disponibles:
                self.donner_a_ordi(4 * lig + col)
        elif self.phase == "poser":
            col, lig = (event.x - BX) // CASE, (event.y - BY) // CASE
            if 0 <= col < 4 and 0 <= lig < 4 and self.plateau[4 * lig + col] is None:
                self.poser_humain(4 * lig + col)

    def poser_humain(self, case):
        self.plateau[case] = self.piece_en_main
        self.piece_en_main = None
        if self.verifier_fin("Vous avez gagne !"):
            return
        self.phase = "donner"
        self.message.config(text="Choisissez une piece (a droite) pour l'ordinateur.")
        self.dessiner()

    def donner_a_ordi(self, piece):
        malin = self.malin.get() == 1
        self.disponibles.remove(piece)
        case = ia_choisir_case(self.plateau, piece, malin)
        self.plateau[case] = piece
        if self.verifier_fin("L'ordinateur a gagne !"):
            return
        self.piece_en_main = ia_choisir_piece(self.plateau, self.disponibles, malin)
        self.disponibles.remove(self.piece_en_main)
        self.phase = "poser"
        self.message.config(text="L'ordinateur a joue. Placez la piece qu'il vous donne.")
        self.dessiner()

    def verifier_fin(self, texte_victoire):
        self.ligne = ligne_gagnante(self.plateau)
        if self.ligne:
            self.fini = True
            self.message.config(text=texte_victoire + " (cliquez sur un bouton pour rejouer)")
        elif plateau_plein(self.plateau):
            self.fini = True
            self.message.config(text="Match nul. (cliquez sur un bouton pour rejouer)")
        self.dessiner()
        return self.fini

    # --------------------------------------------------------------- dessin
    def dessiner_piece(self, p, cx, cy, taille):
        c = self.canvas
        r = taille * (0.40 if p & 1 else 0.26)
        couleur = CLAIR if p & 2 else NOIR
        if p & 4:
            c.create_oval(cx - r, cy - r, cx + r, cy + r, fill=couleur, outline="black", width=2)
        else:
            c.create_rectangle(cx - r, cy - r, cx + r, cy + r, fill=couleur, outline="black", width=2)
        if p & 8:   # piece trouee
            t = r * 0.35
            c.create_oval(cx - t, cy - t, cx + t, cy + t, fill="#222", outline="")

    def dessiner(self):
        c = self.canvas
        c.delete("all")
        # plateau
        for i in range(16):
            l, k = divmod(i, 4)
            x, y = BX + k * CASE, BY + l * CASE
            c.create_rectangle(x, y, x + CASE, y + CASE, fill="#d9c9a8", outline="#8a7650", width=2)
            if self.plateau[i] is not None:
                self.dessiner_piece(self.plateau[i], x + CASE / 2, y + CASE / 2, CASE)
        if self.ligne:
            for i in self.ligne:
                l, k = divmod(i, 4)
                x, y = BX + k * CASE, BY + l * CASE
                c.create_rectangle(x + 2, y + 2, x + CASE - 2, y + CASE - 2, outline="red", width=4)
        # reserve
        c.create_text(RX + 2 * RESERVE, RY - 10, text="Pieces disponibles", font=("Arial", 11, "bold"))
        for p in self.disponibles:
            l, k = divmod(p, 4)
            x, y = RX + k * RESERVE, RY + l * RESERVE
            c.create_rectangle(x, y, x + RESERVE, y + RESERVE, fill="#ece3d0", outline="#bbb")
            self.dessiner_piece(p, x + RESERVE / 2, y + RESERVE / 2, RESERVE)
        # piece a placer
        c.create_text(RX + 2 * RESERVE, 310, text="Piece a placer :", font=("Arial", 11, "bold"))
        if self.piece_en_main is not None:
            self.dessiner_piece(self.piece_en_main, RX + 2 * RESERVE, 370, 90)
            c.create_text(RX + 2 * RESERVE, 425, text=code_piece(self.piece_en_main))


if __name__ == "__main__":
    fenetre = tk.Tk()
    Quarto(fenetre)
    fenetre.mainloop()
