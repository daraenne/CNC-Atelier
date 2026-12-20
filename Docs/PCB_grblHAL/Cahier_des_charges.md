# Carte de commande CNC maison sous grblHAL : cahier des charges

Rédigé le 2026-12-15, avant le début du schéma (week-end du 19-20 décembre). Ce document rassemble les choix retenus et les points de conception à respecter. Les points marqués **[à vérifier]** n'ont pas été confirmés dans le code de grblHAL : ils sont à vérifier avant de figer le brochage.

## 1. Choix retenus

| Sujet | Choix |
|---|---|
| Microcontrôleur | Puce soudée sur la carte, sans module (voir §2 : RP2350B plutôt que RP2040) |
| Firmware | grblHAL (protocole Grbl : CNCjs, G-code et post-processeur inchangés) |
| Liaison avec la Pi 4 | **UART isolée** (isolateur numérique, nappe courte vers le GPIO de la Pi), plus un **USB-C de service** pour flasher et dépanner |
| Moteurs | **5 axes logiques, 6 moteurs** : X, Y, Y2 (portique), Z, A, B ; DM556T en **différentiel**, un AM26C31 par driver, moteurs actifs au repos (décision du 2026-12-20) |
| Fins de course | **Capteurs inductifs NPN 12-24 V**, une entrée par moteur (mise à l'équerre de Y) |
| Autres entrées | Sonde, arrêt d'urgence, pause, reprise, reset, défaut variateur, débit d'eau |
| Sorties | Commande du variateur intégrée (marche + 0-10 V isolé), relais auxiliaires |
| Extras | Manivelle (MPG), FRAM I2C + connecteur I2C, LEDs d'état, sonde de température + ventilateur |
| Alimentation | **36 V** (LM600-12B36, aussi celle des DM556T) ; sur la carte, convertisseurs isolés 36 → 24 V « terrain » et 36 → 5 V logique, puis LDO 3,3 V (décision du 2026-12-20, remplace l'entrée 24 V) |
| Montage | Tour PC en tôle, câblage interne sur **rail DIN** (pas encore figé) |
| Fabrication | **Tout soudé à la main** |
| Logiciel | KiCad 10 |

## 2. Le point le plus important : RP2040 ou RP2350B

**Le RP2040 ne suffit pas pour 5 ou 6 axes.** Il n'a que 30 GPIO. Dans grblHAL, la carte de référence RP2040 (`boards/pico_cnc_map.h`, carte PicoCNC) étend ses broches avec des registres à décalage, et refuse plus d'un moteur en plus de XYZ (`#error "Axis configuration is not supported!"` si `N_ABC_MOTORS > 1`). Elle tient X, Y, Y2, Z, et rien de plus.

**Le RP2350B** (même famille, QFN-80, 48 GPIO) a une carte de référence à 5 axes dans grblHAL : `boards/RP2350B_5X_map.h` (carte « RP23U5XBB »). Elle accepte XYZ plus deux moteurs (M3, M4), chacun avec sa propre fin de course. Ça couvre X, Y, Y2, Z et A. Les pas passent par le PIO, sans registre à décalage. Le pilote prévoit en principe jusqu'à 8 moteurs (`M3..M7_STEP_PIN` dans `driver.h`). Un 6ᵉ axe (B) est donc envisageable avec un fichier de brochage dédié **[à vérifier]**. La sortie B est à prévoir sur la carte, même non câblée au début.

→ **Choix : RP2350B**, avec `RP2350B_5X_map.h` comme point de départ du fichier de brochage.

**Soudure à la main :** le RP2350B est un QFN-80 au pas de 0,4 mm avec un plot central. Au fer seul, c'est quasi impossible. Il faut un **pochoir** (JLCPCB le fournit avec le PCB pour quelques euros), de la **pâte à braser**, et une **plaque chauffante** ou une **station à air chaud**. Deux options :

- **Puce soudée (option retenue)** : la carte la plus intégrée. Elle demande en plus de concevoir le cœur : flash, quartz et régulateur du cœur (voir §4.2). Un essai de soudure du QFN sur une carte d'essai est conseillé avant la vraie.
- **Module Pimoroni PGA2350** (RP2350B + flash 16 Mo + PSRAM 8 Mo, carré de 25,4 mm à picots au pas de 2,54 mm) : il se soude au fer, et il n'y a ni flash, ni quartz, ni inductance à dessiner. Le README de grblHAL indique d'ailleurs de compiler la carte RP2350B_5X avec la cible `pimoroni_pga2350`. **Conseil : V1 avec le PGA2350, puis puce soudée en V2** une fois le reste validé. Les deux versions partagent tout le schéma sauf le cœur.

**Décision du 2026-12-15 : puce RP2350B soudée directement dès la V1** (soudure du QFN à la main déjà pratiquée : air chaud pour le plot central seulement, puis les broches au fer). Référence d'achat : **SC1510** = RP2350B (QFN-80 10 × 10 mm) ; suffixe `-A4` = bobine 7" de 500, `-13` = bobine 13" de 2500 : même puce, seul le conditionnement change (Mouser, DigiKey et LCSC `C42415655` la vendent à l'unité, coupée de la bobine). En prendre 3 ou 4 pour les ratés. Prévoir sur le PCB des **vias sous le plot central** (masse, dissipation) et un plot central un peu réduit dans l'empreinte, pour limiter les ponts.

## 3. Budget de broches (mis à jour le 2026-12-20)

Répartition décidée le week-end du 19-20 décembre (détail ligne par ligne : onglet GPIO de `Carte CNC RP2350B – Mouser et GPIO.xlsx`). Noms de nets fonctionnels (`STEP_X`, `DIR_Y2`, `LIM_Y`, `ESTOP`, `ENA_1`…), sans étiquette `GPIOn`.

| Fonction | Signaux | GPIO directs | PCA9555 |
|---|---|---|---|
| Pas (PIO) | STEP X, Y, Y2, Z, A, B | 6 | |
| Sens | DIR × 6 | 6 | |
| Fins de course | X, Y, Y2, Z, A, B | 6 | |
| Commandes | Sonde, arrêt d'urgence, pause, reprise, reset | 5 | |
| Broche | Marche, PWM (0-10 V) | 2 | |
| Ventilateur | PWM | 1 | |
| UART Pi | TX, RX | 2 | |
| I2C | SDA, SCL, INT du PCA9555 | 3 | |
| Manivelle | A, B | 2 | |
| Ethernet W5500 (plus tard) | MISO, MOSI, SCK, CS, INT, RST | 6 | |
| Activation des drivers | 3 ENA de groupe (1 à 2 drivers chacun) | | 3 **[à vérifier]** |
| Sorties | Sens broche, arrosage M8, brouillard M7, aspiration, réserve | | 5 |
| LEDs | Alarme, activité | | 2 |
| Entrées lentes | Défaut variateur, débit d'eau, ALM des drivers (en série), porte | | 4 |
| Manivelle | Sélecteurs d'axe et de pas | | 2 |
| **Total** | | **39 sur 48 (9 libres)** | **16 sur 16** |

**Ce que dit `boards/RP2350B_5X_map.h` (sous-module `Software/firmware/RP2040`, lu le 2026-12-20) :**

- `#error` si `N_ABC_MOTORS > 2` : cette carte s'arrête à **5 moteurs** (X, Y, Z, M3, M4). Il faut donc un **fichier de brochage maison** pour 6 moteurs (Y2 en tandem, plus A et B). Le pilote prévoit en principe jusqu'à M7 **[à vérifier]**.
- Pas : PIO, `STEP_PINS_BASE 17`, avec une broche **consécutive** par moteur (GPIO 17 à 21 pour 5 moteurs). Un 6e pas tomberait sur le GPIO 22, qui sert à `X_ENABLE` dans cette carte.
- Sens : GPIO 12 à 16, en mode `GPIO_SHIFT12`, donc consécutifs eux aussi. Un 6e sens tomberait sur le GPIO 17, premier pas. Il faut décaler l'un des deux blocs dans la carte maison.
- Autres broches de la carte :
  - activations par moteur : 22 à 26 ;
  - fins de course X 6, Y 5, Z 4, M3 3, M4 2 ;
  - sonde 7, porte ou défaut moteur 8, reprise 9, pause 10, reset ou arrêt d'urgence 11 ;
  - broche : marche 33, sens 34, PWM 35 ;
  - arrosage 39 et brouillard 40 ;
  - I2C1 : SDA 30, SCL 31, strobe 32 ;
  - UART1 : RX 27, TX 38 ;
  - SPI1 : SCK 46, MOSI 43, MISO 44, CS 41, IRQ 42.
- `USB_SERIAL_CDC` vaut 1 par défaut : le flux principal passe par l'USB. Le passage sur l'UART reste **[à vérifier]**, dans le cœur de grblHAL (les sous-modules du sous-module, dont `grbl`, ne sont pas initialisés dans le dépôt).
- **Extenseur d'E/S :** le pilote ne gère qu'**un seul circuit, le PCA9654E**, en sorties seulement (`sr16_out.c`, `PCA9654E_ENABLE` dans `my_machine.h`). Les activations, la broche et l'arrosage peuvent y être mis (`EXPANDER_PORT` dans `driver.c`). **Le PCA9555 n'est pas pris en charge** : ni ses sorties, ni ses entrées. Il faudra du code (un greffon). Conséquence pratique : avec 9 GPIO libres, les **3 ENA passent dès maintenant en direct** (il reste 6 GPIO libres). Si possible, le sens de la broche, l'arrosage et le brouillard y passent aussi, car ce sont des fonctions du cœur de grblHAL (il resterait 3 GPIO libres). Le PCA9555 ne garde alors que ce qui peut attendre un greffon : LEDs, aspiration, réserve, entrées lentes et sélecteurs de la manivelle.

## 4. Blocs du schéma et points de conception

### 4.1 Alimentation (révisée le 2026-12-20)

- Entrée **36 V** de la LM600-12B36 (réglée vers 36 V, pas au-delà de 36-38 V) sur une embase à 3 points (+36 V, 0 V, PE). Les DM556T sont alimentés directement par l'alimentation, avec des câbles à eux : la carte ne prend le 36 V que pour ses convertisseurs.
- Protection de l'entrée : **fusible CMS temporisé de 2 A, noté 60 V ou plus**, **Schottky ≥ 100 V / 5 A** contre l'inversion, **TVS SMBJ43A** (écrête sous les 75 V des convertisseurs), électrolytique de 63 V.
- **36 → 24 V « terrain »** (capteurs, relais, ventilateur) et **36 → 5 V logique** (AM26C31, optocoupleurs côté logique) par deux **DC/DC isolés à entrée 18-75 V**. Propositions : MEAN WELL SKM30W8-24 et SPBW06G-05 (voir `BOM_Mouser.md`). La TVS SMBJ28A ne sert plus que sur le 24 V terrain.
- **5 V → 3,3 V** par l'AP2112K. Le NCP1117 du schéma (3,3 V tiré de VBUS) n'a pas de OU avec le 3,3 V de la carte. Solution proposée : un OU par deux Schottky, en 5 V, à l'entrée de l'AP2112K (voir `BOM_Mouser.md`, §2). Flasher avec le 36 V coupé.
- Le côté Pi de l'isolateur est alimenté par le **3,3 V de la Pi** (broche 1 du GPIO), pas par la carte.
- **Les sorties 24 V et le ventilateur sont côté terrain (`GND_24V`)**, mais ils sont commandés depuis la logique (PCA9555, `FAN_PWM`). Il faut un optocoupleur par sortie pour traverser la barrière.
- Retirés : TPS54331, TRACO TSR 1-2450, B540C, SMBJ28A en entrée, PTC 30 V sur le 36 V.

### 4.2 Cœur RP2350B (si puce soudée)

Suivre **à la lettre** le document de Raspberry Pi « Hardware design with RP2350 » (schéma minimal et routage). Points clés :

- **Régulateur du cœur à découpage intégré** : contrairement au RP2040 (LDO interne), le RP2350 a besoin d'une **inductance externe de 3,3 µH**, du modèle précis recommandé (Abracon AOTA-B201610S3R3-101-T dans la conception de référence), placée et routée exactement comme dans la référence. C'est le piège principal.
- **Quartz 12 MHz** (ABM8-272-T3) avec ses condensateurs de charge, et des pistes courtes.
- **Flash QSPI** W25Q128JV (SOIC-8, soudable au fer) au plus près, avec la résistance et le bouton BOOTSEL sur la ligne CS.
- 100 nF sur **chaque** broche d'alimentation, au plus près.
- **USB-C** : 2 × 5,1 kΩ sur CC1 et CC2, 27 Ω en série sur D+ et D-, ESD USBLC6-2SC6, paire différentielle de 90 Ω.
- Boutons **RUN** (reset) et **BOOTSEL**, et un **connecteur SWD** (3 broches) pour une sonde de débogage.

### 4.3 Liaison isolée avec la Pi

- Isolateur numérique 2 voies **ISO7721** ou **ADuM1201** (SOIC-8, soudable au fer) : TX et RX de l'UART.
- Côté Pi : connecteur 4 broches (3,3 V, GND, GPIO14 TXD, GPIO15 RXD) et une nappe courte.
- Sur la Pi : `enable_uart=1` et `dtoverlay=disable-bt` dans `config.txt`, console série retirée de `cmdline.txt` ; CNCjs se connecte sur `/dev/ttyAMA0` à 115200 bauds.
- **[à vérifier]** Dans le pilote grblHAL, `SERIAL_PORT` vaut 0 par défaut (USB). Il faut trouver comment mettre le **flux principal sur l'UART** (`my_machine.h` ou `driver.h`), et si l'USB reste utilisable en même temps. Repli possible : isolateur USB **ADuM3160** à la place, avec le même schéma de masse.
- Respecter la **barrière d'isolation** sur le PCB : aucune piste ni aucun plan sous l'isolateur, au moins 3 mm entre les deux masses.

### 4.4 Sorties moteurs différentielles (DM556)

- **Pas de récepteur à ajouter côté DM556.** PUL+/PUL- (de même DIR et ENA) sont les deux bornes de la LED d'un optocoupleur interne. Le driver est donc déjà un récepteur différentiel. Il suffit d'un **émetteur de ligne** sur la carte.
- **AM26C31** (SOIC-16, 4 voies, alimenté en 5 V ; ses entrées acceptent le 3,3 V, seuil haut de 2 V). Il faut 18 signaux (6 × PUL, DIR, ENA), donc 5 circuits, ou 4 avec un ENA commun câblé en étoile.
- Câblage : sortie Y → PUL+, sortie Z → PUL-, sur **une paire torsadée par signal**. Idée pratique : un **RJ45 par driver** sur la carte et du **câble Ethernet blindé** (4 paires : PUL, DIR, ENA, réserve), avec un adaptateur RJ45 → bornier côté DM556.
- Timings du DM556 : impulsion ≥ 2,5 µs, DIR posé ≥ 5 µs avant le front, 200 kHz maximum. Réglages grblHAL : `$0` (durée d'impulsion) ≈ 3-5 µs, `$29` (délai de pas) ≈ 5 µs.
- **À mesurer sur banc** avant de figer : le courant dans l'opto du DM556 piloté par un AM26C31. Il faut ≥ 7 mA environ (plage du DM556 : 7-16 mA).

### 4.5 Entrées isolées 24 V (capteurs NPN)

- Les capteurs sont alimentés en 24 V terrain ; une sortie NPN tire l'entrée vers le 0 V.
- Étage : 24 V → résistance (≈ 3,3-4,7 kΩ, ≈ 5 mA) → LED de l'optocoupleur → borne du capteur. Côté logique : collecteur avec rappel vers 3,3 V, filtre RC léger, puis GPIO.
- Optocoupleurs **quadruples** (TLP291-4 en SOP-16, ou PC847 en DIP-16 pour du traversant), ou EL817 en DIP-4 un par un.
- **Une LED par entrée**, en série avec la LED de l'optocoupleur : l'état de chaque capteur se voit sans GPIO.
- Préférer des **capteurs NF** pour les fins de course : un fil coupé déclenche alors une alarme. L'inversion se règle dans grblHAL (`$5`).
- Filtre : 1 kΩ / 10 nF ou moins, ou rien sur la **sonde**, qui doit rester rapide. Sur les fins de course et les boutons, le filtrage peut être plus fort.
- Bornier par capteur : **+24 V, 0 V, signal**. Pour la sonde (plaque) : plaque → entrée, pince → 0 V 24.
- Relier le **0 V 24 à la terre (PE) en un seul point**, au bornier de terre de la tour, comme dans une armoire industrielle. La broche est à la terre par son corps, donc la pince de sonde l'est aussi.
- **Défaut variateur** : contact du relais TA/TC du HS320 (sec) sur une entrée 24 V. **Débit d'eau** : contact d'un débitmètre ou d'un capteur à impulsions. Pour un débitmètre à impulsions, prévoir une entrée GPIO capable de compter.

### 4.6 Commande du variateur intégrée (isolée)

- **Marche (X1)** : optocoupleur (PC817/EL817) dont la sortie va entre X1 et le GND du variateur, comme le 4N35 actuel. En prévoir un deuxième pour **X2** (sens ou fonction programmable).
- **0-10 V isolé, en mieux que l'actuel** : le convertisseur 4N35 actuel est non linéaire parce que la charge et la décharge du condensateur ne sont pas symétriques. La solution propre :
  1. PWM → **optocoupleur** → entrée de commande d'un **commutateur analogique CD4053 / 74HC4053**, alimenté par le **+10 V du variateur** (côté isolé) ;
  2. le commutateur relie la sortie soit au +10 V, soit au GND du variateur (**push-pull** : charge et décharge symétriques) ;
  3. **filtre RC à 2 étages** → AVI.
  La tension est alors **proportionnelle au rapport cyclique**, et seul le gain reste à caler par F6.01, à cause de la charge de 27 kΩ de l'AVI. PWM vers 1 kHz, que l'optocoupleur suit sans peine.
  **À simuler avec ngspice** (installé sur le PC) avant de router : ondulation et temps de réponse. **Fait le 2026-12-20** : [`Simulation_0-10V_push-pull.ipynb`](../VFD%20et%20Broche%201.5kW/Simulation_0-10V_push-pull.ipynb). Résultat : linéaire, filtre 2 × (2,2 kΩ + 4,7 µF) à 1 kHz (ondulation d'environ 8 tr/min, réponse en 0,1 s), mais il faut un **optocoupleur à sortie logique** (famille H11L1) : avec un optocoupleur à transistor, l'écart entre ses retards de montée et de descente donne +6 % d'erreur à 6 000 tr/min.
- Optionnel : lecture de **AO1** (image de la vitesse, 0-10 V) sur une entrée analogique isolée. Ça permettrait une vérification « broche à vitesse », mais c'est complexe : à garder pour une V2.
- Bornier côté variateur : X1, X2, GND, +10V, AVI, TA, TC. **Masse du variateur isolée** de la carte : au moins 3 mm de distance, pas de plan dessous.

### 4.7 Relais et sorties auxiliaires

- **Aucun 230 V sur la carte.** Les relais (ou MOSFETs) commutent du **24 V** qui pilote des **relais statiques ou des contacteurs sur rail DIN** pour l'aspiration et l'air. C'est plus sûr, et la carte reste en très basse tension.
- 4 sorties : arrosage (M8), brouillard ou air (M7), aspiration (aux), réserve. Commande par un ULN2803 ou des MOSFETs logiques (AO3400), avec une diode de roue libre par bobine et une LED par sortie.
- **Ventilateur de la tour** : sortie MOSFET 24 V PWM, pilotée par la température.

### 4.8 Extras

- **FRAM I2C** (MB85RC256V ou FM24CL64, SOIC-8) pour les réglages et les décalages, sans user la flash. **[à vérifier]** Comment grblHAL utilise un EEPROM/FRAM I2C sur RP2350 (sous-module `Plugin_EEPROM`, option `EEPROM_ENABLE` dans `my_machine.h`).
- **Sonde de température** I2C (TMP102 ou LM75, SOT-563/SOIC-8) sur le même bus.
- **Connecteur I2C Qwiic** (JST-SH 4 broches, 3,3 V) pour un clavier ou un afficheur plus tard.
- **Manivelle (MPG)** : entrées A/B en 5 V ou en différentiel (26C32 si la manivelle est différentielle), plus les sélecteurs d'axe et de pas. **[à vérifier]** grblHAL a un mode MPG par **liaison série** (`MPG_ENABLE`, broche de mode) et un plugin encodeur. Choisir le type de manivelle en fonction de ce qui est réellement pris en charge.
- **LEDs** : 3,3 V, 5 V, 24 V, activité, alarme, plus une par entrée et par sortie.

## 5. Routage et CEM (tour en tôle avec le variateur)

- **4 couches** recommandées : signaux / plan de masse continu / alimentations / signaux. Elles restent soudables à la main, mais la soudure chauffe un peu plus à cause des plans.
- **Quatre zones de masse séparées** : logique (GND), terrain 24 V (0 V 24), variateur (GND VFD) et Pi (GND Pi). Prévoir une **barrière d'isolation** visible (fente ou zone vide de 3 mm et plus) sous chaque optocoupleur et chaque isolateur.
- **Terre (PE) sur la carte : seulement une zone « châssis »**, pas de plan de terre. C'est une bande de cuivre le long du bord des connecteurs, reliée au châssis par une cosse faston 6,35 mm (fil vert/jaune court vers le bornier de terre) et par les trous de fixation métallisés. Y aboutissent les **blindages des RJ45** et des câbles de capteurs ; un blindage n'est relié qu'à un bout, côté tour. Aucune masse de signal n'y est reliée en direct. **0 V 24** : un emplacement de cavalier (0 Ω, ou 1 MΩ // 10 nF) vers la zone châssis, laissé **ouvert** si le 0 V 24 est déjà mis à la terre à l'alimentation (un seul point de terre). **Jamais** de liaison à la terre pour la masse du variateur (côté isolé) ni pour celle de la Pi. La carte ne porte que de la très basse tension : la terre n'y sert pas à la sécurité, seulement à la CEM.
- **Tous les connecteurs sur un ou deux bords**, groupés par zone. Chaque signal entre par son bornier, puis passe par son filtre et son optocoupleur avant la logique.
- **Borniers débrochables** au pas de 5,08 mm (24 V, relais) et de 3,5 mm (signaux) : la carte se démonte sans dévisser chaque fil.
- **Dans la tour** : variateur et câbles de puissance d'un côté, carte et Pi de l'autre ; blindages des câbles moteur et broche repris à la tôle à l'entrée ; câbles de signal jamais en parallèle avec les câbles de puissance.
- **Fixation (choisie le 2026-12-15) : clips plastiques d'adaptation rail DIN** (kit de 10 jeux, vis fournies), carte à plat contre le rail. **Mesurer l'entraxe et le diamètre des trous d'un clip à réception** avant de placer les trous de fixation dans KiCad. Prévoir **2 clips au moins, 3 si la carte dépasse environ 150 mm**, placés près des RJ45 et des borniers, qui encaissent l'effort au branchement. Les clips étant en plastique, la terre ne passe **pas** par les trous de fixation : seulement par la cosse faston de la zone châssis. Vérifier la **hauteur sous la carte** : les pattes traversantes ne doivent pas approcher du rail métallique (relié à la terre), surtout sous les barrières d'isolation du côté variateur. Le prix du PCB monte avec la surface, et une carte d'environ 160 × 120 mm reste raisonnable. Vérifier sur le devis JLCPCB (2 et 4 couches) avant de figer la taille.
- **Composants faciles à souder** : 0805 pour les passifs, SOIC et SOT-23 pour les circuits, aucun BGA.

## 6. Firmware

- Dépôt **grblHAL/RP2040** : copier `boards/RP2350B_5X_map.h` en `boards/atelier_map.h`, ajuster le brochage et déclarer la carte dans `driver.h` / `my_machine.h`.
- Compilation avec le **SDK Pico** (VS Code + extension Raspberry Pi Pico), cible `pimoroni_pga2350` pour le RP2350B (indiqué par le README de grblHAL), ou une définition de carte maison pour la puce soudée.
- À reprendre de la Mega : Y doublé avec mise à l'équerre au homing, échelle de la broche 6000-24000, attente de la broche pendant les rampes du variateur (**[à vérifier]** le réglage équivalent dans grblHAL), linéarisation de la broche (inutile avec le convertisseur push-pull).
- CNCjs : contrôleur **Grbl**. grblHAL est compatible.

## 7. À vérifier avant de commander

1. Le flux principal de grblHAL sur l'UART (§4.3).
2. 5 ou 6 moteurs sur le RP2350B avec un fichier de brochage dédié (§2).
3. La prise en charge de la FRAM I2C, de l'extenseur I2C et de la manivelle (§3, §4.8).
4. Le courant AM26C31 → DM556 mesuré sur un vrai driver (§4.4).
5. La simulation du 0-10 V push-pull (§4.6).
6. Le schéma du cœur RP2350B comparé, broche par broche, au document « Hardware design with RP2350 » (§4.2).
7. ERC et DRC KiCad sans erreur, puis rendu 3D pour vérifier la sérigraphie et le placement des borniers.

## 8. Proposition pour le week-end

1. Lire « Hardware design with RP2350 » et `RP2350B_5X_map.h` dans le dépôt grblHAL/RP2040.
2. Choisir entre le PGA2350 et la puce soudée.
3. Remplir le tableau du §3 avec les vrais numéros de GPIO, en partant de `RP2350B_5X_map.h`.
4. Faire le schéma KiCad par feuilles hiérarchiques : alimentation, cœur, liaison Pi, moteurs, entrées, variateur, sorties, extras.
5. Garder le routage pour plus tard : valider d'abord le schéma (ERC), puis le relire, lancer l'ERC et le DRC, et générer les rendus.
