"""Boîte à dessin du site : de quoi composer une illustration propre à chaque news.

    from dessin import *
    scene("/tmp/1.svg", CIEL,
          pose(portable(dossier(s=.55)), 170, 190),
          fil(270, 200, 420, 200),
          pose(nas(), 490, 190),
          pose(pirate(), 335, 120, .7))

Règles :
- Le dessin raconte la news : l'objet concerné, ce qui lui arrive, et rien d'autre (2 à 4 éléments).
- Image de 640 x 360. Chaque élément est centré sur (0, 0) et mesure environ 200 px : pose(élément, x, y,
  échelle, angle) le place. Garder 30 px de marge.
- Varier les fonds d'une news à l'autre. Mettre un élément de couleur vive (AMBRE ou CORAIL) sur ce qui compte.
- Aucun logo, aucune marque dessinée, aucun personnage connu, aucune photo reprise ailleurs.
- texte() : seulement un sigle ou un mot court (KB, BIOS, 4 Go), jamais une phrase.
- S'il manque un objet, le dessiner sur place avec rect(), rond() et trait().
- Toujours regarder le résultat avant de publier : python3 outils/dessin.py planche.png *.svg
"""
from math import cos, pi, sin
from pathlib import Path

NUIT, MER, CIEL, AMBRE, CORAIL, PAPIER = "#0d4a5a", "#12748a", "#cfe6ea", "#f4b63a", "#e4633f", "#fbfaf6"
INDIGO, LILAS, SABLE, ROSE, GRIS, BRUME, VERT = "#3d4a9a", "#dfe1f4", "#f8dfae", "#f8d8cc", "#3b7484", "#d6e3e6", "#3f8f5b"


# ---------- Formes de base ----------
def rect(x, y, l, h, c, r=0):
    return f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="{r}" fill="{c}"/>'


def rond(x, y, r, c, bord="", e=0):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"' + (f' stroke="{bord}" stroke-width="{e}"' if bord else "") + "/>"


def forme(d, c, bord="", e=0):
    return f'<path d="{d}" fill="{c}"' + (f' stroke="{bord}" stroke-width="{e}" stroke-linejoin="round"' if bord else "") + "/>"


def trait(d, c, e=10, tirets=""):
    return (f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{e}" stroke-linecap="round" stroke-linejoin="round"'
            + (f' stroke-dasharray="{tirets}"' if tirets else "") + "/>")


def texte(x, y, mot, taille, c, large=None):
    large = large or round(len(mot) * taille * .62)
    return (f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-weight="700" font-size="{taille}" '
            f'fill="{c}" text-anchor="middle" textLength="{large}" lengthAdjust="spacingAndGlyphs">{mot}</text>')


def pose(element, x=0, y=0, s=1, angle=0):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({s})">{element}</g>'


def scene(chemin, fond, *elements):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360"><rect width="640" height="360" fill="{fond}"/>'
           + "".join(elements) + "</svg>\n")
    Path(chemin).write_text(svg, encoding="utf-8")
    return chemin


def fil(x1, y1, x2, y2, c=NUIT, e=9, tirets=""):
    return trait(f"M{x1} {y1}L{x2} {y2}", c, e, tirets)


# ---------- Appareils ----------
def portable(ecran="", coque=NUIT):
    """PC portable ; `ecran` est dessiné au centre de l'écran (environ 200 x 120)."""
    return (rect(-120, -96, 240, 156, coque, 12) + rect(-108, -84, 216, 132, PAPIER, 4) + pose(ecran, 0, -18)
            + forme("M-150 60h300l20 24a8 8 0 0 1-6 13h-328a8 8 0 0 1-6-13z", BRUME) + rect(-34, 60, 68, 9, "#9fb9c1", 4))


def ecran(contenu="", coque=NUIT, fond=PAPIER):
    """Écran de bureau ; contenu centré (environ 220 x 130)."""
    return (rect(-14, 62, 28, 34, GRIS) + rect(-58, 90, 116, 12, GRIS, 6) + rect(-128, -100, 256, 166, coque, 12)
            + rect(-116, -88, 232, 142, fond, 4) + pose(contenu, 0, -17))


def tour(c=NUIT):
    return (rect(-60, -100, 120, 200, c, 12) + rect(-42, -80, 84, 16, GRIS, 4) + rect(-42, -56, 84, 16, GRIS, 4)
            + rond(0, 6, 9, AMBRE) + "".join(rect(-36, 40 + i * 13, 72, 6, GRIS, 3) for i in range(4)))


def nas(c=NUIT, tiroirs=2):
    l = 60 + tiroirs * 46
    return rect(-l / 2, -86, l, 172, c, 14) + "".join(
        rect(-l / 2 + 24 + i * 50, -64, 42, 104, BRUME, 5) + rect(-l / 2 + 38 + i * 50, -52, 14, 34, GRIS, 4)
        for i in range(tiroirs)) + rond(-l / 2 + 34, 62, 6, AMBRE) + rond(-l / 2 + 54, 62, 6, "#8fc0d0")


def box(c=PAPIER, ondes=AMBRE):
    return (trait("M-58 10V-50M58 10V-50", GRIS, 11) + rect(-104, 8, 208, 68, c, 14)
            + "".join(rond(-70 + i * 24, 42, 6, MER if i < 2 else CORAIL) for i in range(3)) + rect(30, 36, 50, 12, BRUME, 6)
            + trait("M-34-46a48 48 0 0 1 68 0M-16-24a23 23 0 0 1 32 0", ondes, 9))


def telephone(contenu="", c=NUIT):
    """Téléphone ; contenu centré (environ 80 x 150)."""
    return rect(-54, -104, 108, 208, c, 18) + rect(-44, -88, 88, 172, PAPIER, 4) + rect(-16, -99, 32, 6, GRIS, 3) + pose(contenu, 0, -4)


def imprimante(feuille=PAPIER):
    return (rect(-62, -92, 124, 70, PAPIER, 6) + rect(-112, -34, 224, 86, NUIT, 14) + rond(84, -10, 7, AMBRE) + rond(62, -10, 7, GRIS)
            + rect(-82, 14, 164, 13, "#072f3a", 6) + rect(-70, 20, 140, 76, feuille, 5) + rect(-50, 42, 100, 8, MER, 4) + rect(-50, 60, 68, 8, AMBRE, 4))


def memoire(c=MER):
    """Barrette de RAM, 260 x 100."""
    return (rect(-130, -46, 260, 72, c, 7) + "".join(rect(-112 + i * 38 + (12 if i > 2 else 0), -32, 28, 40, NUIT, 3) for i in range(6))
            + "".join(rect(-122 + i * 12.4, 26, 7.5, 16, "#e39a17", 1) for i in range(20) if i != 11))


def ssd(c=NUIT):
    """SSD M.2, 250 x 74."""
    return (rect(-125, -37, 250, 74, c, 7) + rect(-98, -22, 58, 44, GRIS, 4) + rect(-30, -22, 58, 44, GRIS, 4) + rect(40, -14, 32, 28, AMBRE, 4)
            + "".join(rect(108, -30 + i * 10, 17, 5.5, "#e39a17") for i in range(7) if i != 4) + rond(-125, 0, 9, BRUME))


def disque(c=BRUME):
    return rect(-76, -100, 152, 200, c, 12) + rond(0, -24, 58, PAPIER, GRIS, 5) + rond(0, -24, 13, GRIS) + trait("M46 66L10-6", NUIT, 13) + rond(48, 68, 13, NUIT)


def carte_graphique(c=NUIT):
    v = lambda x: rond(x, 0, 42, GRIS) + "".join(trait(f"M{x} 0L{x + 34 * cos(a * pi / 3):.0f} {34 * sin(a * pi / 3):.0f}", BRUME, 9) for a in range(6)) + rond(x, 0, 11, AMBRE)
    return rect(-140, -62, 280, 124, c, 12) + v(-66) + v(50) + rect(-104, 62, 130, 15, "#e39a17", 2) + rect(-154, -78, 13, 166, BRUME, 3)


def cle_usb(c=CORAIL):
    return rect(-90, -30, 126, 60, c, 14) + rect(36, -21, 54, 42, BRUME, 3) + rect(52, -10, 9, 7, NUIT) + rect(52, 4, 9, 7, NUIT) + rond(-66, 0, 8, PAPIER)


def puce(c=NUIT, mot=""):
    pattes = "".join(rect(-58 + i * 29, y, 12, 24, GRIS, 3) + rect(x, -58 + i * 29, 24, 12, GRIS, 3) for i in range(5) for x, y in ((-98, -98), (74, 74)))
    return pattes + rect(-78, -78, 156, 156, c, 12) + rect(-50, -50, 100, 100, MER, 6) + (texte(0, 13, mot, 38, PAPIER) if mot else rond(0, 0, 18, AMBRE))


# ---------- Écrans et documents ----------
def fenetre(contenu="", barre=NUIT, l=260, h=180):
    """Fenêtre de logiciel ; contenu centré sous la barre de titre."""
    return (rect(-l / 2, -h / 2, l, h, PAPIER, 10) + forme(f"M{-l / 2} {-h / 2 + 10}a10 10 0 0 1 10-10h{l - 20}a10 10 0 0 1 10 10v20h{-l}z", barre)
            + "".join(rond(-l / 2 + 18 + i * 16, -h / 2 + 15, 5, PAPIER) for i in range(3)) + pose(contenu, 0, 14))


def lignes(l=120, n=3, c=BRUME, e=11):
    """Texte simulé, aligné à gauche."""
    return "".join(rect(-l / 2, (i - (n - 1) / 2) * e * 2 - e / 2, l * (1, .82, .58, .9)[i % 4], e, c, e / 2) for i in range(n))


def connexion():
    """Formulaire de connexion : profil, champ mot de passe, bouton (environ 150 x 130)."""
    return (rond(0, -42, 15, MER) + forme("M-27-6a27 22 0 0 1 54 0z", MER) + rect(-66, 4, 132, 24, BRUME, 6)
            + "".join(rond(-48 + i * 17, 16, 4.5, NUIT) for i in range(5)) + rect(-66, 38, 132, 24, AMBRE, 6))


def document(c=PAPIER, contenu=None):
    return forme("M-66-92h92l40 40v144h-132z", c, c, 8) + forme("M26-92v40h40z", "#b9d3d9", "#b9d3d9", 4) + pose(contenu if contenu is not None else lignes(92, 4), 0, 22)


def facture():
    return document(contenu=lignes(92, 3) + rect(-46, 44, 92, 20, AMBRE, 5))


def dossier(c=AMBRE, s=1):
    return pose(forme("M-92-56h62l20 22h102v94h-184z", "#d9971c", "#d9971c", 12) + forme("M-92-20h184v80h-184z", c, c, 12), 0, 0, s)


def mail(c=PAPIER, pli=CORAIL):
    return rect(-100, -66, 200, 132, c, 10) + trait("M-92-56L0 18 92-56", pli, 11)


def bulle(contenu=None, c=PAPIER):
    """Message ou SMS (environ 200 x 110)."""
    return forme("M-92-58h184v96h-118l-34 30v-30h-32z", c, c, 18) + pose(contenu if contenu is not None else lignes(140, 3), 0, -10)


def calendrier(jour="", c=CORAIL):
    return (rect(-92, -78, 184, 172, PAPIER, 13) + forme("M-92-65a13 13 0 0 1 13-13h158a13 13 0 0 1 13 13v31h-184z", c) + trait("M-48-94v28M48-94v28", NUIT, 12)
            + (texte(0, 58, jour, 72, NUIT) if jour else "".join(rect(-70 + i * 38, -16 + j * 34, 26, 22, AMBRE if (i, j) == (2, 1) else BRUME, 4) for i in range(4) for j in range(3))))


# ---------- Sécurité ----------
def cadenas(c=AMBRE, ouvert=False, anse=NUIT):
    return (trait("M-40-10v-34a40 40 0 0 1 78-12" if ouvert else "M-40-10v-34a40 40 0 0 1 80 0v34", anse, 18)
            + rect(-68, -14, 136, 104, c, 14) + rond(0, 30, 13, NUIT) + trait("M0 34v22", NUIT, 12))


def bouclier(c=MER, contenu=None):
    return (forme("M0-98c30 22 60 28 86 29 0 78-24 130-86 165-62-35-86-87-86-165 26-1 56-7 86-29z", c, c, 6)
            + (contenu if contenu is not None else trait("M-34 0L-8 26 38-28", AMBRE, 17)))


def cle(c=AMBRE):
    return rond(-58, 0, 34, "none", c, 18) + trait("M-24 0H88M88 0v28M58 0v22", c, 18)


def pirate(capuche=NUIT, visage="#072f3a"):
    """Silhouette à capuche avec deux yeux."""
    return (forme("M-92 96c0-58 22-78 44-86-10-60 14-104 48-104s58 44 48 104c22 8 44 28 44 86z", capuche)
            + forme("M-34-8c-6-42 10-66 34-66s40 24 34 66c-14 22-54 22-68 0z", visage) + rect(-20, -34, 14, 8, AMBRE, 3) + rect(6, -34, 14, 8, AMBRE, 3))


def hamecon(c=NUIT):
    return trait("M20-100V30a34 34 0 0 1-68 0v-10", c, 13) + forme("M-48 10l-14 20h28z", c, c, 6)


def insecte(c=CORAIL):
    return (trait("M-30-20L-74-44M-34 14H-82M-28 44L-68 74M30-20L74-44M34 14H82M28 44L68 74M-14-58L-30-86M14-58L30-86", NUIT, 9)
            + forme("M0-40c30 0 42 26 42 56S24 84 0 84-42 46-42 16-30-40 0-40z", c) + trait("M0-30V78", NUIT, 7) + rond(0, -48, 22, NUIT))


def empreinte(c=MER):
    return trait("M-52 34c-6-34-8-94 52-94s60 58 54 110M-32 56c-10-40-14-92 32-92s36 56 28 104M-10 70c-8-32-14-80 10-80s16 44 8 86", c, 10)


def loupe(c=NUIT, verre="none"):
    return rond(-18, -18, 60, verre, c, 15) + trait("M30 30L80 80", c, 24)


def oeil(c=NUIT, iris=CORAIL):
    return forme("M-96 0Q0-94 96 0 0 94-96 0z", PAPIER, c, 12) + rond(0, 0, 29, iris) + rond(0, 0, 12, c)


# ---------- Signes ----------
def alerte(c=AMBRE, signe=NUIT):
    return forme("M0-80L88 70H-88z", c, c, 18) + trait("M0-32V20", signe, 16) + rond(0, 48, 9, signe)


def coche(c=VERT):
    return rond(0, 0, 60, c) + trait("M-27 2L-7 22 29-20", PAPIER, 15)


def croix(c=CORAIL):
    return rond(0, 0, 60, c) + trait("M-22-22L22 22M22-22L-22 22", PAPIER, 15)


def interdit(c=CORAIL):
    return rond(0, 0, 76, "none", c, 19) + trait("M-52-52L52 52", c, 19)


def fleche(sens="haut", c=CORAIL):
    a = {"haut": 0, "droite": 90, "bas": 180, "gauche": 270}[sens]
    return pose(trait("M0 78V-66M-50-18L0-70 50-18", c, 25), 0, 0, 1, a)


def boucle(c=CORAIL, e=18):
    """Deux flèches qui tournent : répétition, redémarrage, mise à jour."""
    return (trait("M-78 24A80 80 0 0 1 52-62M78-24A80 80 0 0 1-52 62", c, e)
            + forme("M70-80v34h-34z", c, c, 8) + forme("M-70 80v-34h34z", c, c, 8))


def horloge(c=PAPIER):
    return rond(0, 0, 80, c, NUIT, 13) + trait("M0-42V4L30 24", CORAIL, 12)


def etoile(c=AMBRE):
    """Étincelle à quatre branches : IA, nouveauté."""
    return forme("M0-80Q12-12 80 0 12 12 0 80-12 12-80 0-12-12 0-80z", c)


def eclair(c=AMBRE):
    return forme("M12-90L-50 14h44L-16 90 52-22H6z", c, c, 8)


def nuage(c=PAPIER):
    return forme("M-70 58a48 48 0 0 1 2-96 70 70 0 0 1 134-12 55 55 0 0 1 14 108z", c)


def euro(c=AMBRE, signe=NUIT):
    return rond(0, 0, 70, c) + trait("M30-34a40 40 0 1 0 0 68M-46-10h54M-46 12h46", signe, 12)


def curseur(c=PAPIER, bord=NUIT):
    return forme("M-34-60v100l26-22 18 42 24-10-18-42h34z", c, bord, 8)


# ---------- Commerce et personnes ----------
def carton(c="#d9a05b"):
    return rect(-86, -50, 172, 132, c, 6) + rect(-18, -50, 36, 50, AMBRE) + forme("M-86-50l24-34h124l24 34z", "#b97f3d")


def camion(c=PAPIER):
    return (rect(-120, -58, 140, 102, c, 8) + forme("M26-28h46l42 40v32H26z", CORAIL, CORAIL, 8) + forme("M44-14h22l22 22h-44z", CIEL)
            + rond(-72, 50, 25, NUIT, BRUME, 8) + rond(70, 50, 25, NUIT, BRUME, 8))


def carte_bancaire(c=INDIGO):
    return rect(-110, -68, 220, 136, c, 14) + rect(-110, -40, 220, 28, NUIT) + rect(-88, 10, 38, 28, AMBRE, 5) + rect(-34, 28, 110, 10, LILAS, 5)


def boutique(c=CORAIL):
    toit = "".join(forme(f"M{-110 + i * 44}-70h44v40a22 22 0 0 1-44 0z", c if i % 2 == 0 else PAPIER) for i in range(5))
    return rect(-96, -40, 192, 130, BRUME, 4) + rect(-76, 6, 78, 56, MER, 4) + rect(22, 6, 52, 84, NUIT, 4) + rond(62, 50, 5, AMBRE) + toit


def personne(c=MER, peau="#e8b48c"):
    return rond(0, -44, 38, peau) + forme("M-74 92c0-58 34-84 74-84s74 26 74 84z", c)


def robot(c=INDIGO):
    return (trait("M0-62V-88", NUIT, 9) + rond(0, -92, 11, AMBRE) + rect(-76, -62, 152, 116, c, 24) + rect(-54, -34, 108, 54, PAPIER, 20)
            + rond(-24, -7, 11, NUIT) + rond(24, -7, 11, NUIT) + rect(-40, 62, 80, 30, c, 10))


CATALOGUE = [portable, ecran, tour, nas, box, telephone, imprimante, memoire, ssd, disque, carte_graphique, cle_usb, puce, fenetre,
             lignes, connexion, document, facture, dossier, mail, bulle, calendrier, cadenas, bouclier, cle, pirate, hamecon, insecte,
             empreinte, loupe, oeil, alerte, coche, croix, interdit, fleche, boucle, horloge, etoile, eclair, nuage, euro, curseur,
             carton, camion, carte_bancaire, boutique, personne, robot]


def planche(sortie, fichiers):
    """Rend les dessins côte à côte dans un PNG, pour les regarder avant de publier."""
    from playwright.sync_api import sync_playwright
    chrome = next((c for c in ("/usr/bin/google-chrome", "/usr/bin/chromium") if Path(c).exists()), None)
    cases = "".join(f'<figure style="margin:0"><div style="width:420px">{Path(f).read_text(encoding="utf-8")}</div>{Path(f).stem}</figure>' for f in fichiers)
    with sync_playwright() as p:
        nav = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        page = nav.new_page(viewport={"width": 1290, "height": 300})
        page.set_content(f'<body style="margin:8px;font:14px sans-serif;background:#999;display:grid;grid-template-columns:repeat(3,420px);gap:8px">{cases}')
        page.screenshot(path=sortie, full_page=True)
        nav.close()


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    planche(sys.argv[1], sys.argv[2:])
