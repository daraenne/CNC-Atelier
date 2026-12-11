#!/usr/bin/env python3
"""Homing a course bridee ($130-132 = 2 mm -> recherche 3 mm max par axe), journal horodate,
puis restauration des courses 300/300/200 quoi qu'il arrive."""
import serial, termios, time

s = serial.Serial("/dev/ttyUSB0", 115200, timeout=0.1)
a = termios.tcgetattr(s.fd); a[2] &= ~termios.HUPCL; termios.tcsetattr(s.fd, termios.TCSANOW, a)
time.sleep(0.3); s.reset_input_buffer()
t0 = time.time()


def log(m):
    print(f"{time.time() - t0:6.2f} s  {m}", flush=True)


def lire(attente, arret=("ok", "error", "ALARM")):
    fin = time.time() + attente; rep = []
    while time.time() < fin:
        l = s.readline().decode(errors="replace").strip()
        if l:
            rep.append(l); log("<- " + l)
            if l == "ok" or l.startswith("error") or l.startswith("ALARM"):
                break
    return rep


def etat():
    s.reset_input_buffer(); s.write(b"?"); time.sleep(0.3)
    return s.read(300).decode(errors="replace").strip()


def cmd(c, attente=3):
    log("-> " + c); s.write((c + "\n").encode()); return lire(attente)


def debloque():
    e = etat()
    if not e:
        log("Grbl muet : reset logiciel (Ctrl-X)")
        s.write(b"\x18"); time.sleep(2); log(s.read(500).decode(errors="replace").strip()); e = etat()
    return e


try:
    d = debloque(); log("depart : " + d)
    if "Pn:" in d:
        raise SystemExit("fourche deja active au depart : test annule")
    for c in ("$130=1", "$131=1", "$132=1", "$27=0.4"):
        cmd(c)
    log("-> $H")
    s.write(b"$H\n")
    rep = []
    fin = time.time() + 60
    while time.time() < fin:
        l = s.readline().decode(errors="replace").strip()
        if l:
            rep.append(l); log("<- " + l)
            if l == "ok" or l.startswith("error"):
                break
            if l.startswith("ALARM"):
                lire(1.0)  # messages qui suivent l'alarme
                break
    log("apres homing : " + (etat() or "(muet)"))
finally:
    log("restauration des courses : " + debloque())
    for c in ("$130=300", "$131=300", "$132=200", "$27=1"):
        cmd(c)
    r = cmd("$$", 3)
    log("courses : " + " ".join(l for l in r if l.startswith("$13") or l.startswith("$27")))
    log("final : " + etat())
