#!/usr/bin/env python3
"""Homing complet ($H) a courses normales, journal horodate des messages de Grbl."""
import serial, termios, time

s = serial.Serial("/dev/ttyUSB0", 115200, timeout=0.1)
a = termios.tcgetattr(s.fd); a[2] &= ~termios.HUPCL; termios.tcsetattr(s.fd, termios.TCSANOW, a)
time.sleep(0.3); s.reset_input_buffer()
t0 = time.time()


def log(m):
    print(f"{time.time() - t0:6.2f} s  {m}", flush=True)


def etat():
    s.reset_input_buffer(); s.write(b"?"); time.sleep(0.3)
    return s.read(300).decode(errors="replace").strip()


d = etat()
log("depart : " + (d or "(muet)"))
if not d:
    raise SystemExit("Grbl muet : test annule")
if "Pn:" in d:
    raise SystemExit("fourche deja active au depart : test annule")
log("-> $H")
s.write(b"$H\n")
fin = time.time() + 200
while time.time() < fin:
    l = s.readline().decode(errors="replace").strip()
    if l:
        log("<- " + l)
        if l == "ok" or l.startswith("error"):
            break
        if l.startswith("ALARM"):
            time.sleep(1); log(s.read(500).decode(errors="replace").strip())
            break
else:
    log("pas de reponse en 200 s")
log("final : " + (etat() or "(muet)"))
