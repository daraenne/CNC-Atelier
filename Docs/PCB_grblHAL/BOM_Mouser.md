# Carte CNC RP2350B / grblHAL : composants à commander chez Mouser

Rédigé le 2026-12-15, d'après `Cahier_des_charges.md`. **Le schéma n'est pas encore dessiné** : ces quantités sont une estimation pour 1 carte, avec des rechanges pour les circuits délicats. Les références sont celles des **fabricants**. Les rechercher telles quelles chez Mouser, puis vérifier le stock et le boîtier avant de valider le panier.

Conseil de commande : acheter **maintenant** les parties 1 à 5 (circuits spécifiques, peu chers, qui fixent les empreintes KiCad). Acheter les **passifs et borniers (6 à 8) une fois le schéma fini**, avec les quantités réelles de la nomenclature KiCad. Livraison gratuite chez Mouser France au-delà d'environ 50 €.

## 1. Cœur RP2350B

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier |
|---|---|---|---|---|
| 4 | **SC1510-A4** | Raspberry Pi | RP2350B, 48 GPIO | QFN-80 10×10 |
| 3 | **W25Q128JVSIQ** | Winbond | Flash QSPI 16 Mo | SOIC-8 208 mil |
| 3 | **ABM8-272-T3** | Abracon | Quartz 12 MHz | 3,2 × 2,5 mm |
| 4 | **AOTA-B201610S3R3-101-T** | Abracon | Inductance 3,3 µH du régulateur du cœur (modèle imposé par Raspberry Pi) | 2016 |
| 5 | **PTS645SM43SMTR92 LFS** | C&K | Boutons RUN et BOOTSEL | 6 × 6 mm CMS |

Condensateurs du quartz (15 pF C0G) et résistance série du quartz : valeurs à reprendre du document « Hardware design with RP2350 » (voir §6).

## 2. USB de service

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier |
|---|---|---|---|---|
| 2 | **USB4105-GF-A** | GCT | Embase USB-C 16 broches (pattes du blindage traversantes, soudable au fer) | CMS |
| 3 | **USBLC6-2SC6** | STMicroelectronics | Protection ESD de D+/D- | SOT-23-6 |

## 3. Alimentation

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier |
|---|---|---|---|---|
| 2 | **TSR 1-2450** | TRACO Power | Régulateur 24 V → 5 V 1 A (entrée 4,75-36 V, rien à dessiner) | SIP-3 traversant |
| 3 | **AP2112K-3.3TRG1** | Diodes Inc. | LDO 3,3 V 600 mA | SOT-23-5 |
| 3 | **B540C-13-F** | Diodes Inc. | Schottky 5 A 40 V, protection contre l'inversion | SMC |
| 4 | **SMBJ28A** | Littelfuse | TVS sur l'entrée 24 V | SMB |
| 4 | PTC réarmable, 1812, Ihold ≈ 1,5 A, **Vmax ≥ 30 V** | Bourns ou Littelfuse | Fusibles 24 V logique et 24 V terrain | 1812 |

Correction du cahier des charges : le TPS54331 (28 V au plus) est trop juste pour du 24 V, d'où le module TRACO.

## 4. Interfaces

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier |
|---|---|---|---|---|
| 3 | **ISO7721DR** | Texas Instruments | Isolateur UART vers la Pi (1 voie dans chaque sens) | SOIC-8 |
| 6 | **AM26C31IDR** | Texas Instruments | Émetteurs différentiels vers les DM556 (5 nécessaires) | SOIC-16 |
| 2 | **AM26C32IDR** | Texas Instruments | Récepteur différentiel de la manivelle (si elle est différentielle) | SOIC-16 |
| 7 | **TLP291-4** (ex. `TLP291-4(GB-TP,E`) | Toshiba | Optocoupleurs quadruples : 16 entrées 24 V, variateur (X1, X2, PWM), manivelle | SOP-16 |
| 3 | **CD4053BM96** | Texas Instruments | Commutateur du 0-10 V push-pull (alimenté par le +10 V du variateur) | SOIC-16 |
| 2 | **ULN2803ADWR** | Texas Instruments | Sorties 24 V (relais statiques et contacteurs externes) | SOIC-18 large |
| 6 | **AO3400A** | Alpha & Omega | MOSFET du ventilateur et sorties de réserve | SOT-23 |
| 7 | **RJHSE-5380** | Amphenol | RJ45 blindé, 1 par driver (6 axes) | traversant |

Pour les TLP291-4, vérifier le suffixe exact en stock chez Mouser : GB = gain du transistor, TP = bande.

## 5. Extras

| Qté | Référence fabricant | Fabricant | Rôle | Boîtier |
|---|---|---|---|---|
| 2 | **MB85RC256VPNF-G-JNERE1** | Fujitsu | FRAM I2C 32 Ko (réglages grblHAL) | SOIC-8 |
| 2 | **LM75BD,118** | NXP | Sonde de température I2C | SOIC-8 |
| 2 | **SM04B-SRSS-TB** | JST | Connecteur I2C Qwiic | CMS 1 mm |

## 6. Passifs (après le schéma ; ordre de grandeur)

Tout en **0805**, X7R ou C0G pour les condensateurs. Prendre des bandes de 50 ou 100 pièces : c'est à peine plus cher que 10.

| Valeur | Qté indicative | Usage |
|---|---|---|
| 100 nF 50 V X7R | 100 | Découplage de chaque circuit, filtres d'entrée |
| 1 µF 25 V X7R | 30 | Cœur RP2350B, isolateurs |
| 4,7 µF 25 V X7R | 20 | Régulateurs, cœur (voir référence RP2350) |
| 10 µF 50 V X7R (1206 ou 1210) | 10 | Entrée 24 V, TRACO |
| 15 pF 50 V C0G | 10 | Quartz |
| 10 nF 50 V X7R | 50 | Filtres RC des entrées |
| 100 µF 50 V électrolytique | 3 | Réservoir de l'entrée 24 V |
| 27 Ω | 10 | USB D+/D- |
| 1 kΩ | 100 | LEDs, filtres, résistances diverses |
| 3,3 kΩ (ou 4,7 kΩ) 0,25 W, 1206 | 30 | Courant des optocoupleurs côté 24 V (≈ 5 mA) |
| 4,7 kΩ | 50 | Rappels |
| 5,1 kΩ | 10 | CC1/CC2 de l'USB-C |
| 10 kΩ | 100 | Rappels, RUN, divers |
| Filtre 0-10 V (2 × R + 2 × C) | — | Valeurs après la simulation ngspice |

## 7. LEDs

| Qté | Référence | Usage |
|---|---|---|
| 50 | LED 0805 verte (ex. Würth 150080VS75000) | Entrées, alimentations |
| 20 | LED 0805 rouge (ex. Würth 150080RS75000) | Alarme, sorties |

## 8. Connecteurs

| Qté | Référence | Usage |
|---|---|---|
| ≈ 16 | Embases débrochables au pas de 3,5 mm, 3 points (+ fiches assorties), ex. Phoenix Contact MC 1,5/3-G-3,5 + MC 1,5/3-ST-3,5 | Un capteur par embase (+24 V, 0 V, signal) |
| 2 | Idem, 4 points | Variateur (X1, X2, GND ; +10V, AVI, TA, TC) |
| ≈ 6 | Idem, 2 points | Sorties 24 V, ventilateur |
| 2 | Embases débrochables au pas de 5,08 mm, 2 points (+ fiches), ex. Phoenix MSTB 2,5/2-G-5,08 + MSTB 2,5/2-ST-5,08 | Entrée 24 V |
| 1 | Barrette mâle 2,54 mm, 40 points | Pi (4 points), SWD (3 points), essais |

Pour les références Phoenix, vérifier chez Mouser que l'embase et la fiche sont de la même série et du même pas : leur catalogue a de nombreuses variantes.

## 9. Hors Mouser ou déjà disponible

- PCB, et pochoir si besoin : JLCPCB.
- Profilé porte-carte pour rail DIN : prendre une taille compatible avec la carte une fois sa taille figée.
- Câble Ethernet blindé (S/FTP) et adaptateurs RJ45 → bornier, côté DM556.
- Alimentation 24 V sur rail DIN (≈ 1-2 A) pour la logique et les capteurs.
