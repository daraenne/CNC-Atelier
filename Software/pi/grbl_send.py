#!/usr/bin/env python3
"""Envoie des commandes ou un fichier a Grbl et affiche les reponses.

Ouvre le port sans reset (HUPCL coupe, DTR maintenu) : la position et l'etat de Grbl sont
conserves, sauf a la toute premiere ouverture apres le branchement de la carte.
Exemples :
  grbl_send.py '$I' '$$' '?'
  grbl_send.py -f reglages/grbl_1.1h.nc '$$'
Refuse de s'executer si un autre programme (CNCjs) tient deja le port.
"""
import argparse
import subprocess
import sys
import termios
import time

import serial

PORT = "/dev/serial/by-id/usb-1a86_USB_Serial-if00-port0"


def port_occupe(port):
    r = subprocess.run(["fuser", port], capture_output=True, text=True)
    return r.stdout.strip()


def lire_jusqua_ok(s, delai=5.0):
    lignes, fin = [], time.time() + delai
    while time.time() < fin:
        ligne = s.readline().decode(errors="replace").strip()
        if not ligne:
            continue
        lignes.append(ligne)
        if ligne == "ok" or ligne.startswith("error") or ligne.startswith("ALARM"):
            break
    return lignes


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("commandes", nargs="*", help="commandes Grbl ('?' = rapport d'etat)")
    p.add_argument("-f", "--fichier", help="fichier de commandes a envoyer avant les autres (lignes ; et ( ignorees)")
    p.add_argument("--port", default=PORT)
    a = p.parse_args()

    pid = port_occupe(a.port)
    if pid:
        sys.exit(f"Port occupe (processus {pid}, sans doute CNCjs) : deconnecte-le d'abord.")

    lignes = []
    if a.fichier:
        with open(a.fichier, encoding="utf-8") as f:
            for l in f:
                l = l.split(";")[0].strip()
                if l and not l.startswith("("):
                    lignes.append(l)
    lignes += a.commandes

    # Sous Linux, l'ouverture monte DTR et la fermeture le redescend (HUPCL) : chaque front
    # reinitialise l'ATmega. On laisse DTR actif et on coupe HUPCL : seule la toute premiere
    # ouverture apres le branchement provoque un reset, les suivantes n'en font plus.
    s = serial.Serial(a.port, 115200, timeout=0.3)
    attr = termios.tcgetattr(s.fd)
    attr[2] &= ~termios.HUPCL
    termios.tcsetattr(s.fd, termios.TCSANOW, attr)
    # Synchronisation : attend un "ok" ; si la carte vient de redemarrer, attend la banniere.
    s.reset_input_buffer()
    fin = time.time() + 5
    while time.time() < fin:
        s.write(b"\n")
        rep = lire_jusqua_ok(s, 1.5)
        if any(r.startswith("Grbl") for r in rep):
            print("(la carte a redemarre a l'ouverture du port)")
        if rep and rep[-1] == "ok":
            break
    s.reset_input_buffer()
    erreurs = 0
    for c in lignes:
        if c == "?":
            s.write(b"?")
            time.sleep(0.3)
            print("?  ->", s.read(500).decode(errors="replace").strip())
            continue
        s.write((c + "\n").encode())
        rep = lire_jusqua_ok(s)
        if len(rep) == 1:
            print(f"{c}  ->  {rep[0]}")
        else:
            print(f"{c}")
            for r in rep:
                print("   ", r)
        if rep and (rep[-1].startswith("error") or rep[-1].startswith("ALARM")):
            erreurs += 1
    s.close()
    sys.exit(1 if erreurs else 0)


if __name__ == "__main__":
    main()
