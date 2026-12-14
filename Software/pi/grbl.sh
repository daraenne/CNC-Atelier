#!/bin/bash
# Firmware Grbl de la CNC, pilote depuis la Pi 4 (carte branchee en USB).
#   ./grbl.sh build            compile grbl-1.1h/ -> grbl-1.1h/grbl.hex
#   ./grbl.sh backup           lit flash + EEPROM -> sauvegardes/<date>/
#   ./grbl.sh flash            sauvegarde, compile puis flashe Grbl 1.1h (EEPROM conservee)
#   ./grbl.sh flash-0.9j       revient au firmware 0.9j precedent (sauvegardes/grbl-0.9j-...hex)
#   ./grbl.sh restore-eeprom [dossier]   reecrit l'EEPROM d'une sauvegarde (la plus recente par defaut)
#   ./grbl.sh settings         envoie reglages/grbl_1.1h.nc puis affiche $$
#   ./grbl.sh etat             $I, $$, $# et rapport d'etat
# Le port doit etre libre : deconnecte CNCjs avant (bouton Close du widget Connection).
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PORT="${PORT:-/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0}"
SRC="$ICI/grbl-1.1h"
ANCIEN="$ICI/sauvegardes/grbl-0.9j-swapYZ-limPB4-debounce-ramp20k.hex"

port_libre() {
  [ -e "$PORT" ] || { echo "Carte absente ($PORT)." >&2; exit 1; }
  if fuser "$PORT" >/dev/null 2>&1; then
    echo "Port occupe (sans doute CNCjs) : deconnecte-le d'abord." >&2; exit 1
  fi
}
avr() { stty -F "$PORT" hupcl; avrdude -q -p atmega328p -c arduino -P "$PORT" -b 115200 "$@"; }

build() {
  make -C "$SRC" clean >/dev/null
  make -C "$SRC" 2>&1 | grep -E "error|text|main.elf" || true
  [ -f "$SRC/grbl.hex" ] || { echo "Compilation echouee." >&2; exit 1; }
  local taille; taille=$(avr-size "$SRC/build/main.elf" | awk 'NR==2{print $1}')
  if [ "$taille" -gt 32256 ]; then echo "Trop gros : $taille > 32256 octets." >&2; exit 1; fi
  echo "OK : $SRC/grbl.hex ($taille / 32256 octets, commit $(git -C "$SRC" rev-parse --short HEAD))"
}
backup() {
  port_libre
  local d; d="$ICI/sauvegardes/$(date +%Y-%m-%d_%H%M%S)"; mkdir -p "$d"
  avr -U "flash:r:$d/flash.hex:i" -U "eeprom:r:$d/eeprom.hex:i"
  echo "Sauvegarde : $d"
}

case "${1:-}" in
  build)  build ;;
  backup) backup ;;
  flash)
    build; backup
    avr -D -U "flash:w:$SRC/grbl.hex:i"
    sleep 3; python3 "$ICI/grbl_send.py" '$I' '?' ;;
  flash-0.9j)
    backup
    avr -D -U "flash:w:$ANCIEN:i"
    echo "Firmware 0.9j remis. Ses reglages : ./grbl.sh restore-eeprom <sauvegarde faite sous 0.9j>" ;;
  restore-eeprom)
    port_libre
    d="${2:-$(ls -d "$ICI"/sauvegardes/*/ | sort | tail -1)}"
    echo "EEPROM depuis $d"; avr -U "eeprom:w:${d%/}/eeprom.hex:i" ;;
  settings) python3 "$ICI/grbl_send.py" -f "${2:-$ICI/reglages/grbl_1.1h.nc}" '$$' ;;
  etat)     python3 "$ICI/grbl_send.py" '$I' '$$' '$#' '?' ;;
  *) sed -n '2,10p' "$0"; exit 1 ;;
esac
