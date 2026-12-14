#!/bin/bash
# Firmware grbl-Mega-5X de la Mega ADK (nouvelle machine), pilote depuis la Pi 4 (carte branchee en USB).
#   ./mega.sh build            compile grbl-mega-5x/ (branche atelier) -> grbl-mega-5x/grbl.hex
#   ./mega.sh backup           lit flash + EEPROM -> sauvegardes/mega_<date>/
#   ./mega.sh flash            compile, sauvegarde puis flashe (EEPROM conservee)
#   ./mega.sh settings [f.nc]  envoie reglages/mega_5x.nc (ou f.nc) puis affiche $$
#   ./mega.sh etat             $I, $$, $# et rapport d'etat
#   ./mega.sh envoie 'cmd'...  envoie des commandes (comme grbl_send.py)
# Le port doit etre libre : deconnecte CNCjs avant.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
PORT="${PORT:-$(ls /dev/serial/by-id/usb-Arduino*0044*-if00 2>/dev/null | head -1)}"
SRC="$ICI/grbl-mega-5x"
MAX=253952   # 256 Ko - 8 Ko de bootloader

port_libre() {
  [ -n "$PORT" ] && [ -e "$PORT" ] || { echo "Mega ADK absente (USB 2341:0044)." >&2; exit 1; }
  if fuser "$PORT" >/dev/null 2>&1; then
    echo "Port occupe (sans doute CNCjs) : deconnecte-le d'abord." >&2; exit 1
  fi
}
avr() { stty -F "$PORT" hupcl; avrdude -q -p atmega2560 -c wiring -P "$PORT" -b 115200 "$@"; }
envoie() { python3 "$ICI/grbl_send.py" --port "$PORT" "$@"; }

build() {
  make -C "$SRC" clean >/dev/null
  make -C "$SRC" 2>&1 | grep -E "error|warning" || true
  [ -f "$SRC/grbl.hex" ] || { echo "Compilation echouee." >&2; exit 1; }
  local taille; taille=$(avr-size "$SRC/build/main.elf" | awk 'NR==2{print $1}')
  if [ "$taille" -gt $MAX ]; then echo "Trop gros : $taille > $MAX octets." >&2; exit 1; fi
  echo "OK : $SRC/grbl.hex ($taille octets, commit $(git -C "$SRC" rev-parse --short HEAD))"
}
backup() {
  port_libre
  local d; d="$ICI/sauvegardes/mega_$(date +%Y-%m-%d_%H%M%S)"; mkdir -p "$d"
  avr -U "flash:r:$d/flash.hex:i" -U "eeprom:r:$d/eeprom.hex:i"
  echo "Sauvegarde : $d"
}

case "${1:-}" in
  build)  build ;;
  backup) backup ;;
  flash)
    build; backup
    avr -D -U "flash:w:$SRC/grbl.hex:i"
    sleep 3; envoie '$I' '?' ;;
  settings) port_libre; envoie -f "${2:-$ICI/reglages/mega_5x.nc}" '$$' ;;
  etat)     port_libre; envoie '$I' '$$' '$#' '?' ;;
  envoie)   port_libre; shift; envoie "$@" ;;
  *) sed -n '2,9p' "$0"; exit 1 ;;
esac
