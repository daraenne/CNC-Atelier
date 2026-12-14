# Firmware et outils de la CNC sur la Pi 4 (créé le 11/12/2026)

La carte Grbl est branchée en USB sur la Pi 4 (`/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0`).
CNCjs (http://10.42.0.10:8000, service `cncjs.service`) l'utilise en temps normal :
**déconnecte CNCjs (bouton « Close ») avant toute commande ci-dessous**, les scripts refusent sinon.

## Contenu

| Chemin | Rôle |
|---|---|
| `grbl-1.1h/` | Grbl 1.1h (gnea/grbl, tag v1.1h.20190825), branche git `atelier` avec les modifications de l'atelier (`git log`, `git diff 40eb439`) |
| `grbl.sh` | compilation, flash, sauvegarde, restauration, réglages |
| `grbl_send.py` | envoi de commandes sans reset de la carte (HUPCL coupé, DTR maintenu ; seule la 1re ouverture après branchement réinitialise) |
| `reglages/grbl_1.1h.nc` | réglages `$` de la machine |
| `sauvegardes/` | flash + EEPROM lus avant chaque flash ; firmware 0.9j précédent |

## Commandes

    ./grbl.sh build            # compile (avr-gcc 14, make) ; refuse au-delà de 32256 octets
    ./grbl.sh flash            # sauvegarde, compile, flashe (EEPROM conservée), puis $I et ?
    ./grbl.sh etat             # $I, $$, $# et rapport d'état
    ./grbl.sh settings         # envoie reglages/grbl_1.1h.nc
    ./grbl.sh backup           # flash + EEPROM -> sauvegardes/<date>/
    ./grbl.sh flash-0.9j       # retour à l'ancien firmware
    ./grbl.sh restore-eeprom sauvegardes/<date>   # avec une sauvegarde faite sous 0.9j
    ./grbl_send.py '$$' '?' 'G91' 'G1 X1 F200'

## Modifications de Grbl 1.1h (branche `atelier`)

- `CNC_CARTE_TOUT_EN_UN` (`config.h`) : carte actuelle. STEP/DIR de Y et Z permutés (Y-MOT + Y2-MOT = Z),
  trois fins de course sur PB4 (D12), homing en 3 cycles (Z, X, Y), `LIMITS_TWO_SWITCHES_ON_AXES`.
  À commenter pour un Arduino Uno standard (brochage d'origine).
- `ENABLE_SOFTWARE_DEBOUNCE`.
- Broche : `$30=20000`, `$31=2000` et `SPINDLE_PWM_MIN_VALUE 26` (plancher de 10 % à S2000).
  Rampe `SPINDLE_RAMP_TIME_MS 3000` dans `spindle_sync()` (`spindle_control.c`) : toute hausse de S par
  le G-code monte en 3 s (0 à 100 %), Grbl attend la fin. Baisses, M5, reset et corrections en temps
  réel (overrides) restent instantanés. À désactiver avec le VFD, qui fait sa propre rampe.
- `DEFAULTS_CNC_ATELIER` (`defaults.h`) : les réglages de la machine sont les valeurs par défaut.
  Un effacement de l'EEPROM (passage 0.9j → 1.1h, chute du 5 V) redonne donc les bons réglages.
  Les origines G54-G59 sont, elles, remises à zéro.

## Différences 0.9j → 1.1h à connaître

- `$10` change de sens : `$10=1` = position machine (MPos). L'état des fins de course est toujours
  rapporté (`Pn:XYZ`, les trois lettres à la fois puisqu'elles partagent PB4).
- Nouveaux : `$30`/`$31` (plage de vitesse broche), `$32` (mode laser, à 0), jog `$J=`, corrections
  de vitesse en temps réel, messages d'erreur numérotés.

## Outils de diagnostic (`outils/`, 11/12/2026)

- `surveille_pn.py [s]` : relève les changements de l entrée fin de course (`Pn:`), sans mouvement. **Mettre `$21=0` pendant le test** : sinon la 1re obstruction déclenche l alarme et Grbl 1.1h se fige jusqu à un reset.
- `degage_z.py` : `$X` puis descente de Z par pas de 1 mm (5 max) jusqu à libérer la fourche, +2 mm.
- `homing_bride.py` / `homing_bride2.py` : homing avec courses bornées (`$130-132` = 2 ou 1 mm, `$27=0.4` pour le 2), restauration des réglages ensuite.
- `homing_complet.py` : `$H` avec journal horodaté (OK le 11/12/2026 : -299 / -1 / -1 en 10 s).

## Broche à variateur (HS320 + HTZ80), préparée le 2026-12-11

- Branche git `vfd` de `grbl-1.1h` (issue de `atelier`) : D13 = marche du variateur (`USE_SPINDLE_DIR_AS_ENABLE_PIN`), `SPINDLE_ENABLE_OFF_WITH_ZERO_SPEED`, `SPINDLE_PWM_MIN_VALUE 64`, rampe 9 s, défauts `$30=24000` `$31=6000`. Compilée, **pas flashée**.
- Réglages : `reglages/grbl_1.1h_vfd.nc`, envoyés par `./grbl.sh settings reglages/grbl_1.1h_vfd.nc` (sans argument, `settings` envoie `grbl_1.1h.nc`).
- Passage : `cd grbl-1.1h && git checkout vfd && cd .. && ./grbl.sh flash`. Retour : `git checkout atelier`, puis flash et `./grbl.sh settings`.
- Détails (paramètres du variateur, câblage, essais) : `Docs/VFD et Broche 1.5kW/Parametrage_HS320_broche.md` dans le projet CNC du PC.

## Mega ADK + grbl-Mega-5X (nouvelle machine), depuis le 2026-12-14

- La carte tout-en-un (ATmega328P) est débranchée. La Mega ADK R3 (USB `2341:0044`, `/dev/ttyACM0`, `/dev/serial/by-id/usb-Arduino*0044*-if00`) porte **grbl-Mega-5X 1.2i**, dépôt `grbl-mega-5x/`, branche `atelier` (commit 1310557).
- Script : `./mega.sh build|backup|flash|settings [f.nc]|etat|envoie 'cmd'...` (bootloader stk500v2, `avrdude -c wiring`). Réglages de banc : `reglages/mega_5x.nc`.
- Axes : X, Y, Z + Y2 (axe 4 nommé Y, sortie E0 RAMPS : STEP D26, DIR D28, EN D24, fin de course D42). Homing Z, X, puis Y + Y2 (mise à l'équerre). Broche : marche D4, PWM D8 (244 Hz depuis le commit eadab25, compilé, à flasher ; 1,95 kHz avant), échelle 0-24000, plancher 6000, attente des rampes du variateur (8 s / 12 s pleine échelle).
- Détails : `Docs/VFD et Broche 1.5kW/Parametrage_HS320_broche.md` dans le projet CNC du PC.
