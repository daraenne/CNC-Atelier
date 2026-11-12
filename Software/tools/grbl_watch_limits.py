"""Surveille l'etat des entrees de fins de course de Grbl et affiche chaque changement.

Necessite $10=19 (bit 16 = etat des broches de limite dans le rapport d'etat).
Grbl affiche Lim:ZYX (1 = entree a la masse, donc capteur declenche pour un contact NO).

    python grbl_watch_limits.py --port COM5 --duration 90
"""
import argparse
import re
import time

import serial


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', default='COM5')
    ap.add_argument('--duration', type=float, default=90)
    a = ap.parse_args()

    s = serial.Serial()
    s.port, s.baudrate, s.timeout = a.port, 115200, 0.1
    s.dtr = False
    s.rts = False
    s.open()
    time.sleep(0.5)
    s.read(4096)

    last, t0 = None, time.time()
    print('Surveillance %.0f s (Lim:ZYX)...' % a.duration, flush=True)
    while time.time() - t0 < a.duration:
        s.write(b'?')
        time.sleep(0.1)
        m = re.search(r'Lim:(\d{3})', s.read(4096).decode(errors='replace'))
        if m and m.group(1) != last:
            last = m.group(1)
            z, y, x = last
            on = [n for n, v in (('X', x), ('Y', y), ('Z', z)) if v == '1']
            print('%6.1f s  Lim:%s  -> %s' % (time.time() - t0, last, ', '.join(on) or 'aucune'), flush=True)
    s.close()


if __name__ == '__main__':
    main()
