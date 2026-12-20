# Variateur HLTNC HS320-1.5S1 + broche HTZ80-1.5-ER11 : paramétrage, câblage, firmware

Rédigé le 2026-12-11, **mis à jour le 2026-12-14 : la commande passe sur la Mega ADK (grbl-Mega-5X)**, la carte tout-en-un (ATmega328P) n'est plus utilisée. Sources : plaque du variateur (`Capture d’écran 2026-12-11 224826.png`), notice papier scannée (non publiée, voir [`Docs/Fiches_techniques.md`](../Fiches_techniques.md) ; l'OCR de la version allégée est approximatif sur les tableaux). Les numéros de page ci-dessous sont ceux de la notice (en bas de page, « n / 45 »).

## 1. Matériel

| Élément | Caractéristiques |
|---|---|
| Variateur HS320-1.5S1-220V | Entrée monophasée 200-240 V. Sortie triphasée 0-240 V, 0-400 Hz, 7,0 A. **Pas de RS485/Modbus** : seule la série HS321 en a. Commande donc par bornier : marche (X1) + consigne 0-10 V (AVI). |
| Broche HTZ80-1.5-ER11 | 1,5 kW, 220 V, refroidie à eau. Plaque (photo `Capture d’écran 2026-12-11 233621.png`) : **220 V, 1,5 kW, 6 A, 400 Hz, 24 000 tr/min**. 2 pôles : 100 Hz = 6 000 tr/min. |
| Pompe à eau | Refroidissement de la broche. Une broche à eau ne doit jamais tourner sans circulation. |

## 2. Principe retenu

```
 Mega ADK (grbl-Mega-5X)              Variateur HS320                 Broche HTZ80
 D4 (marche) ──► 4N35 n° 1 ──────► X1 ─┐                           U ─┐
                                  GND ┘ (X1 à GND = marche avant)   V ─┼─ câble 4 fils blindé
 D8 (PWM 244 Hz) ─► 4N35 n° 2 + filtre RC, alimenté par +10V ─► AVI W ─┘  + PE (blindage au PE côté variateur)
                                                                    PE ────
```

- `M3 S12000` : Grbl met D4 à 1 (X1 fermé, le variateur démarre) et la sortie PWM à 50 %. Le convertisseur à 4N35 donne alors environ la moitié de sa tension maximale sur AVI, soit 200 Hz = 12 000 tr/min une fois étalonné (F6.01, voir §7).
- `M5` ou `S0` : D4 à 0. Le variateur ralentit jusqu'à l'arrêt (rampe F0.13).
- Le variateur fait lui-même ses rampes. Après chaque changement de vitesse, Grbl attend la fin de la rampe avant de continuer (voir §5).
- Sens unique : la marche arrière est interdite dans le variateur (F0.14 = 2). `M4` fait la même chose que `M3`.

## 3. Bornier du HS320 (notice p. 5-6)

| Borne | Rôle |
|---|---|
| R/L, S/N (ou T/N) | Secteur 230 V monophasé |
| U, V, W, PE | Moteur (broche) |
| P+, PB | Résistance de freinage externe (option, non fournie ; voir F1.11). **Laisser libres. Ne jamais les relier entre elles ni à autre chose** : ce sont les bornes du bus continu (≈ 310 V) |
| X1…X5 | Entrées logiques, actives quand elles sont reliées à GND (logique NPN). Par défaut : X1 = marche avant, X2 = marche arrière, X3/X4 = multi-vitesses, X5 = réarmement défaut |
| GND | Commun des entrées et de l'analogique (deux bornes GND) |
| AVI | Consigne 0-10 V |
| +10V | Sortie 10 V, 10 mA max (pour un potentiomètre ; **ne pas** s'en servir pour alimenter le module) |
| ACI | Consigne 4-20 mA (inutilisée) |
| AO1 | Sortie analogique (F6.10), inutilisée |
| TA / TB / TC | Relais (fonction F5.07), 250 VAC 3 A / 24 VDC 2 A. **La notice ne dit pas quel contact est NO ou NC : vérifier au multimètre, variateur hors tension puis sous tension.** |

## 4. Paramètres du variateur

À saisir dans cet ordre (la fréquence maximale avant les limites). Si un réglage est refusé (affichage qui clignote ou valeur bloquée), vérifier F0.15 (mot de passe) et F0.19 (nombre de décimales de la fréquence).

| Paramètre | Défaut | Réglage | Pourquoi |
|---|---|---|---|
| F0.17 | 0 | **1** (une fois, au début) | Retour aux réglages d'usine (hors moteur), pour partir d'un état connu |
| F0.01 | 0 | **0** | Commande V/F (le mode simple, adapté à une broche) |
| F0.08 | 50,00 Hz | **400,00** | Fréquence maximale = 24 000 tr/min. **Le défaut de 50 Hz ferait tourner la broche bien trop lentement, voire la ferait chauffer** |
| F0.09 | 50,00 Hz | **400,00** | Fréquence haute (≤ F0.08) |
| F0.10 | 0,00 Hz | **0,00** | Fréquence basse laissée à 0 : c'est Grbl qui impose le plancher de 6 000 tr/min ($31). Avec un plancher dans le variateur, la broche ne partirait qu'à mi-rampe et Grbl reprendrait la main trop tôt |
| F0.11 | — | **0** | Sous la fréquence basse : vitesse nulle (jamais « tourner au plancher » sans consigne) |
| F0.12 | 10,0 s | **8,0** | Accélération de 0 à F0.08 (400 Hz). 6 à 8 s est courant pour une broche de 1,5 kW. En cas de changement, modifier aussi `SPINDLE_RAMP_TIME_MS` (F0.12 + 1 s) |
| F0.13 | 10,0 s | **12,0** | Décélération de 400 Hz à 0. Plus lente que l'accélération : aucune résistance de freinage n'est branchée sur P+/PB, donc une décélération trop rapide donne un défaut de surtension (OU). Raccourcir seulement si aucun défaut n'apparaît |
| F0.14 | 0 | **2** | Marche arrière interdite |
| F1.00 | 0 | **0** | Courbe V/F linéaire |
| F1.03 | (selon modèle) | **8 kHz** | Fréquence de découpage : plus haute = broche plus silencieuse et moins de vibration, mais variateur un peu plus chaud. Ne pas dépasser 10 kHz sans ventilation correcte |
| F3.05 | 0 | **0** | Arrêt en suivant la rampe F0.13 |
| F3.16 | 1 | **1** | La touche STOP du clavier reste active même en commande par bornier |
| F9.00 | — | **1,5** | Puissance nominale (kW) |
| F9.01 | — | **220** | Tension nominale (V) |
| F9.02 | — | **6,0** | Courant nominal de la plaque (6 A). Sert à la protection contre les surcharges (FA.00) |
| F9.03 | 1430 | **24000** (s'affiche « 2400 », confirmé par Fb.00 = 5) | Vitesse nominale (tr/min). L'afficheur n'a que 4 chiffres : en maintenant ▲, il passe de 9999 à « 1000 » sans point (= 10 000), puis la saisie continue jusqu'à « 2400 ». Saisi ainsi le 2026-12-14. En V/F, ce paramètre ne sert qu'au moniteur de vitesse d-05 (la compensation du glissement est dans le groupe F2, commande vectorielle) |
| F9.04 | 50 Hz | **400** | Fréquence nominale. **Indispensable** : avec 50 Hz, la tension serait déjà à 220 V à 50 Hz et la broche saturerait |
| — | — | — | *Tant que les essais au clavier ne sont pas faits (§7), laisser F0.02 = 0 et F0.03 = 4 (marche au clavier, vitesse au potentiomètre).* |
| F0.02 | 0 | **1** | Marche par le bornier (X1) |
| F0.03 | 4 | **2** | Consigne de fréquence par AVI (0-10 V) |
| F5.00 | 0 | **0** | Commande deux fils, mode 1 (X1 fermé = marche) |
| F5.01 | 0 | **0** | Si X1 est déjà fermé à la mise sous tension, le variateur **ne démarre pas** (sécurité) |
| F5.02 | 3 | **3** | X1 = marche avant |
| F5.03 | 4 | **0** | X2 sans fonction (ne pas laisser la marche arrière câblable) ; 0 = « No function » (p. 20) |
| F5.06 | 8 | **8** | X5 = réarmement d'un défaut (bouton facultatif entre X5 et GND) |
| F5.07 | 5 | **5** | Relais = défaut (réservé à un usage futur, voir §6) |
| F6.00 / F6.01 | 0 % / 100 % | **0 % / 70,5 %** (7,05 V mesurés à S24000 le 2026-12-14) | AVI : tension basse / haute, en % de 10 V. F6.01 se règle à l'étalonnage (§7) : tension lue sur d-06 à `S24000`, par exemple 9,2 V → 92 % |
| F6.02 / F6.03 | 0 % / 100 % | **0 % / 100 %** | 0 V = 0 Hz, 10 V = F0.08 = 400 Hz |
| F6.08 | 0,1 s | **0,1** | Filtrage de l'entrée AVI |
| Fb.00 | 0 | **5** | Affichage en marche : vitesse (d-05) au lieu de la fréquence (d-00). L'afficheur montre 0 à 9999 tr/min, puis passe en dizaines (« 1000 » = 10 000, « 2400 » = 24 000). Vérifié le 2026-12-14 sans broche : 0 → « 2400 » à 400 Hz, ce qui confirme F9.03 = 24 000 en mémoire |

Correspondance obtenue (linéaire) : **1 V = 40 Hz = 2 400 tr/min** ; S6000 = 2,5 V = 100 Hz ; S12000 = 5 V = 200 Hz ; S24000 = 10 V = 400 Hz.

## 5. Firmware Grbl (Mega ADK)

**grbl-Mega-5X 1.2i** (fork de Grbl 1.1 pour ATmega2560, reconnu comme du Grbl par CNCjs), dépôt `~/cnc/grbl-mega-5x` sur la Pi, branche `atelier` (commit `1310557` flashé le 2026-12-14, 35 836 octets ; puis `eadab25` = PWM à 244 Hz, puis **`1a9dba9` = correction de courbe, flashé le 2026-12-14**, 35 872 octets), géré par `~/cnc/mega.sh` (`build`, `backup`, `flash`, `settings`, `etat`, `envoie`). Programme d'origine de la carte : `Software/firmware/backups/mega_adk_origine_2026-12-14/` sur le PC.

| Option | Valeur | Effet |
|---|---|---|
| Axes | `N_AXIS 4`, axe 4 nommé `Y` | 2ᵉ moteur Y (Y2) sur sa propre sortie, avec sa propre fourche. Les rapports n'affichent que X, Y, Z (`REPORT_VALUE_FOR_AXIS_NAME_ONCE`) |
| Homing | Z, puis X, puis Y + Y2 ensemble | Chaque moteur Y s'arrête sur sa fourche : le portique est remis d'équerre |
| Sortie broche | Marche **D4**, PWM **D8** (**244 Hz** depuis `eadab25`, 10 bits ; 1,95 kHz avant) | `SPINDLE_ENABLE_OFF_WITH_ZERO_SPEED` : `S0` coupe aussi la marche |
| `SPINDLE_PWM_MIN_VALUE` + `ENABLE_PIECEWISE_LINEAR_SPINDLE` | 206 (sur 1024), 4 segments | Corrige la courbe du convertisseur à 4N35 pour que la tension AVI soit proportionnelle à S (modèle et constantes dans `config.h`) |
| Attente des rampes | `SPINDLE_SPINUP_TIME_MS 8000`, `SPINDLE_SPINDOWN_TIME_MS 12000`, marge 3000 | Après un changement de vitesse, Grbl attend la part de rampe correspondante + 3 s (stabilisation du filtre 100 µF). À garder égal à F0.12 / F0.13 |
| `$30` / `$31` | 24000 / 6000 | Tout S non nul inférieur à 6000 est ramené à 6000 (100 Hz, plancher d'une broche à eau) |
| `$20` / `$21` / `$22` | 0 / 0 / 0 | Banc d'essai sans fins de course : à remettre à 1 une fois les fourches câblées |

Vérifié à vide le 2026-12-14 (rien de branché sur la carte) : `M3 S12000` rend la main en 5,2 s (4 s de rampe + 1 s), `S24000` → `S6000` en 10 s, `M5` depuis S6000 en 4 s, `M3 S3000` est relevé à 6000, `S0` coupe la marche.

Réglages de banc : `~/cnc/reglages/mega_5x.nc` (`./mega.sh settings`). Les réglages des axes ($100-133) sont encore les valeurs par défaut (400 pas/mm…) : à refaire avec la mécanique (NEMA23, SFU1605, micro-pas des DM556).

À noter :

- `M5` attend aussi la décélération (jusqu'à 13 s depuis 24 000 tr/min). En revanche, un reset, une alarme ou l'arrêt d'urgence coupent la marche sans attendre, et la broche ralentit encore pendant 12 s.
- Au démarrage de la carte, D4 et D8 sont à 0 : le variateur ne reçoit ni marche ni consigne. Et F5.01 = 0 empêche de toute façon un démarrage si X1 était fermé à la mise sous tension.

### Étalonnage de la consigne (2026-12-14)

Mesures au multimètre (HO102S) sur AVI, variateur branché, broche débranchée, 8 s de stabilisation par palier :

| PWM | Avant correction | S | Après correction | Vitesse correspondante (7,05 V = 400 Hz) |
|---|---|---|---|---|
| 100 % | 7,049 V | 24000 | 7,048 V | 23 993 (−0,03 %) |
| 87,5 % | 6,388 V | 21000 | 6,215 V | 21 157 (+0,75 %) |
| 75 % | 5,640 V | 18000 | 5,294 V | 18 022 (+0,12 %) |
| 62,5 % | 4,850 V | 15000 | 4,417 V | 15 037 (+0,25 %) |
| 50 % | 4,011 V | 12000 | 3,531 V | 12 020 (+0,17 %) |
| 37,5 % | 3,120 V | 9000 | 2,653 V | 9 031 (+0,35 %) |
| — | — | 7500 | 2,225 V | 7 574 (+0,99 %) |
| 25 % | 2,173 V | 6000 | 1,785 V | 6 078 (+1,30 %) |

Le maximum n'est que de 7,05 V : l'entrée AVI charge la 10 kΩ (environ 27 kΩ équivalents). D'où F6.01 = 70,5 %. Erreur après correction : ±1,3 % au pire (bas de plage), ±0,8 % au-dessus de 9 000 tr/min. Modèle, calcul des constantes du firmware et graphiques : notebook [`Calibration_0-10V.ipynb`](Calibration_0-10V.ipynb).

## 6. Câblage

### 6.1 Puissance

- Secteur → **disjoncteur ou fusible** (10 A courbe C, ou ce que recommande la notice) → R/L et S/N du variateur. Terre → PE.
- Variateur U, V, W, PE → broche, par un **câble 4 conducteurs blindé** (4 × 1,0 mm² ou plus). Côté variateur, le blindage va au PE ; côté broche, il n'est pas relié (ou passe par la fiche, selon le connecteur). Prise aviation de la broche : en général 1-2-3 = U-V-W et 4 = terre. **À vérifier au multimètre** : quelques ohms entre 1, 2 et 3, et la broche 4 reliée au corps.
- **Mesures de la broche (2026-12-14)** : bobinages 1-2, 2-3, 1-3 = **3 Ω chacun**, broches 1 à 4 isolées du corps. **La broche 4 n'est reliée à rien** (le schéma du vendeur ne montre aucune terre). L'embase métallique du connecteur, elle, est reliée au corps. **Terre retenue** : cosse à œillet sous une vis de l'embase (vérifier 0 Ω vis ↔ arbre), fil vert et jaune ≥ 1 mm² le long du câble jusqu'au **domino de terre** près du variateur (terre secteur + PE du variateur + blindage). Ne pas compter sur le seul contact fiche/embase. Contrôle : arbre de la broche ↔ terre de la fiche secteur ≈ 0 Ω, tout débranché.
- **Câblage réel de la fiche (2026-12-14)** : premier essai en défaut **SPO** (perte de phase en sortie) : le fil W était soudé sur le godet 4, qui n'est relié à rien. Ressoudé sur le bon godet (trouvé en mesurant les godets fiche emboîtée : trois à 3 Ω entre eux, le 4ᵉ à OL), 3 Ω entre chaque paire côté variateur. **Sens de rotation** : il était horaire vu côté outil (faux) ; **U et V intervertis au bornier du variateur**, la broche tourne maintenant dans le sens anti-horaire vu côté outil (horaire vu côté connecteur), le sens `M3` normal.
- Le variateur n'a qu'une borne PE : réunir les terres sur un domino (Wago 221 ou bornier vert et jaune) relié au PE par un fil court.
- Si la broche tourne à l'envers, **intervertir deux phases (U et V) côté variateur**, hors tension. Ne pas compter sur F0.14 pour corriger le sens.
- Câbles de puissance (secteur, U-V-W) écartés d'au moins 10 cm des câbles moteurs pas à pas, des fins de course et de l'USB. S'ils se croisent, le faire à angle droit.
- **Pompe** : branchée sur le secteur de la machine, après le même interrupteur que le variateur, donc **toujours en marche quand la machine est sous tension**. C'est le plus simple et le plus sûr : pas d'oubli possible, et la broche continue d'être refroidie pendant la décélération. Une petite pompe est silencieuse. Vérifier la circulation (retour dans le bac) avant chaque premier démarrage de la journée.

### 6.2 Commande

Pas de module du commerce : deux optocoupleurs **LTV-4N35** (déjà en stock) isolent complètement la Mega du variateur. Le n° 1 ferme X1 (marche), le n° 2 fabrique la consigne 0-10 V à partir du PWM, alimenté par la borne **+10V** du variateur.

```
Mega ADK                                     HS320
                    4N35 n° 1 (marche)
D4 ──[ 440 Ω ]──► patte 1      patte 5 ─────► X1
GND ────────────► patte 2      patte 4 ─────► GND
                  (pattes 3 et 6 : rien)

                    4N35 n° 2 (consigne)
D8 ──[ 440 Ω ]──► patte 1      patte 5 ◄───── +10V
GND ────────────► patte 2      patte 4 ──┬──[ 4,7 kΩ ]──► GND
                  (pattes 3 et 6 : rien) │
                                         └──[ 10 kΩ ]──┬──► AVI
                                                       │
                                                   [ 100 µF ] ──► GND
                                                  (électrolytique, + côté AVI)
```

- **4N35** (DIP-6, point = patte 1) : 1 = anode, 2 = cathode, 3 = non connectée, 4 = émetteur, 5 = collecteur, 6 = base.
- **Résistances côté Mega : 440 Ω (2 × 220 Ω en série), montées le 2026-12-14 sur D4 et D8.** Environ 8,6 mA dans chaque LED : bien sous les 20 mA d'une broche de la Mega. C'est assez pour le n° 2, qui ne doit faire passer qu'environ 2 mA dans la 4,7 kΩ (rapport de transfert du 4N35 ≥ 100 % à 10 mA). Ne pas descendre sous 220 Ω.
- **4N35 n° 1 (marche)** : X1 est tiré vers **+13,7 V** à vide (mesuré le 2026-12-14), positif par rapport à GND et sous les 30 V que tient le 4N35. Patte 6 laissée libre ; si des démarrages parasites apparaissent, ajouter 1 MΩ entre les pattes 6 et 4.
- **4N35 n° 2 (consigne)** : quand D8 est haut, l'émetteur monte vers +10 V ; quand il est bas, la 4,7 kΩ le ramène à 0. Le filtre **10 kΩ / 100 µF électrolytique** (≥ 16 V, + côté AVI ; pas de 22 µF en stock) lisse ces impulsions : constante de temps ≈ 1 s, ondulation négligeable, mais la consigne met environ 3 s à se stabiliser après un changement. La borne +10V ne fournit qu'environ 2 mA (limite 10 mA).
- **Courbe non linéaire, à étalonner** : le condensateur se charge par 10 kΩ (4N35 passant) mais se décharge par 10 kΩ + 4,7 kΩ (4N35 bloqué), et l'entrée AVI le décharge aussi. La tension n'est donc pas proportionnelle au PWM : elle sort trop haute en milieu d'échelle (de l'ordre de +10 à +20 % vers S12000). La correction se fait dans le firmware avec la fonction prévue par Grbl pour les broches non linéaires (`ENABLE_PIECEWISE_LINEAR_SPINDLE`, jusqu'à 4 segments), à partir de relevés de d-06 à plusieurs vitesses (§7). Après un changement de vitesse, prévoir aussi une marge d'attente de 3 s au lieu de 1 s (`SPINDLE_SPEED_MARGIN_MS`), le temps que le filtre se stabilise.
- **Pourquoi 244 Hz** : le 4N35 est lent (quelques dizaines de µs pour basculer). À 244 Hz (période de 4 ms), ce retard ne fausse la consigne que d'environ 1 %. À 1,95 kHz, l'erreur serait nettement plus grande aux extrémités.
- **Étalonnage** (§7) : la tension maximale sera un peu sous 10 V (chute du 4N35, résistance du filtre face à l'entrée AVI). Aucun potentiomètre à régler : la tension réelle lue sur **d-06** à `S24000` est reportée dans **F6.01**. Si la courbe n'est pas assez droite, grbl-Mega-5X sait la corriger (`ENABLE_PIECEWISE_LINEAR_SPINDLE`).
- D4 et D8 sont sur les connecteurs femelles de la Mega (rangée « DIGITAL » 0-13), GND sur les connecteurs « POWER » ou en bout de carte. Les GND de la Mega et du variateur ne doivent **jamais** être reliés : c'est tout l'intérêt des optocoupleurs.
- Câbles de commande (X1, AVI, +10V) : paire torsadée blindée si possible, blindage relié au GND du variateur d'un seul côté. Monter les composants côté variateur (filtre au plus près d'AVI).
- Le relais TA/TB/TC (F5.07 = 5, défaut) reste libre pour l'instant. Une suite possible : le câbler sur l'entrée « pause » de Grbl (A10 sur la Mega, active à la masse) pour que Grbl s'arrête si le variateur se met en défaut.

### 6.3 Arrêt d'urgence

Un bouton coup-de-poing à **contact NF en série dans la ligne X1** (entre l'optocoupleur et X1). L'ouvrir coupe la marche, et la broche s'arrête selon F0.13. Le même bouton (second contact) doit couper l'alimentation des moteurs pas à pas. La touche STOP du variateur reste active (F3.16 = 1).

## 7. Mise en service, dans l'ordre

Essais de broche **courts (quelques secondes) et annoncés** : voisins.

1. **Hors tension** : vérifier la prise de la broche au multimètre (§6.1), câbler la puissance et la pompe, remplir le circuit d'eau. Pompe en marche, vérifier le retour d'eau.
2. **Variateur seul, sans la broche branchée** (fait le 2026-12-14 : 0 → 400 Hz en environ 8 s, retour en environ 12 s, aucune erreur) : mise sous tension, `F0.17 = 1`, puis tous les paramètres du §4 **sauf F0.02 et F0.03** (qui restent à 0 et 4 : marche au clavier, vitesse au potentiomètre).
3. **Variateur + broche** (fait le 2026-12-14, à sec et par `M3`, voir ci-dessous) : potentiomètre au minimum, RUN, monter jusqu'à environ 100 Hz. Contrôler le sens de rotation (horaire vu de dessus pour une fraise à droite ; flèche sur le corps de la broche), le bruit et le courant affiché. STOP. Puis un court palier à 200 Hz et un à 400 Hz.
4. **Optocoupleur de marche (4N35 n° 1)** (fait le 2026-12-14), broche débranchée, potentiomètre au minimum, `F0.02 = 1` (F0.03 reste à 4) : `M3 S6000` met le variateur en marche (X1 actif sur d-09), `M5` l'arrête.
5. **Consigne (4N35 n° 2)** (fait le 2026-12-14 : étalonnage §5, puis F6.01 = 70,5 % et F0.03 = 2 ; affichage vitesse du variateur : `M3 S12000` → « 1200 », `S24000` → « 2400 », `S6000` → « 6048 » (+0,8 %), `M5` → 0. **Commande par la Mega validée**, broche débranchée), après avoir flashé le PWM à 244 Hz (`./mega.sh flash`), broche toujours débranchée, `F0.03 = 2` : afficher **d-06** (tension AVI). Relever d-06, en attendant 5 s à chaque palier, à `M3 S24000`, `S21000`, `S18000`, `S15000`, `S12000`, `S9000`, `S6000`, puis `M5`. Reporter la valeur à S24000 dans **F6.01** (en % de 10 V). Ces relevés servent à activer la correction de courbe dans le firmware ; vérifier ensuite que la fréquence affichée suit (400 / 300 / 200 / 100 Hz à ± 2 %).
6. **Avec la broche branchée** (étape 3 faite) : essai court : `M3 S6000` (100 Hz affiché), `S12000` (200 Hz), `M5`. Vérifier que Grbl attend la fin de la rampe avant d'accepter le mouvement suivant.
7. Tester l'arrêt d'urgence et la touche STOP pendant que la broche tourne à basse vitesse.

### Essai de la broche sans eau

Pas encore d'eau déminéralisée ni d'antigel au 2026-12-14. Une broche à eau peut tourner **à vide et brièvement** sans circulation : à vide, elle ne dissipe que quelques dizaines de watts, et ses 4 à 5 kg d'acier absorbent cette chaleur pendant plusieurs minutes. Règles pour cet essai :

- Variateur **hors tension depuis au moins 5 min** (afficheur éteint) avant de brancher U, V, W, PE.
- Paliers de **10 à 20 s** : 100 Hz (sens de rotation, bruit), puis 200 Hz, puis quelques secondes à 400 Hz. Au total **2 min au plus**, sans aucune coupe.
- Entre deux paliers, toucher le corps de la broche : il doit rester à peine tiède. S'il chauffe nettement, arrêter.
- Relever le courant sur **d-04** à chaque palier : à vide, il doit rester bien sous les 6 A nominaux.
- Les raccords d'eau restent ouverts (pas de bouchon) : de l'air enfermé qui chauffe ne pose pas de problème, mais un circuit fermé à moitié rempli d'eau, si.

**Fait le 2026-12-14** (broche posée sur l'établi, à vide, sans eau, commandée par `M3` depuis CNCjs). **Courants à vide de référence** (Fb.00 = 4 pendant l'essai) : **100 Hz : 0,98 A ; 200 Hz : 1,05 A ; 400 Hz : 1,17 A**, soit moins de 20 % des 6 A nominaux. À refaire de temps en temps dans les mêmes conditions : une hausse nette du courant à vide ou un bruit nouveau signalent des roulements fatigués.

Pour l'usinage, la circulation d'eau est obligatoire. L'eau du robinet convient pour les premiers essais (à vidanger ensuite) ; pour l'usage normal, de l'eau déminéralisée (eau pour fer à repasser) avec un peu de liquide de refroidissement auto (antigel et anticorrosion).

## 8. À faire

- Acheter : du câble 4 × 1 mm² blindé, un câble de commande blindé, et un arrêt d'urgence à 2 contacts NF s'il n'y en a pas.
- Après les essais : régler `SPINDLE_SPINUP_TIME_MS` / `SPINDLE_SPINDOWN_TIME_MS` si F0.12 / F0.13 ont changé.
