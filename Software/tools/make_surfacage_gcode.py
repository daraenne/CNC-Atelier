"""Genere Software/gcode/surfacage_plateau.nc : surfacage du plateau avec la fraise de surfacage D32 (cncfraises FAS630 : 2 dents, queue 6).

Avance : fz = F / (2 x tr/min). 1er surfacage MDF le 2026-11-12 a F600 S12000 (fz 0,025) :
resultat correct mais trop lent (fraise qui frotte). Defaut : F1500 S10000 (fz 0,075), essayer F2000 (fz 0,1).

    python make_surfacage_gcode.py [--profondeur 0.5] [--passe 0.25] [--feed 600] [--rpm 12000]
                                   [--recouvrement 15] [--xmin -294] [--marge-xmax 5]

Deroulement (voir Docs/Rapport_parametrage_GRBL_2026-10-03.md : espace machine X -300..0, Y -300..0, Z -200..0, sonde sur A5) :
  1. Outil au centre du plateau (X-150 Y-150 machine). PAUSE : poser l'equerre de palpage (5 mm)
     sous la fraise et pincer l'aimant sur l'outil.
  2. Palpage Z rapide puis lent. Le dessus de l'equerre devient Z=5 (G92), donc le plateau = Z0.
  3. PAUSE : retirer l'equerre et l'aimant.
  4. Contour a blanc a Z+1, broche arretee, pour verifier qu'on ne touche aucun rebord.
  5. PAUSE puis broche, et surfacage en aller-retour selon Y, decalage en X, passe(s) a -passe, -2*passe...
XY en coordonnees machine (G53), Z en coordonnees pieces (G92 apres palpage, non sauvegarde, efface en fin).
A X=0 la fraise touche les rebords : la course X s'arrete a -marge_xmax.
"""
import argparse
import math
import os

OUT = os.path.join(os.path.dirname(__file__), '..', 'gcode', 'surfacage_plateau.nc')

ap = argparse.ArgumentParser()
ap.add_argument('--profondeur', type=float, default=0.5, help='profondeur totale a enlever (mm)')
ap.add_argument('--passe', type=float, default=0.25, help='profondeur max par passe (mm)')
ap.add_argument('--feed', type=float, default=1500, help='avance de coupe (mm/min)')
ap.add_argument('--rpm', type=int, default=10000, help='vitesse broche (tr/min reels)')
ap.add_argument('--recouvrement', type=float, default=24, help='pas lateral max en X (mm), D32 -> 24 = 75 %% (fabricant : 80 %%)')
ap.add_argument('--xmin', type=float, default=-294, help='X mini du centre outil (machine), valide le 2026-11-12')
ap.add_argument('--marge-xmax', type=float, default=5, help='recul par rapport a X=0 (mm)')
ap.add_argument('--out', default=OUT)
a = ap.parse_args()

EQUERRE = 5.0                 # hauteur de l'equerre de palpage
CX, CY = -150.0, -150.0       # centre du plateau (machine)
Z_SECU = -5.0                 # hauteur de securite (machine, G53)
X_MIN, X_MAX = a.xmin, -a.marge_xmax
Y_MIN, Y_MAX = -298.0, -2.0   # homing Y a -1, pull-off 1 mm
F_PLONGEE = 60
Z_APPROCHE = Z_SECU - 100   # descente rapide avant palpage (machine) = -105
Z_PALPAGE_MIN = -199.0       # point le plus bas du palpage (machine), course Z = 200 ($132)

lines = []
t = [0.0]


def c(text=''):
    lines.append('; ' + text if text else '')


def raw(text, seconds=0.0):
    lines.append(text)
    t[0] += seconds


def mv(code, dist=0.0, feed=None):
    lines.append(code)
    if dist and feed:
        t[0] += dist / feed * 60


def pause(msg):
    c('PAUSE : ' + msg)
    raw('M0')


# Lignes de passage en X, regulierement reparties, ecart <= recouvrement
n_int = max(1, math.ceil((X_MAX - X_MIN) / a.recouvrement))
xs = [X_MIN + (X_MAX - X_MIN) * i / n_int for i in range(n_int + 1)]
n_passes = max(1, math.ceil(a.profondeur / a.passe - 1e-9))
zs = [-a.profondeur * (i + 1) / n_passes for i in range(n_passes)]

c('SURFACAGE DU PLATEAU - genere par Software/tools/make_surfacage_gcode.py')
c('Fraise D32 2 dents, %d tr/min, F%d (%.3f mm/dent), %.2f mm en %d passe(s), pas lateral %.1f mm'
  % (a.rpm, a.feed, a.feed / (2 * a.rpm), a.profondeur, n_passes, xs[1] - xs[0]))
c('Zone (centre outil, machine) : X %.0f..%.0f  Y %.0f..%.0f' % (X_MIN, X_MAX, Y_MIN, Y_MAX))
c('PREREQUIS : homing fait ($H), fraise de surfacage montee, plateau degage.')
c('Pauses M0 : reprendre avec ~ (bouton Pause de Candle) ou Reprendre dans UGS.')
c()
c('=== 1. Palpage du plateau (equerre 5 mm au centre) ===')
raw('G21 G90 G17 G94')
raw('M5 M9')
raw('G92.1')
mv('G53 G0 Z%.3f' % Z_SECU)
mv('G53 G0 X%.3f Y%.3f' % (CX, CY))
pause("poser l'equerre (5 mm) SOUS LES PLAQUETTES de la fraise, pincer l'aimant sur l'outil")
c("Descente rapide de 100 mm (equerre mesuree vers Z-186 machine), puis palpage")
mv('G53 G0 Z%.3f' % Z_APPROCHE)
raw('G91')
d_palp = Z_APPROCHE - Z_PALPAGE_MIN
c("Approche (jusqu'a Z%.0f machine), recul 2 mm, palpage lent" % Z_PALPAGE_MIN)
mv('G38.2 Z-%.3f F150' % d_palp, d_palp, 150)
mv('G0 Z2')
mv('G38.2 Z-4 F20', 3, 20)
raw('G90')
c("Dessus de l'equerre = Z%.0f => plateau = Z0" % EQUERRE)
raw('G92 Z%.3f' % EQUERRE)
mv('G53 G0 Z%.3f' % Z_SECU)
pause("retirer l'equerre ET l'aimant")

c()
c('=== 2. Contour a blanc a Z+1, broche arretee (verifier les rebords) ===')
mv('G53 G0 X%.3f Y%.3f' % (X_MIN, Y_MIN))
mv('G1 Z1 F300')
per = 2 * ((X_MAX - X_MIN) + (Y_MAX - Y_MIN))
mv('G53 G1 X%.3f Y%.3f F1500' % (X_MAX, Y_MIN))
mv('G53 G1 X%.3f Y%.3f' % (X_MAX, Y_MAX))
mv('G53 G1 X%.3f Y%.3f' % (X_MIN, Y_MAX))
mv('G53 G1 X%.3f Y%.3f' % (X_MIN, Y_MIN), per, 1500)
mv('G53 G0 Z%.3f' % Z_SECU)
pause('contour OK, rien touche ? La broche va demarrer (%d tr/min)' % a.rpm)

c()
c('=== 3. Surfacage ===')
raw('M3 S%d' % a.rpm, 3)     # rampe firmware de 3 s, Grbl attend la fin
raw('G4 P2', 2)
mv('G53 G0 X%.3f Y%.3f' % (xs[0], Y_MIN))
y_end = Y_MIN
order = list(xs)
first = True
for k, z in enumerate(zs):
    c('Passe %d/%d : Z%.3f' % (k + 1, n_passes, z))
    if first:
        mv('G1 Z1 F300')
        first = False
    mv('G1 Z%.3f F%d' % (z, F_PLONGEE), 1, F_PLONGEE)
    for i, x in enumerate(order):
        if i:
            mv('G53 G1 X%.3f F%d' % (x, a.feed), abs(x - order[i - 1]), a.feed)
        y_end = Y_MAX if y_end == Y_MIN else Y_MIN
        mv('G53 G1 Y%.3f F%d' % (y_end, a.feed), Y_MAX - Y_MIN, a.feed)
    order.reverse()                # passe suivante : on repart en sens inverse, sans deplacement a vide

c()
c('=== 4. Fin : broche arretee, Z en haut, plateau vers l\'operateur ===')
raw('M5')
mv('G53 G0 Z%.3f' % Z_SECU)
mv('G53 G0 X%.3f Y%.3f' % (CX, -280.0))
raw('G92.1')
raw('M30')

os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
with open(a.out, 'w', encoding='ascii', newline='\n') as f:
    f.write('\n'.join(lines) + '\n')
n = sum(1 for l in lines if l and not l.startswith(';'))
print('OK -> %s : %d lignes, %d passe(s) x %d allers-retours, duree estimee %.1f min (hors pauses)'
      % (os.path.normpath(a.out), n, n_passes, len(xs), t[0] / 60))
