#!/usr/bin/env python3
"""Releve les changements de l'entree fin de course (champ Pn:) a ~20 Hz pendant N secondes. Aucun mouvement."""
import sys, serial, termios, time

duree = float(sys.argv[1]) if len(sys.argv) > 1 else 45
s = serial.Serial("/dev/ttyUSB0", 115200, timeout=0.05)
a = termios.tcgetattr(s.fd); a[2] &= ~termios.HUPCL; termios.tcsetattr(s.fd, termios.TCSANOW, a)
time.sleep(0.3); s.reset_input_buffer()
t0 = time.time(); prec = None; n = 0; actifs = 0; debut_actif = None
print(f"surveillance {duree:.0f} s", flush=True)
while time.time() - t0 < duree:
    s.write(b"?"); time.sleep(0.05)
    r = s.read(200).decode(errors="replace")
    i = r.find("<"); j = r.find(">", i)
    if i < 0 or j < 0:
        continue
    rap = r[i:j + 1]; n += 1
    actif = "Pn:" in rap and any(c in rap.split("Pn:")[1].split("|")[0].split(">")[0] for c in "XYZ")
    if actif != prec:
        t = time.time() - t0
        if actif:
            actifs += 1; debut_actif = t
            print(f"{t:6.2f} s  ACTIVE   (obstruction n°{actifs})  {rap}", flush=True)
        else:
            d = f", duree {t - debut_actif:.2f} s" if debut_actif is not None else ""
            print(f"{t:6.2f} s  libre{d}  {rap}", flush=True)
        prec = actif
print(f"fin : {n} rapports lus, {actifs} obstructions vues")
