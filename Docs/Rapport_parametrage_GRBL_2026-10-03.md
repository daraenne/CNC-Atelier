# Rapport de paramétrage GRBL — 3 octobre 2026

Mise en service de la carte de commande de la CNC : identification, reflash du firmware, réglage des sens, des pas/mm, des vitesses et des accélérations.

**Résultat :** les 3 axes ont le bon sens, la bonne distance et des vitesses validées. Le firmware est modifié pour que l'axe Z soit piloté par les deux sorties moteur doublées de la carte.

---

## 1. Matériel

| Élément | Détail |
|---|---|
| Carte | Carte Grbl « tout-en-un » : ATmega328P intégré, USB CH340, 4 drivers type A4988, alimentation 12 V par jack. Photos : [carte/](carte/) |
| Connecteurs moteur | `X-MOT`, `Y-MOT`, `Y2-MOT`, `Z-MOT`. **`Y2-MOT` est câblé en dur en parallèle de `Y-MOT`** (mêmes signaux STEP/DIR, sans cavalier) |
| Micro-pas | 1/8, fixé par la carte (pas de cavaliers sous les drivers). Confirmé par la mesure |
| Vis | TR8x2 (pas de 2 mm, un filet) sur les 3 axes |
| Moteurs | Pas à pas 200 pas/tour. **Z = 2 moteurs**, Y = 1 moteur, X = 1 moteur |
| Broche (pas encore montée) | Moteur DC RS775 + coupleur 5 mm + pince ER11 |
| Fins de course | Pas encore montées : limites et homing désactivés |
| Liaison | USB, **COM5** (était COM4 avant un débranchement), 115200 bauds |

## 2. Problème de liaison série (résolu)

- Sur COM4, l'ouverture du port via l'API .NET `System.IO.Ports.SerialPort` échouait (« Un périphérique attaché au système ne fonctionne pas correctement »).
- En accès Win32 direct, la première écriture était interrompue (erreur 995), puis le CH340 **disparaissait du système**. La liaison USB décrochait, probablement à cause du reset de la carte (DTR) à l'ouverture.
- Après rebranchement (COM5), la liaison marche avec **pyserial en ouvrant le port DTR/RTS à False**, ce qui évite le reset. C'est ce que fait `Software/tools/grbl_send.py`.
- À retenir : si un logiciel (UGS, Candle…) fait décrocher la carte, chercher une option pour ne pas basculer DTR, vérifier le câble USB et allumer le 12 V avant de brancher l'USB.

## 3. État initial de la carte

- Firmware **Grbl 0.9j build 20160317** (3 axes seulement, pas de gestion d'un 4e axe).
- `$100-102 = 800` pas/mm (déjà correct), `$3=7` (les 3 axes inversés), vitesses de 1000/1000/600 mm/min, accélérations de 100/100/50 mm/s².
- Un décalage G54 parasite (Y -80,416, Z +5) : remis à zéro.
- Réglages complets d'origine : [`Software/config/grbl_settings_original.nc`](../Software/config/grbl_settings_original.nc)

## 4. Calcul des pas/mm

```
200 pas/tour × 8 (micro-pas 1/8) = 1600 pas/tour
1600 pas/tour ÷ 2 mm/tour (TR8x2)  = 800 pas/mm
```

## 5. Permutation des axes Y et Z (firmware)

**Constat :** la machine a besoin de 2 moteurs sur **Z** et d'un seul sur **Y**, mais la carte double l'axe **Y** en dur. Les deux moteurs Z étaient donc branchés sur `Y-MOT` et `Y2-MOT`, et le moteur Y sur `Z-MOT`. Grbl 0.9j n'a aucun réglage `$` pour réaffecter les axes.

**Solution retenue :** recompiler Grbl 0.9j (dernière révision, build 20160726, corrections de bugs uniquement) en permutant les broches STEP et DIR de Y et Z dans `grbl/cpu_map/cpu_map_atmega328p.h` :

| Signal | Origine | Modifié |
|---|---|---|
| `Y_STEP_BIT` | 3 (D3) | **4 (D4)** |
| `Z_STEP_BIT` | 4 (D4) | **3 (D3)** |
| `Y_DIRECTION_BIT` | 6 (D6) | **7 (D7)** |
| `Z_DIRECTION_BIT` | 7 (D7) | **6 (D6)** |

- Les **entrées de fins de course ne sont pas permutées** : l'entrée « limite Y » de la carte reste celle de l'axe Y logique.
- Correspondance finale : commande **X → `X-MOT`**, commande **Y → `Z-MOT`** (moteur Y), commande **Z → `Y-MOT` + `Y2-MOT`** (2 moteurs Z).

**Procédure suivie :**
1. Sauvegarde de la flash et de l'EEPROM d'origine via le bootloader (avrdude, `-c arduino -b 115200`) dans `Software/firmware/original_backup/`.
2. Compilation avec arduino-cli (carte `arduino:avr:uno`) : 29 594 octets (91 % de la flash).
3. Flash avec `-D` (sans effacement) : l'EEPROM et donc les réglages `$$` sont conservés. Vérification avrdude OK.
4. Contrôle : `$I` renvoie `[0.9j.20160726:]`, réglages intacts.

## 6. Tests de sens et de distance

Tous les tests sont en déplacement relatif (`G91`), avec aller, pause puis retour, pour rester près du point de départ (pas de butées montées).

| # | Test | Observation | Action |
|---|---|---|---|
| 1 | X +1 mm (firmware d'origine) | X pas encore câblé | — |
| 2 | Commande Z ±1 mm (firmware d'origine) | Le moteur Y physique bouge, bon sens | Constat de l'inversion Y/Z du câblage |
| 3 | Commande Y ±1 mm (firmware d'origine) | Les deux moteurs Z tournent **en sens opposé** (gauche descend, droite monte) | Les deux moteurs sont sur le même signal DIR : **inversion matérielle nécessaire** |
| 4 | Reflash du firmware swapYZ | — | — |
| 5 | Y ±1 mm | Bon sens | — |
| 6 | Z ±1 mm | Moteurs toujours opposés (première correction de câblage incorrecte) | **Bobines A et B permutées** sur un des moteurs Z |
| 7 | Z ±1 mm | Les deux **descendent** ensemble | `$3` : bit Z ajusté |
| 8 | Z ±1 mm avec `$3=7` | Les deux **montent** | ✅ Z validé |
| 9 | X +10 mm (X maintenant câblé) | Vers la droite, ≈ 10 mm au réglet | ✅ X validé |
| 10 | Y +10 mm | ≈ 10 mm, mais l'**outil vient vers l'opérateur** (portique mobile) | `$3=5` (bit Y retiré) |
| 11 | Y +5 mm avec `$3=5` | L'outil s'éloigne de l'opérateur | ✅ Y validé |
| 12 | Z +10 mm | ≈ 10 mm, les deux côtés montent de la même hauteur | ✅ Z validé, 800 pas/mm confirmé |

**Rappel sur l'inversion d'un moteur pas à pas :** permuter les deux fils d'**une** bobine (1↔2), ou permuter les deux bobines entre elles (1-2 ↔ 3-4). Retourner le connecteur bout pour bout (1↔4, 2↔3) **ne change pas** le sens.

## 7. Tests de vitesse et d'accélération (à vide)

Allers-retours entre -10 et +10 mm, broche **non montée** et axe X pas encore porté par Z.

| Axe | Vitesse testée | Résultat | Accélération testée | Résultat |
|---|---|---|---|---|
| X | 1000 → 1500 → 2000 → 2500 → 3000 mm/min (accel 200) | Propre jusqu'à 3000 | 300 → 500 → 800 mm/s² à 2500 mm/min | Propre jusqu'à 800 |
| Y | 1000 → 3000 mm/min (accel 200) | Propre jusqu'à 3000 | 300 → 500 → 800 mm/s² à 2500 mm/min | Propre jusqu'à 800 |
| Z | 600 → 1000 → 1500 → 2000 → 2500 mm/min (accel 100) | Propre jusqu'à 2500 | 200 → 300 → 500 mm/s² à 1500 mm/min | Propre jusqu'à 500, côtés restés alignés |

**Limite de vitesse :** à 800 pas/mm, 3000 mm/min = 40 000 pas/s. Grbl sur ATmega328P n'est fiable que jusqu'à environ 30 000 pas/s. Le plafond de **2500 mm/min (≈ 33 kpas/s)** vient donc de la carte, pas des moteurs.

## 8. Réglages finaux

| Paramètre | X | Y | Z | Justification |
|---|---|---|---|---|
| Pas/mm `$100-102` | 800 | 800 | 800 | Calcul et mesure |
| Vitesse max `$110-112` | 2500 | 2500 | 1500 | Limite de la carte ; Z avec marge car il soulève X et la broche |
| Accélération `$120-122` | 400 | 300 | 200 | Environ 50 % de la valeur validée à vide (charge à venir) |
| Inversion de direction `$3` | 5 (X + Z) | | | Tests 8 et 11 |
| `$1` (délai de mise en veille) | 255 | | | Moteurs toujours alimentés, sinon Z descend sous son poids |
| `$20/$21/$22` | 0 / 0 / 0 | | | Fins de course pas encore montées |
| Courses `$130-132` | 200 | 200 | 200 | Valeurs par défaut, **à mesurer** |

Fichier de restauration : [`Software/config/grbl_settings.nc`](../Software/config/grbl_settings.nc). Copie brute de `$$` : `Software/config/reglages_2026-10-03_dump.txt`.

## 9. Reste à faire

1. **Broche montée et X porté par Z :** refaire les tests d'accélération, surtout sur Z, et réajuster `$120-122`.
2. **Fins de course :** câbler, régler `$5` (inversion des entrées) si besoin, puis activer `$22` (homing), `$23` (sens du homing), `$21` (limites matérielles), `$20` (limites logicielles) et mesurer les courses `$130-132`.
3. Option : passer à Grbl 1.1h (jog, mode laser, meilleurs messages), en reportant la permutation Y/Z. Attention, quelques broches (limite Z, broche) changent de place entre 0.9 et 1.1.

## 10. Fins de course (après-midi du 3 octobre)

### Recherche des entrées

- Les pastilles `SWA` `SWB` `SWC` `GND` `5V` ne sont **pas** des entrées de fins de course. Relier SWA/SWB/SWC à GND ne change pas l'état `Lim`. C'est le sélecteur de recopie du 4e driver (cavalier jaune).
- Au multimètre sur l'ATmega328P (TQFP-32, datasheet dans `Docs/`) :
  - **PB1 (D9, patte 13, fin de course X) : reliée au +5 V (0,13 Ω)** ;
  - **PB2 (D10, patte 14, fin de course Y) : reliée au +5 V** ;
  - **PB4 (D12, patte 16, fin de course Z) : résistance de rappel 10 kΩ (`RA4`) vers le +5 V.** C'est la seule entrée utilisable.
- PB4 est accessible sur la **pastille 5** de la rangée de 6 pastilles non équipées au dos. Pastille 1 (carrée) = +5 V, pastille 6 = PB3 (PWM broche).
- Validation : pastille 5 reliée à GND → `Lim:100` (entrée Z), avec `$10=19` et l'outil `Software/tools/grbl_watch_limits.py`.

### Firmware `grbl-0.9j-swapYZ-limPB4`

Le `config.h` de Grbl prévoit lui-même le partage d'une broche, si chaque axe est référencé dans un cycle séparé.

| Fichier | Modification |
|---|---|
| `cpu_map/cpu_map_atmega328p.h` | `X_LIMIT_BIT`, `Y_LIMIT_BIT`, `Z_LIMIT_BIT` = 4 (PB4 partagée) |
| `config.h` | `HOMING_CYCLE_0` = Z, `HOMING_CYCLE_1` = X, `HOMING_CYCLE_2` = Y (un axe par cycle) |
| `config.h` | `LIMITS_TWO_SWITCHES_ON_AXES` activé : refuse le homing si un capteur est déjà déclenché, sinon il serait attribué au mauvais axe |

Compilé (29 604 octets), flashé et vérifié. Réglages EEPROM conservés. Archive : `Software/firmware/grbl-0.9j-swapYZ-limPB4/`.

### Capteurs H206

- Fourches optiques alimentées en 5 V : **5 V fourche libre, 0 V fourche obstruée.** C'est le bon sens pour une broche commune : un capteur à 0 V suffit à tirer la ligne vers le bas, et `$5=0` convient.
- Comparateur à 5 pattes (marquage `C14F`) testé en **push-pull** (la sortie fournit activement le 5 V). **Des diodes sont donc obligatoires** pour relier les trois sorties :

```
Module X  DO ──|◄── ┐
Module Y  DO ──|◄── ┼──── pastille 5 (PB4)
Module Z  DO ──|◄── ┘
        (cathode/bague côté module ; Schottky BAT85/1N5819 idéal, 1N4148/1N400x acceptable)
```

- Capteurs à monter côté **+** sur les trois axes (Z en haut) : `$23=0`.

### Test de homing (un seul capteur tenu à la main)

Réglages bridés pour le test : `$130-132` = 4/4/8 mm, `$25=150`, `$24=30`, `$26=1500` ms (pour avoir le temps de dégager la fourche à la main), `$27=1`.

| Essai | Résultat | Cause |
|---|---|---|
| 1 (`$23=4`, Z vers le bas) | `ALARM: Homing fail` après 6 mm | Fourche non obstruée. Décision : capteur Z en haut |
| 2 (`$23=0`) | Échec à la remontée lente | Première approche détectée, deuxième obstruction oubliée |
| 3 (`$23=0`) | ✅ `$H` → `ok`, position machine **-1 / -1 / -1** | Z, X puis Y référencés, recul de 1 mm |

Après le test : `$22=0` (sinon alarme à chaque démarrage tant que les capteurs ne sont pas montés), `$130-132=200`, `$24=50`, `$25=500`, `$26=25`.

**Reste à faire :** monter les capteurs et les diodes, refaire un `$H` à vitesse réduite, mesurer les courses réelles (`$130-132`), puis activer `$22=1`, `$21=1` et `$20=1`.

## 11. Outils

Voir le [`README.md`](../README.md) du dépôt pour l'arborescence et les commandes (compilation, flash, sauvegarde, restauration, envoi des réglages).
