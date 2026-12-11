#!/usr/bin/env python3
"""Deverrouille Grbl et descend Z par pas de 1 mm (max 5) jusqu'a liberation de l'entree fin de course."""
import serial, termios, time

s = serial.Serial("/dev/ttyUSB0", 115200, timeout=0.2)
a = termios.tcgetattr(s.fd); a[2] &= ~termios.HUPCL; termios.tcsetattr(s.fd, termios.TCSANOW, a)
time.sleep(0.3); s.reset_input_buffer()


def etat():
    s.reset_input_buffer(); s.write(b"?"); time.sleep(0.25)
    return s.read(300).decode(errors="replace").strip()


def cmd(c, attente=3):
    s.write((c + "\n").encode()); fin = time.time() + attente; rep = []
    while time.time() < fin:
        l = s.readline().decode(errors="replace").strip()
        if l:
            rep.append(l)
        if l == "ok" or l.startswith("error") or l.startswith("ALARM"):
            break
    return rep


def attendre_fin():
    for _ in range(60):
        e = etat()
        if e.startswith("<Idle") or e.startswith("<Alarm"):
            return e
        time.sleep(0.2)
    return etat()


print("depart :", etat())
print("$X ->", cmd("$X"))
libre_a = None
for mm in range(1, 6):
    r = cmd("$J=G91 G21 Z-1 F100")
    e = attendre_fin()
    print("descente", mm, "mm :", r[-1] if r else "pas de reponse", "|", e)
    if e.startswith("<Alarm") or (r and r[-1] != "ok"):
        print("ALARME ou refus : arret")
        break
    if "Pn:" not in e:
        libre_a = mm
        break
if libre_a:
    r = cmd("$J=G91 G21 Z-2 F100"); e = attendre_fin()
    print("fourche liberee apres", libre_a, "mm, +2 mm de degagement :", e)
else:
    print("entree toujours active ou arret : pas d'autre mouvement")
