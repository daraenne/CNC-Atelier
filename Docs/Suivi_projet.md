# Suivi du projet CNC

Sujets ouverts, décisions prises et prochaines étapes. Chaque sujet peut faire l'objet d'une session séparée. Mettre à jour ce fichier à la fin de chaque session.

## 1. Remplacement des moteurs (NEMA 14 → NEMA 17) : en cours

- **Problème** : pertes de pas sous effort « important ». Le NEMA 14 actuel fait 0,06 N·m, soit ≈ 55 N de poussée avec la TR8x2.
- **Choix** : **17HS4401S-T8x2** (40 mm, 0,40 N·m, 1,7 A, ≈ 1,5 Ω, ≈ 2,8 mH), vis TR8 **avance 2 mm** (variante explicitement choisie parmi 2/4/8 mm), écrou POM, câble 1 m. **350 mm pour X/Y, 250 mm pour Z** (mesuré sur la machine, suffisant). Poussée attendue ≈ 260 N à 1,16 A.
- TR8x8 écartée : vis réversible, Z redescendrait seul moteurs coupés ; résolution 5 µm acceptable mais inutile.
- **Plaques moteur NEMA 17 à dessiner** : trous M3 à 31 mm d'entraxe, centrage Ø 22 mm × 2 mm, passage de vis ≥ Ø 10 mm. Matière : PA12-CF imprimé, ou alu 6061-T6 de 8 mm (plat 8 × 90 × 500 ou plaque 200 × 200 × 8 ; vérifier la variante « 8 mm »).
- **Interférences vérifiées dans `Meca/Assemblage1.STEP`** (NEMA 17 de 42,3 × 42,3 × 40 placé à la place des NEMA 14) :
  - Y : libre ;
  - Z (côté du `Support Axe Z` présent dans le modèle) : **conflit important avec `Support Axe Z`**, à agrandir d'environ 4 mm sur le côté et 5 mm vers l'arrière, plus du jeu. Le second `Support Axe Z` n'existe pas dans le modèle : l'autre moteur Z aura sans doute le même conflit ;
  - X : léger contact avec `SupportAxeX` (coin de ≈ 1,6 × 4,8 mm, chanfrein suffisant) ; moins de 2 mm de jeu avec la base et le chariot du module Z.
  - Script de vérification : place une boîte NEMA 17 à chaque moteur et fait l'intersection gmsh avec les autres solides (à refaire avec les nouvelles plaques une fois le STEP exporté).
- Après montage : vérifier qu'un tour = 2 mm (`$100-102` restent à 800), vérifier la température des drivers et moteurs, refaire les essais d'accélération.

## 2. Drivers : TMC2209 montés le 2026-11-11

- DRV8825 montés le 2026-11-06, Vref fixe 0,58 V = 1,16 A crête (pont de résistances).
- **2026-11-10 : les DRV8825 sont en 1/16 sur cette carte, pas en 1/8** (100 mm demandés → 50 mm réels sur les 3 axes ; 1600 pas = ½ tour ; essai à 3200 pas/mm : 50 → 100 mm). Corrigé en logiciel : `$100-102=1600`, vitesses max 1200/1200/750 mm/min (limite de pas/s), accélérations 200/150/100 mm/s². Mesures à 50 mm validées.
- (DRV8825, obsolète) Pour retrouver 2500 mm/min : remettre la carte en 1/8 (niveaux M0/M1/M2 à mesurer au multimètre sur un support de driver ; DRV8825 1/8 = H/H/L, 1/16 = L/L/H) puis revenir à `$100-102=800`. Accélérations à réévaluer (réduites lors de l'essai, pas de mesure de pertes de pas).
- (DRV8825, obsolète) dissipateur commun 70 × 22 × 6 mm + **ventilateur 40-60 mm** (24 V sur le 19 V, ou 12 V avec un convertisseur ; pas sur le 5 V de la carte).
- **2026-11-11 : TMC2209 reçus** (TwoTrees « TMC2209 V2.0 », puce TMC2209-LA vérifiée, Rsense R110 → I eff ≈ Vref × 0,71, Vref visée ≈ 1,15 V ; photos `Docs/cartes/driver_TMC2209_TwoTrees_*.jpg`). Pas de sérigraphie des broches. GND aux mêmes positions que sur les DRV8825 (broches 1 et 7 vues du dessus, pastille carrée = VM), aucune broche de signal à la masse. **Montés le 2026-11-11** : sens inversé par rapport aux DRV8825 → `$3=2` ; micro-pas mesuré **1/8** → `$100-102=800`, vitesses 2500/2500/1500, accélérations 400/300/200 (réglages d'avant les DRV8825). Configuration vérifiée par `$$`. **Vref mesurée à 1,15 V sur les 4 drivers.** Homing OK et **test des 50 mm validé sur les 3 axes** (1/8 confirmé).
- **Essai d'accélération du 2026-11-11, à vide (TMC2209, stealthChop)** : 8 allers-retours par axe à la vitesse max (X/Y 2500 mm/min sur 200 mm, Z 1500 mm/min entre -10 et -90) avec 400/300/200 mm/s². Point de déclenchement des capteurs mesuré avant/après au 0,02 mm : **écart nul sur les 3 axes, aucun pas perdu**. Outil : `python Software/tools/grbl_accel_test.py` (coupe `$20/$21` pendant le test puis les remet).
- **À faire** : refaire l'essai sous charge (usinage réel) et après le cadre de rigidification, surveiller la température, ventilateur.
- **Réalisé le 2026-11-11 (voir plus haut), en mode autonome, sans spreadCycle.** Note d'origine : **TMC2209** (+45 % de couple, car la Vref fixe un courant efficace, plus doux). Conditions : module permettant de forcer **spreadCycle** (stealthChop décroche sous charge), **couper MS1/MS2** pour revenir en 1/8 (sinon 1/16), vérifier le brochage de la position MS3. Limite de 28 V. À envisager seulement si des pas se perdent encore avec les NEMA 17.
- Option : TB6600 externes (réglables à 1,5 A, isolés, jusqu'à 42 V) via les headers des drivers. Intérêt surtout avec une alimentation 36 V ; dans ce cas micro-pas 1/4 et `$100-102=400` (fréquence d'entrée inconnue, peut-être limitée à 20 kHz).

## 3. Rigidité mécanique : à faire

- Cadre de rigidification (fortes vibrations aux accélérations quand Z est en haut, test du 2026-10-07), puis refaire les essais d'accélération.
- Support d'axe X : bras de 12,5 mm, flèche ≈ 0,3 mm sous 30 N. Ajouter une nervure ou épaissir à 20-25 mm, congé ≥ 5 mm (et chanfrein pour le NEMA 17, voir §1).
- Supports de l'axe Z : rigidité à revoir (et dégagement NEMA 17).

## 4. FAO et usinage : à démarrer

- SOLIDWORKS CAM (offre Makers) ou SolidCAM Maker. Vérifier le post-processeur (pas de `G81`/`G83`, `M6`, `G43`, `G91.1`). Faire relire le premier G-code généré.
- Usage principal : **gravure à haute vitesse** (V-bit, 15 000-20 000 tr/min, zéro Z au palpeur, carte des hauteurs dans Candle/bCNC si la pièce est conductrice).
- **Surfaçage du plateau (2026-11-12)** : `Software/gcode/surfacage_plateau.nc`, généré par `python Software/tools/make_surfacage_gcode.py` (options `--profondeur`, `--passe`, `--feed`, `--rpm`, `--recouvrement`, `--marge-xmax`). Fraise D30, palpage Z sur l'équerre de 5 mm au centre (G92, plateau = Z0), contour à blanc à Z+1, puis allers-retours en Y. X de -294 (validé) à -5 (à X=0 la fraise touche les rebords). Fraise réelle : **D32 2 dents** (cncfraises FAS630, queue 6 mm, recouvrement conseillé 80 %). **Fait le 2026-11-12 sur le plateau MDF** à F600 S12000, pas 14,4 mm (2 × 0,25 mm) : résultat jugé suffisant mais trop lent (0,025 mm/dent, la fraise frotte). Nouveaux défauts : **F1500 S10000 (0,075 mm/dent), pas ≈ 22 mm**, ≈ 8 min ; essayer F2000 (0,1 mm/dent) si ça passe sans perte de pas. Pas encore essayés.
- **Aspiration : rien de prévu sur la machine** (surfaçage du 2026-11-12 fait avec un aspirateur tenu à la main). À faire : sabot d'aspiration (dust shoe) autour de la broche RS775, en PA12-CF, brosse et raccord pour le tuyau de l'aspirateur, à adapter à la course Z et au dégagement de la fraise D32.
- Option : version de `test_cnc_complet.nc` sans `M0` pour Candle.
- Option : remettre G54 à zéro (`G10 L2 P1 X0 Y0 Z0`).

## 5. Électronique divers

- Remplacer le LMV358 du TinkerKit (LMV358IDGKR commandés).
- Si des fausses alarmes de fins de course reviennent : filtre RC à l'entrée (1 kΩ en série + 100 nF sur la pastille 5), découplage des H206, câbles torsadés. `$27` (dégagement de 1 mm) à augmenter si un drapeau reste en bord de faisceau.
- Option : firmware de test qui compte les fronts sur PB4 (mesure exacte des parasites).

## 6. Refonte de la machine et de la commande : en cours (décidé le 2026-12-11)

- **Projet** : transformation lourde inspirée du HTMCNC (howtomechatronics.com) : NEMA 23, rails HGR15/HGN15, vis à billes SFU1605, broche **HTZ80-1.5-ER11** (1,5 kW, refroidie à l'eau, avec pompe) sur VFD **HLTNC 1.5S1** (déjà achetés). Les sections 1 à 3 (NEMA 17, rigidité de l'ancienne structure) deviennent probablement caduques.
- **Étapes** : (1) montage provisoire avec les TMC2209 (courant réel max ≈ 1,2-1,4 A, Vref ≈ 1,7-2,0 V, pas 2 A ; à vide, < 1000 mm/min) pour valider commandes, sens, homing et broche ; (2) **DM556** (à acheter) en 36-48 V, micro-pas 1/4 → 160 pas/mm sur SFU1605, `STEP_PULSE_DELAY` ≈ 5 µs dans Grbl.
- **Parasites (VFD)** : Pi dans le boîtier près de l'Uno, câble USB court + ferrites, fins de course isolées par optocoupleurs, câble broche blindé relié à la terre côté VFD, arrêt d'urgence câblé en dur. Pompe : voir la ligne VFD.
- **VFD (2026-12-11)** : le HS320-1.5S1 n'a **pas de RS485** (seule la série HS321 en a) → commande par bornier : D13 → optocoupleur → X1 (marche), PWM D11 → module PWM → 0-10 V isolé → AVI. **Pompe toujours en marche quand la machine est sous tension** (plus simple et plus sûr que de l'asservir à la broche). Paramètres, câblage et procédure d'essai : `Docs/VFD et Broche 1.5kW/Parametrage_HS320_broche.md`. Firmware : branche `vfd` sur la Pi (compilée, non flashée), `$30=24000`, `$31=6000`. Broche : 220 V, 6 A, 400 Hz, 24 000 tr/min (F9.02 = 6,0). Reste à faire : confirmer D13/PB5 sur la pastille 4 au dos (continuité avec la patte 17), acheter le module 0-10 V isolé, un optocoupleur PC817 et le câble blindé.
- **2026-12-11, Pi 4 prête** : Raspberry Pi OS Lite 64 bits, `ssh cnc` (10.42.0.10 sur le Wi-Fi `Atelier_pi`), Node.js 20, **CNCjs 1.14.2** en service `cncjs.service` sur **http://10.42.0.10:8000**, dossier surveillé `/home/pi/gcode`. À faire : tester avec la carte Grbl actuelle en USB sur la Pi, puis Grbl 1.1h (avec les modifications Y/Z et fins de course sur PB4) sur la carte actuelle ou l'Uno.
- **2026-12-11, Grbl 1.1h flashé depuis la Pi 4** (flash vérifié, réglages par défaut machine OK, G54 = 0, sauvegarde 0.9j `~/cnc/sauvegardes/2026-12-11_220900` ; homing 1.1h à valider) : `~/cnc/grbl-1.1h` (git, branche `atelier`, commit c65b257), 31 032 / 32 256 octets. Port des modifications 0.9j (Y/Z permutés, fins de course sur PB4, homing Z/X/Y, anti-rebond, plancher PWM 26 via `$31=2000`, rampe 3 s) sous l'option `CNC_CARTE_TOUT_EN_UN`, et réglages machine compilés comme valeurs par défaut. Le passage à 1.1h efface l'EEPROM (nouvelle version des réglages) : les bons réglages reviennent seuls, G54 repasse à 0. Retour possible : `./grbl.sh flash-0.9j` + `restore-eeprom`.
- **2026-12-11, incident Z en butée haute (2 fois) sous Grbl 1.1h** : premier homing Z OK puis X raté (drapeau X, corrigé), second homing : Z ne s'arrête pas (constat visuel). Diagnostic : 3 fourches vues (`$21=0`, `Pn:`), Grbl 1.1h se fige après une alarme Hard limit jusqu'à un reset ; homing bridé depuis 4 mm et depuis 1 mm sous la fourche Z : Z s'arrête bien ; **homing complet depuis la Pi OK** (-299 / -1 / -1, 10 s). Cause du second échec non reproduite (hypothèses : séquence CNCjs après l'alarme, ou `$X` + montée avec Z déjà dans sa fourche). **Homing depuis CNCjs OK et deux côtés de Z alignés (vérifiés le 2026-12-11)** : Grbl 1.1h validé sur la carte actuelle.
