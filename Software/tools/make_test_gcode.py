"""Genere Software/gcode/test_cnc_complet.nc : programme de test a vide de la CNC (a lancer depuis UGS).

Hypotheses (voir Docs/Rapport_parametrage_GRBL_2026-10-03.md) : homing fait ($H), espace machine X -300..0, Y -300..0, Z -200..0,
vitesses max X/Y 2500 et Z 1500 mm/min, broche PWM S0-S1000 sur M3/M5, sortie arrosage M8/M9.
Aucun usinage : l'outil reste en l'air. Pauses M0 = verification par l'operateur (reprendre dans UGS).
"""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), '..', 'gcode', 'test_cnc_complet.nc')

# Zone de test (coordonnees machine) : 10 mm de marge sur les courses.
X_MIN, X_MAX = -290.0, -10.0
Y_MIN, Y_MAX = -290.0, -10.0
Z_HAUT = -5.0          # hauteur de securite
Z_TRAVAIL = -40.0      # hauteur des motifs XY ; les arcs XZ/YZ (+-20) et l'helice (-30) restent entre -10 et -70
Z_BAS = -100.0         # mi-course Z, deja atteinte sans probleme le 2026-10-06
CX, CY = -150.0, -150.0  # centre machine

lines = []
t_total = [0.0]         # estimation du temps (sans accelerations)
pos = {'X': CX, 'Y': CY, 'Z': Z_HAUT}


def c(text=''):
    lines.append('; ' + text if text else '')


def g(code, feed=None, **axes):
    """Ajoute une ligne et met a jour l'estimation de duree (coordonnees absolues machine ou G92)."""
    parts = [code] + ['%s%.3f' % (k, v) for k, v in axes.items()]
    if feed:
        parts.append('F%d' % feed)
    lines.append(' '.join(parts))
    dist = math.sqrt(sum((v - pos[k]) ** 2 for k, v in axes.items() if k in pos))
    for k, v in axes.items():
        if k in pos:
            pos[k] = v
    rate = feed or (2500 if 'Z' not in axes or len(axes) > 1 else 1500)
    if dist:
        t_total[0] += dist / rate * 60


def raw(text, seconds=0.0):
    lines.append(text)
    t_total[0] += seconds


def pause(msg):
    c('PAUSE : ' + msg)
    raw('M0')


# ---------------------------------------------------------------------------
c('TEST COMPLET CNC A VIDE - genere par Software/tools/make_test_gcode.py')
c('PREREQUIS : homing fait ($H), rien sur la table sous l\'outil.')
c('Pauses M0 : verifier puis cliquer sur Reprendre dans UGS.')
c()
c('=== 0. Initialisation ===')
raw('G21 G90 G17 G94')
raw('M5 M9')
raw('G92.1')
g('G53 G0', Z=Z_HAUT)
g('G53 G0', X=CX, Y=CY)
pause('outil au centre, Z en haut. Pret pour le test ?')

# ---------------------------------------------------------------------------
c()
c('=== 1. Courses completes, lent puis rapide (points durs, bruits) ===')
for axis, lo, hi, f in (('X', X_MIN, X_MAX, 800), ('Y', Y_MIN, Y_MAX, 800)):
    c('Axe %s : course complete a F%d puis en rapide' % (axis, f))
    g('G53 G1', feed=f, **{axis: lo})
    g('G53 G1', feed=f, **{axis: hi})
    g('G53 G0', **{axis: lo})
    g('G53 G0', **{axis: hi})
    g('G53 G0', **{axis: CX if axis == 'X' else CY})
pause('Z va descendre jusqu\'a Z=%d (mi-course). Rien sous l\'outil ?' % Z_BAS)
c('Axe Z : descente lente, remontee lente, puis rapide')
g('G53 G1', feed=500, Z=Z_BAS)
g('G53 G1', feed=500, Z=Z_HAUT)
g('G53 G0', Z=Z_BAS)
g('G53 G0', Z=Z_HAUT)

# ---------------------------------------------------------------------------
c()
c('=== 2. Rampes de vitesse (decrochage moteur : claquement, perte de position) ===')
for axis, lo, hi, feeds in (('X', -250.0, -50.0, (500, 1000, 1500, 2000, 2500)),
                            ('Y', -250.0, -50.0, (500, 1000, 1500, 2000, 2500))):
    c('Axe %s, 200 mm aller-retour a F500 -> F2500' % axis)
    for f in feeds:
        g('G53 G1', feed=f, **{axis: lo})
        g('G53 G1', feed=f, **{axis: hi})
        raw('G4 P0.5', 0.5)
    g('G53 G0', **{axis: CX if axis == 'X' else CY})
c('Axe Z, 60 mm aller-retour a F300 -> F1500')
for f in (300, 600, 1000, 1500):
    g('G53 G1', feed=f, Z=-65.0)
    g('G53 G1', feed=f, Z=Z_HAUT)
    raw('G4 P0.5', 0.5)

# ---------------------------------------------------------------------------
c()
c('=== 3. Accelerations : zigzags courts et rapides (vibrations, rigidite) ===')
g('G53 G0', Z=Z_TRAVAIL)
for axis in ('X', 'Y'):
    base = CX if axis == 'X' else CY
    c('Axe %s : 20 allers-retours de 5 mm en rapide' % axis)
    for i in range(20):
        g('G53 G0', **{axis: base + 5})
        g('G53 G0', **{axis: base})
c('Diagonale XY : 20 allers-retours de 5 mm')
for i in range(20):
    g('G53 G0', X=CX + 5, Y=CY + 5)
    g('G53 G0', X=CX, Y=CY)

# ---------------------------------------------------------------------------
c()
c('=== 4. Interpolation : origine temporaire G92 au centre machine ===')
g('G53 G0', X=CX, Y=CY, Z=Z_TRAVAIL)
raw('G92 X0 Y0 Z0')
pos.update(X=0.0, Y=0.0, Z=0.0)
c('Carre 200 x 200 a F1500')
g('G1', feed=1500, X=-100, Y=-100)
for x, y in ((100, -100), (100, 100), (-100, 100), (-100, -100)):
    g('G1', X=x, Y=y)
c('Diagonales (deux axes ensemble)')
g('G1', feed=1500, X=100, Y=100)
g('G1', X=-100, Y=100)
g('G1', X=100, Y=-100)
g('G1', X=0, Y=0)
c('Cercle diametre 200 en G2 puis G3 (arcs natifs)')
g('G1', feed=1500, X=100, Y=0)
raw('G2 X100 Y0 I-100 J0 F1500', 2 * math.pi * 100 / 1500 * 60)
raw('G3 X100 Y0 I-100 J0 F1500', 2 * math.pi * 100 / 1500 * 60)
c('Meme cercle en 360 petits segments G1 (debit du planificateur et de la liaison serie)')
for i in range(361):
    a = 2 * math.pi * i / 360
    g('G1', feed=2000, X=100 * math.cos(a), Y=100 * math.sin(a))
c('Helice : rayon 30, 3 tours, descente de 30 mm')
g('G1', feed=1500, X=30, Y=0)
for k in range(1, 4):
    raw('G2 X30 Y0 Z%.3f I-30 J0 F1000' % (-10.0 * k), 2 * math.pi * 30 / 1000 * 60)
pos['Z'] = -30.0
g('G1', feed=1000, Z=0)
c('Arcs dans les plans XZ (G18) et YZ (G19), rayon 20')
g('G1', feed=1500, X=0, Y=0, Z=0)
raw('G18')
raw('G2 X40 Z0 I20 K0 F800', math.pi * 20 / 800 * 60)
raw('G2 X0 Z0 I-20 K0 F800', math.pi * 20 / 800 * 60)
raw('G19')
raw('G2 Y40 Z0 J20 K0 F800', math.pi * 20 / 800 * 60)
raw('G2 Y0 Z0 J-20 K0 F800', math.pi * 20 / 800 * 60)
raw('G17')
c('Mode relatif G91 : petit carre de 20 mm')
raw('G91')
for dx, dy in ((20, 0), (0, 20), (-20, 0), (0, -20)):
    raw('G1 X%d Y%d F1000' % (dx, dy), 20 / 1000 * 60)
raw('G90')
raw('G92.1')
pos.update(X=CX, Y=CY, Z=Z_TRAVAIL)

# ---------------------------------------------------------------------------
c()
c('=== 5. Repetabilite : retour au meme point apres des deplacements ===')
g('G53 G0', X=CX, Y=CY, Z=Z_TRAVAIL)
pause('REPERE : marquer la position de l\'outil (comparateur, papier, feutre).')
for x, y in ((X_MIN, Y_MIN), (X_MAX, Y_MAX), (X_MIN, Y_MAX), (X_MAX, Y_MIN)) * 3:
    g('G53 G0', X=x, Y=y)
g('G53 G0', Z=Z_HAUT)
g('G53 G0', Z=Z_TRAVAIL)
g('G53 G0', X=CX, Y=CY)
pause('CONTROLE : l\'outil doit revenir exactement sur le repere.')
c('Jeu (backlash) : approche du repere par les deux cotes, X puis Y')
for axis in ('X', 'Y'):
    base = CX if axis == 'X' else CY
    g('G53 G1', feed=300, **{axis: base - 2})
    g('G53 G1', feed=300, **{axis: base})
    pause('jeu %s : repere atteint par le cote negatif' % axis)
    g('G53 G1', feed=300, **{axis: base + 2})
    g('G53 G1', feed=300, **{axis: base})
    pause('jeu %s : repere atteint par le cote positif (ecart = jeu)' % axis)
c('Petits pas de 0,1 mm en X (resolution) : 10 pas aller puis retour')
for i in range(1, 11):
    g('G53 G1', feed=100, X=CX + 0.1 * i)
for i in range(9, -1, -1):
    g('G53 G1', feed=100, X=CX + 0.1 * i)

# ---------------------------------------------------------------------------
c()
c('=== 6. Broche (PWM sur M3) et sortie arrosage / LED (M8) ===')
g('G53 G0', Z=Z_HAUT)
pause('broche : verifier que la pince est serree et qu\'aucun outil ne touche. Continuer ?')
for s in (10000, 12500, 15000, 17500, 20000):  # tr/min (firmware : 20000 = 100 %, plancher 10000)
    raw('M3 S%d' % s)
    raw('G4 P3', 3)
raw('S12000')
raw('G4 P2', 2)
raw('M5')
raw('G4 P3', 3)
c('Sortie arrosage M8 (peut-etre la LED) : 5 s puis M9')
raw('M8')
raw('G4 P5', 5)
raw('M9')

# ---------------------------------------------------------------------------
c()
c('=== 7. Fin : retour au centre, Z en haut ===')
raw('M5 M9')
g('G53 G0', Z=Z_HAUT)
g('G53 G0', X=CX, Y=CY)
raw('M30')

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='ascii', newline='\n') as f:
    f.write('\n'.join(lines) + '\n')
n = sum(1 for l in lines if l and not l.startswith(';'))
print('OK -> %s : %d lignes de commande, duree estimee %.1f min (hors pauses et accelerations)'
      % (os.path.normpath(OUT), n, t_total[0] / 60))
