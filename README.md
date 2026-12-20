# CNC-Atelier

CNC 3 axes construite et mise au point à la maison : une première version de gravure (V1), puis une refonte en cours (V2) avec broche 1,5 kW refroidie à l'eau, vis à billes et une carte de commande grblHAL dessinée sur mesure.

## V1 : CNC de gravure (octobre-novembre 2026)

- **Mécanique MK1** (SolidWorks, [`Meca/MK1`](Meca/MK1)) : un module linéaire par axe (rail MGN12 ou SBR12, vis trapézoïdale TR8x2, moteur NEMA), pièces imprimées en PA12-CF. Courses : 300 × 300 × 200 mm.
- **Commande** : carte Grbl tout-en-un (ATmega328P), drivers TMC2209 en 1/8 de pas, **Grbl 0.9j modifié** ([`Software/firmware/grbl-src`](Software/firmware/grbl-src)) :
  - signaux STEP/DIR de Y et Z permutés pour coller au câblage de la carte ;
  - les trois fins de course (fourches optiques) partagées sur une seule entrée (PB4), homing en 3 cycles ;
  - anti-rebond logiciel ;
  - montée progressive de la broche RS775 (son alimentation se met en sécurité sur un démarrage direct) et consigne en tr/min réels.
- **Mise en service** : [`Docs/Rapport_parametrage_GRBL_2026-10-03.md`](Docs/Rapport_parametrage_GRBL_2026-10-03.md), réglages dans [`Software/config`](Software/config).
- **Outils Python** ([`Software/tools`](Software/tools)) : envoi de commandes, surveillance des fins de course, test d'accélération (pas perdus mesurés aux capteurs), test de la sonde, génération de G-code de test et de surfaçage.

## V2 : refonte (depuis décembre 2026)

- **Interface** : Raspberry Pi 4 avec CNCjs (interface web, utilisable depuis une tablette).
- **Étape 1, Arduino Mega ADK sous [grbl-Mega-5X](https://github.com/fra589/grbl-Mega-5X)** : deux moteurs sur Y avec mise à l'équerre au homing, commande du variateur. Modifications sous forme de patchs dans [`Software/pi/patches`](Software/pi/patches), scripts de compilation et de flash depuis la Pi dans [`Software/pi`](Software/pi).
- **Broche HTZ80 1,5 kW** (24 000 tr/min, ER11, refroidie à l'eau) sur un variateur **HLTNC HS320** commandé par son bornier : marche par optocoupleur et consigne 0-10 V isolée, calibrée et corrigée dans le firmware. Paramétrage, câblage et essais : [`Docs/VFD et Broche 1.5kW/Parametrage_HS320_broche.md`](Docs/VFD%20et%20Broche%201.5kW/Parametrage_HS320_broche.md). Calibration de la consigne (modèle du convertisseur, correction par segments) : notebook [`Calibration_0-10V.ipynb`](Docs/VFD%20et%20Broche%201.5kW/Calibration_0-10V.ipynb). Simulation du futur convertisseur push-pull (linéarité, ondulation, temps de réponse, choix de l'optocoupleur) : [`Simulation_0-10V_push-pull.ipynb`](Docs/VFD%20et%20Broche%201.5kW/Simulation_0-10V_push-pull.ipynb).
- **Étape 2, carte de commande maison sous [grblHAL](https://github.com/grblHAL)** autour d'un **RP2350B** (KiCad, [`Hardware/ControllerCNC`](Hardware/ControllerCNC)) :
  - liaison série isolée avec la Pi ;
  - sorties différentielles RS-422 vers des drivers DM556 (6 axes) ;
  - entrées 24 V isolées pour des capteurs inductifs ;
  - commande isolée du variateur, relais 24 V.

  Cahier des charges et nomenclature : [`Docs/PCB_grblHAL`](Docs/PCB_grblHAL). Firmware : [grblHAL/RP2040](https://github.com/grblHAL/RP2040), en sous-module dans [`Software/firmware/RP2040`](Software/firmware/RP2040).
- Mécanique prévue : NEMA 23, rails HGR15, vis à billes SFU1605, deux moteurs sur Y.

Suivi détaillé, décisions et prochaines étapes : [`Docs/Suivi_projet.md`](Docs/Suivi_projet.md).

## Organisation

| Dossier | Contenu |
|---|---|
| `Meca/MK1` | Pièces et assemblage SolidWorks de la V1, projets d'impression 3D (`.3mf`) |
| `Hardware/ControllerCNC` | Schéma KiCad 10 de la carte grblHAL RP2350B, bibliothèque de composants |
| `Software/firmware` | Grbl 0.9j modifié (sources et `.hex`), script de compilation et de flash `grbl.ps1`, sauvegardes de cartes, grblHAL (sous-module) |
| `Software/pi` | Ce qui tourne sur la Pi 4 : patchs Grbl 1.1h et grbl-Mega-5X, scripts `grbl.sh` et `mega.sh`, réglages, outils de diagnostic |
| `Software/tools` | Outils Python (pyserial) pour la carte Grbl |
| `Software/gcode`, `Software/config` | G-code de test et de surfaçage, réglages Grbl (`$$`) |
| `Docs` | Rapport de mise en service, suivi, fiche du variateur, cahier des charges, photos, [liens vers les fiches techniques](Docs/Fiches_techniques.md) |
| `outils/hooks` | Contrôles git du dépôt |

## Commandes

Carte Grbl tout-en-un branchée sur le PC (Windows, PowerShell), depuis `Software/firmware/` :

```powershell
.\grbl.ps1 build          # compile grbl-src -> build\grbl.hex (arduino-cli, carte arduino:avr:uno)
.\grbl.ps1 flash          # compile + flashe (avrdude, EEPROM conservée)
.\grbl.ps1 backup         # lit flash + EEPROM -> backups\<date>\
.\grbl.ps1 restore-eeprom # réécrit l'EEPROM depuis la sauvegarde la plus récente
.\grbl.ps1 settings       # envoie config\grbl_settings.nc puis affiche $$
```

Envoi de commandes : `python Software/tools/grbl_send.py --port COM5 '$$' '?' 'G91' 'G1 X1 F200' WAITIDLE`.

Sur la Pi 4 (dossier `~/cnc`, voir [`Software/pi/LISEZMOI.md`](Software/pi/LISEZMOI.md)) : `./grbl.sh build|flash|backup|settings|etat` pour Grbl 1.1h, `./mega.sh build|flash|backup|settings|etat` pour la Mega. Les patchs s'appliquent avec `git am` sur les dépôts d'origine ([gnea/grbl](https://github.com/gnea/grbl) @ `40eb439`, [fra589/grbl-Mega-5X](https://github.com/fra589/grbl-Mega-5X) @ `baaa1be`).

Après un clone : `git submodule update --init --recursive` pour récupérer grblHAL.

## Licences

| Partie | Licence |
|---|---|
| Firmware et logiciels (`Software/`, `outils/`) ; Grbl et ses dérivés restent sous leur licence d'origine, la GPLv3 | [GPL-3.0](LICENSES/GPL-3.0.txt) |
| Matériel : carte KiCad (`Hardware/`) et mécanique (`Meca/`) | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| Documentation et photos (`Docs/`, ce README) | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |

Les fiches techniques des fabricants ne sont pas incluses : voir [`Docs/Fiches_techniques.md`](Docs/Fiches_techniques.md).
