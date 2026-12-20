# Carte CNC RP2350B / grblHAL : composants à commander chez Mouser

Version du 2026-12-20. Elle remplace celle du 2026-12-15 et suit les décisions du week-end (alimentation 36 V par convertisseurs isolés, 6 moteurs, PCA9555, page « COM Externe ISO »). Le tableur de travail est `Carte CNC RP2350B – Mouser et GPIO.xlsx` ; ce document le complète avec les **stocks et prix relevés par l'API Mouser le 2026-12-20** (prix HT à l'unité, ou au palier de 10 quand il est indiqué). Les stocks bougent : revérifier le panier avant de commander.

Quantités pour **1 carte**, avec des rechanges pour les circuits délicats. Les références sont celles des **fabricants**. Les parties 1 à 5 s'achètent **maintenant** (elles fixent les empreintes KiCad), les passifs et borniers (6 à 8) **après le schéma**, avec les quantités de la nomenclature KiCad. La partie 9 (Ethernet) vient plus tard. Ordre de grandeur des parties 1 à 5 : **environ 150 € HT**.

## 0. Ce qui change par rapport à l'Excel (à reporter)

| Ligne de l'Excel | Problème relevé le 2026-12-20 | Remplacement proposé |
|---|---|---|
| W25Q128JVSIQ | Plus de stock ni de prix chez Mouser | **W25Q128JVSIM** (même boîtier SOIC-8 208 mil, même brochage, version DTR) : 5,29 € |
| PTS645SM43SMTR92 LFS | Plus de stock | **Würth 434133025816**, celui du schéma (SW1, SW2) |
| USBLC6-2SC6 | Stock à 0 | **USBLC6-2SC6Y** (version automobile, même boîtier et brochage) |
| ISO7721DR | Stock à 0 (la bobine) | **ISO7721D** (même puce en tube, 8 000 en stock, marquée « fin de vie » : en prendre d'avance) ; plus tard, ISO6721BQDRQ1 |
| AM26C31IDR, 5 pièces | Décision du 2026-12-20 : **un circuit par driver**, donc 6, et le schéma utilise déjà 6 **AM26C31QDR** | **AM26C31QDR** × 7 (6 + 1 rechange) |
| AM26C32IDR | Stock à 0 | **AM26C32IDG4** (SOIC-16 en tube), seulement si la manivelle est différentielle |
| ULN2803ADWR | **Obsolète** (toutes les versions TI) | **TBD62083AFNG,EL** (Toshiba, DMOS, mêmes fonctions, SSOP-18 au pas de 0,65 mm), ou **ULQ2803A** (ST, DIP-18 traversant) : changer l'empreinte |
| AO3400A | Absent du catalogue Mouser | **DMN3404LQ-7** (Diodes Inc., 30 V, SOT-23, même brochage) |
| RJHSE-5380 | Le schéma utilise le symbole et l'empreinte **RJHSE538B** : ce n'est pas la même pièce | **RJHSE-538B** (2,66 €), pour coller à l'empreinte ; ou changer l'empreinte pour garder le 5380 (1,53 €) |
| PCA9555D (NXP) | **Obsolète** ; la version en bobine PCA9555D,118 est à 0 | Le schéma a déjà un **PCA9555PW** (TSSOP-24) : **PCA9555PW,118** (NXP, 33 000 en stock, 2,00 €). En SOIC-24 large : TI **PCA9555DW** (4,91 €) |
| MB85RC256VPNF-G-JNERE1 | **Obsolète** | **MB85RC256VPNF-G-AMERE2** (son successeur, même SOP-8 150 mil, 3,0-5,5 V) ; sinon Infineon **FM24V02A-G** (SOIC-8, 2,0-3,6 V seulement) |
| SM04B-SRSS-TB | Référence incomplète | **SM04B-SRSS-TB(LF)(SN)** |
| Convertisseurs isolés « à choisir » | — | 24 V : **MEAN WELL SKM30W8-24** ; 5 V : **MEAN WELL SPBW06G-05** (voir §3) |
| Fusible, Schottky, TVS des entrées « à choisir » | — | **0452002.MRL**, **SS5P10-M3/86A**, **SMAJ28CA** (voir §3 et §4) |
| Quartz 25 MHz « à choisir » | Le schéma a un Würth **830107871909** (2,5 × 2,0 mm), la liste du 2026-12-20 un **ABM8-25.000MHZ-B4Y-T** | En choisir un et accorder l'empreinte (voir §9) |
| Passifs | Le cœur (feuille RP2350B) est en **0402** (bibliothèque Raspberry Pi), l'Excel en 0805 | À trancher : 0402 près du QFN, ou passage des empreintes en 0603 |

## 1. Cœur RP2350B

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier | Mouser le 20/12 |
|---|---|---|---|---|---|
| 4 | **SC1510-A4** | Raspberry Pi | RP2350B, 48 GPIO | QFN-80 10×10 | 1 983 en stock, 0,89 € |
| 2 | **W25Q128JVSIM** | Winbond | Flash QSPI 16 Mo (remplace le JVSIQ, indisponible) | SOIC-8 208 mil | 2 296, 5,29 € |
| 3 | **ABM8-272-T3** | Abracon | Quartz 12 MHz | 3,2 × 2,5 mm | 5 638, 0,61 € |
| 4 | **AOTA-B201610S3R3-101-T** | Abracon | Inductance 3,3 µH du régulateur du cœur (modèle imposé) | 2016 | 8 200, 0,19 € |
| 5 | **434133025816** | Würth Elektronik | Boutons RUN et BOOTSEL (ceux du schéma) | CMS | 14 736, 0,49 € |

Au schéma : **ADC_AVDD (broche 59, vérifiée sur le symbole)** à filtrer, par une perle de ferrite (§6) et 100 nF, ou par un RC.

## 2. USB de service

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier | Mouser le 20/12 |
|---|---|---|---|---|---|
| 2 | **USB4105-GF-A** | GCT | Embase USB-C 16 broches | CMS | 337 210, 0,71 € |
| 3 | **USBLC6-2SC6Y** | STMicroelectronics | Protection ESD de D+/D- | SOT-23-6 | 87 184, 0,82 € |
| 3 | **NCP1117ST33T3G** | onsemi | LDO 3,3 V depuis VBUS (U2 du schéma) ; inutile avec la proposition ci-dessous | SOT-223 | 20 464, 0,57 € |
| 4 | **B130-13-F** | Diodes Inc. | Schottky 30 V 1 A pour le OU des sources (voir ci-dessous) | SMA | 55 005, 0,30 € |

**Proposition pour le « OU de sources » manquant** : faire le OU **en 5 V, à l'entrée de l'AP2112K**, plutôt qu'en 3,3 V. VBUS et le 5 V isolé passent chacun par une B130 vers un nœud `5V_LDO`, qui alimente le seul AP2112K. Avec 0,3-0,4 V de chute, il reste environ 4,6 V, et l'AP2112K (250 mV de chute à 600 mA) tient encore son 3,3 V. Le NCP1117 disparaît, et aucun régulateur ne peut renvoyer du courant dans l'autre. Sur USB seul, le domaine 5 V (AM26C31) reste éteint, ce qui va dans le sens de « flasher avec le 36 V coupé ».

## 3. Alimentation (entrée 36 V)

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier | Mouser le 20/12 |
|---|---|---|---|---|---|
| 1 | **SKM30W8-24** | MEAN WELL | DC/DC isolé 36 → 24 V « terrain », 30 W (1,25 A), entrée 9-75 V | DIP 2"×1" traversant | **4 en stock**, 20,41 € |
| 1 | **SPBW06G-05** | MEAN WELL | DC/DC isolé 36 → 5 V logique, 6 W (1,2 A), entrée 18-75 V | SIP-8 traversant | 38, 7,99 € |
| 4 | **SMBJ43A** | Littelfuse | TVS de l'entrée 36 V (écrête vers 69 V, sous les 75 V des convertisseurs) | SMB | 3 782, 0,44 € |
| 2 | **SMBJ28A** | Bourns | TVS du rail 24 V terrain (la version Littelfuse est à 0) | SMB | 8 255, 0,46 € |
| 3 | **0452002.MRL** | Littelfuse | Fusible d'entrée 2 A temporisé (NANO2 « Slo-Blo », 125 V) | CMS 2410 | 26 086, 1,85 € |
| 3 | **SS5P10-M3/86A** | Vishay | Schottky 100 V 5 A, protection contre l'inversion | TO-277A (SMPC) | 23 870, 0,87 € |
| 3 | **AP2112K-3.3TRG1** | Diodes Inc. | LDO 3,3 V 600 mA | SOT-23-5 | 199 336, 0,25 € |
| 2 | PTC 1812, Vmax ≥ 30 V | Bourns ou Littelfuse | Protection du 24 V terrain | 1812 | à choisir |

Notes :
- **Consommation sur le 36 V** : 30 W + 6 W au maximum, avec un rendement d'environ 88 %, font environ 1,15 A à 36 V. Le fusible de 2 A temporisé convient, y compris pour l'appel de courant des condensateurs.
- **Convertisseurs** : l'Excel demandait des modèles d'environ 1 A. Les TRACO équivalents coûtent de 50 à 70 € (THN 30-4815WI : 72 €). Les MEAN WELL coûtent 3 fois moins, en boîtiers standard. **[à vérifier sur leurs fiches]** : tension d'isolement, charge minimale, condensateur conseillé en entrée et brochage. Le SKM30W8-24 n'a que 4 pièces en stock : à commander vite, ou repli sur le **SKMW15W8-24** (15 W, 625 mA, 19 en stock, 22,39 €) si 625 mA suffisent sur le 24 V terrain.
- **PTC du 24 V terrain** : une PTC de 1,5 A ne déclencherait pas avant la limite de courant du convertisseur (environ 1,3 A et plus). Elle ne protège donc rien. Plus utile : une PTC plus petite (0,5 A) par branche, une pour les capteurs et une pour les sorties, pour qu'un câble en court-circuit ne coupe pas tout le 24 V terrain.
- Retirés : TPS54331, TSR 1-2450, B540C-13-F, SMBJ28A en entrée, PTC 30 V sur le 36 V.

## 4. Interfaces

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier | Mouser le 20/12 |
|---|---|---|---|---|---|
| 3 | **ISO7721D** | Texas Instruments | Isolateur UART vers la Pi (secours de l'Ethernet) | SOIC-8 | 8 021, 2,62 € (fin de vie) |
| 7 | **AM26C31QDR** | Texas Instruments | Émetteurs différentiels, 1 par driver (6) + 1 de rechange | SOIC-16 | 2 187, 1,88 € (1,39 € par 10) |
| 2 | AM26C32IDG4 | Texas Instruments | Récepteur de la manivelle, **seulement si elle est différentielle** | SOIC-16 | 1 958, 1,51 € |
| 10 | **TLP291-4(GB,E)** | Toshiba | Optocoupleurs quadruples (voir le décompte ci-dessous) | SOP-16 | 25 939, 0,73 € par 10 |
| 3 | **CD4053BM96** | Texas Instruments | Commutateur du 0-10 V push-pull | SOIC-16 | 16 213, 0,84 € |
| 2 | **TBD62083AFNG,EL** | Toshiba | Sorties 24 V (remplace l'ULN2803, obsolète) | SSOP-18 | 14 574, 1,85 € |
| 6 | **DMN3404LQ-7** | Diodes Inc. | MOSFET du ventilateur et des sorties de réserve (remplace l'AO3400A) | SOT-23 | 2 160, 0,75 € |
| 7 | **RJHSE-538B** | Amphenol | RJ45 blindé, 1 par driver (6) + 1 de rechange ; celui de l'empreinte du schéma | Traversant | 1 494, 2,66 € |
| 20 | **SMAJ28CA** | Littelfuse | TVS bidirectionnelle des entrées capteurs | SMA | 4 670, 0,26 € par 10 |
| 10 | 1N4148W | Vishay ou Nexperia | Antiparallèle de la boucle ALM, divers | SOD-123 | 1N4148W-7-F (Diodes) à 0 : prendre une autre marque |

**Décompte des TLP291-4 :** 4 pour les entrées (selon la répartition retenue), 1 pour le variateur et 2 pour les sorties 24 V (voir le point suivant). Cela fait 7 boîtiers, plus des rechanges.

**Point de conception à régler avant le schéma des sorties :** les sorties 24 V (TBD62083 ou ULN2803) et le MOSFET du ventilateur sont **côté 24 V terrain** (`GND_24V`). Or ils sont commandés par le PCA9555 et par `FAN_PWM`, qui sont **côté logique** (`GND`). Rien dans l'Excel ne fait passer la barrière d'isolation. Il faut donc un optocoupleur par sortie, soit 2 TLP291-4 de plus, déjà comptés ci-dessus :
- la LED est commandée par le PCA9555 à travers une résistance ;
- le transistor attaque l'entrée du TBD62083, côté 24 V, avec une résistance de rappel.

Les rappels de 10 kΩ vers la masse sur les sorties du PCA9555 restent utiles. Au démarrage, ses broches sont des entrées avec un rappel interne d'environ 100 kΩ vers le 3,3 V. Avec 10 kΩ vers la masse, l'entrée reste vers 0,3 V : la LED ne s'allume pas.

## 5. Extras (I2C)

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier | Mouser le 20/12 |
|---|---|---|---|---|---|
| 3 | **PCA9555PW,118** | NXP | Extenseur I2C 16 E/S (celui du schéma) | TSSOP-24 | 33 812, 2,00 € |
| 2 | **MB85RC256VPNF-G-AMERE2** | RAMXEED (ex-Fujitsu) | FRAM I2C 32 Ko | SOP-8 150 mil | **64 en stock**, 7,47 € |
| 2 | **LM75BD,118** | NXP | Sonde de température I2C | SOIC-8 | 45 782, 0,76 € |
| 2 | **SM04B-SRSS-TB(LF)(SN)** | JST | Connecteur I2C Qwiic | CMS 1 mm | 59 861, 0,45 € |

## 6. Passifs (après le schéma ; ordre de grandeur)

Boîtier à décider (voir §0). Prendre des bandes de 50 ou 100 : c'est à peine plus cher que 10.

| Valeur | Qté | Usage |
|---|---|---|
| 100 nF 50 V X7R | 100 | Découplage de chaque circuit, filtres d'entrée |
| 1 µF 25 V X7R | 30 | Cœur RP2350B, isolateurs |
| 4,7 µF 25 V X7R | 20 | Régulateurs, VREG_AVDD, cœur |
| 10 µF 100 V X7R, 1210 | 10 | Entrée 36 V, convertisseurs (un 100 V perd moins de capacité sous 36 V qu'un 50 V) |
| 15 pF 50 V C0G | 10 | Quartz 12 MHz |
| 27 pF 50 V C0G | 10 | Quartz 25 MHz du W5500 (voir §9) |
| 10 nF 50 V X7R | 50 | Filtres RC des entrées |
| 100 µF 63 V électrolytique | 3 | Réservoir de l'entrée 36 V |
| 4,7 nF 2 kV X7R, 1808 (KEMET **C1808C472KGRACTU**, 20 461 en stock, 1,65 €) | 5 | Masse logique vers PE (avec 1 MΩ) |
| 1 MΩ, 1206 | 5 | Masse logique vers PE |
| Perle de ferrite 600 Ω, 0603 (Murata **BLM18AG601SN1D**) | 5 | Filtre de ADC_AVDD |
| Perle de ferrite 220 Ω 2 A, 0805 (Murata **BLM21PG221SN1D**) | 5 | Rail `+5V_RS422` (porte plusieurs centaines de mA ; une 600 Ω ordinaire chaufferait) |
| 0 Ω | 100 | Straps, et les 60 emplacements série et parallèle de la feuille CTRL Diff (DNP pour la plupart) |
| 33 Ω | 5 | Série de VREG_AVDD |
| 27 Ω | 10 | USB D+/D- |
| 49,9 Ω 1 % | 10 | Terminaisons Ethernet du W5500 (plus tard) |
| 1 kΩ | 100 | LEDs, filtres, quartz, BOOTSEL |
| 3,3 kΩ 0,25 W, 1206 | 30 | Courant des optocoupleurs côté 24 V, R17 de la boucle ALM |
| 4,7 kΩ | 50 | Rappels |
| 5,1 kΩ | 10 | CC1 / CC2 de l'USB-C |
| 10 kΩ | 150 | Rappels, RUN, rappels vers la masse du PCA9555, /G des AM26C31 |
| 12,4 kΩ 1 % | 5 | EXRES1 du W5500 (R12 du schéma) |
| 2,2 kΩ et 4,7 kΩ | 10 de chaque | En parallèle sur la LED d'opto si le courant de fuite du GX-F12B le demande **[à mesurer]** |

**Le 4,7 nF vers PE :** la carte ne voit jamais le secteur : seulement du 36 V, puis du 24 V et du 5 V isolés. Un condensateur de classe Y n'est donc pas obligatoire. Un MLCC de 2 kV en 1808 suffit et se soude au fer. Pour une pièce certifiée, garder la classe Y : chez Murata, c'est la série GA3, en 1808 ou 2211, pas en 1206.

## 7. LEDs

| Qté | Référence | Usage | Mouser le 20/12 |
|---|---|---|---|
| 50 | Würth **150080VS75000** (verte, 0805) | Entrées, alimentations | 350 038, 0,17 € |
| 20 | Würth **150080RS75000** (rouge, 0805) | Alarme, sorties | 309 735, 0,17 € |

## 8. Connecteurs

| Qté | Référence | Usage |
|---|---|---|
| 16 | Phoenix MC 1,5/3-G-3,5 + MC 1,5/3-ST-3,5 | Un capteur par embase (+24 V, 0 V, signal) |
| 2 | Phoenix, 4 points, pas de 3,5 mm | Variateur : X1, X2, GND ; +10V, AVI, TA, TC |
| 6 | Phoenix, 2 points, pas de 3,5 mm | Sorties 24 V, ventilateur |
| 2 | Phoenix MSTB 2,5/3-G-5,08 + MSTB 2,5/3-ST-5,08 | Entrée 36 V : +36 V, 0 V, PE |
| 1 | Barrette mâle 2,54 mm, 40 points | Pi (4), SWD (3), essais |
| — | Cosse faston 6,35 mm à souder | Zone châssis (PE) |

Vérifier chez Mouser que l'embase et la fiche Phoenix sont de la même série et du même pas.

## 9. Ethernet (plus tard)

| Qté | Référence fabricant | Fabricant | Rôle | Mouser le 20/12 |
|---|---|---|---|---|
| 2 | **W5500** | WIZnet | Ethernet par SPI (LQFP-48) | **0 en stock**, 3,13 € : délai à demander, ou autre distributeur |
| 2 | **7499010121A** | Würth Elektronik | RJ45 avec transformateur et LED (déjà au schéma) | 1 507, 5,95 € |
| 3 | **ABM8-25.000MHZ-B4Y-T** | Abracon | Quartz 25 MHz, 3,2 × 2,5 mm, 18 pF, ±30 ppm | 2 701, 0,48 € (disponibilité vérifiée) |

**Quartz du W5500 :** le schéma a un Würth **830107871909** (2,5 × 2,0 mm, ±10 ppm, 4 233 en stock, 0,58 €) avec 2 × 15 pF. Avec l'ABM8-25 (charge de 18 pF), alors C = 2 × (C_L − C_parasite) = 2 × (18 − 3 à 5 pF), soit 26 à 30 pF : **27 pF C0G**. Avec le Würth, recalculer à partir de sa propre charge, qui figure sur sa fiche. L'empreinte du symbole Y1 suit le quartz choisi. **[à vérifier]** : la tolérance demandée par la fiche du W5500.

## 10. Hors Mouser ou déjà prévu

- PCB et pochoir : JLCPCB.
- Clips plastiques pour rail DIN (kit de 10 jeux) : mesurer l'entraxe des trous à réception.
- Alimentation moteurs LM600-12B36, réglée vers 36 V, câblée directement aux 6 DM556T.
- Capteurs Panasonic GX-F12B (27,88 € pièce chez Mouser, d'après un relevé manuel), d'abord sur Y et Y2.
- Câbles Ethernet blindés (S/FTP) et adaptateurs RJ45 → bornier côté DM556T.
