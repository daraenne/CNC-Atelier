"""Petit outil d'envoi de commandes a une carte Grbl via le port serie.

Exemples :
    python grbl_send.py '$$' '?'                       # lire les reglages et l'etat
    python grbl_send.py --port COM5 'G91' 'G1 X1 F200' WAITIDLE
    python grbl_send.py -f ..\\config\\grbl_settings.nc   # envoyer un fichier ligne par ligne

Mots-cles speciaux (a la place d'une commande) :
    ?          demande d'etat temps reel
    CTRLX      reset logiciel (Ctrl-X)
    WAITIDLE   attend que la machine soit revenue en Idle
    SLEEPn     pause de n secondes (ex : SLEEP3)

Le port est ouvert avec DTR/RTS a False pour ne pas reseter la carte
(le reset a l'ouverture faisait decrocher le CH340). L'API .NET SerialPort
ne fonctionne pas avec ce CH340 : utiliser pyserial (pip install pyserial).
"""
import argparse
import time

import serial


def send(s, c):
    if c.startswith('SLEEP'):
        time.sleep(float(c[5:]))
        return
    if c == '?':
        s.write(b'?')
        time.sleep(0.3)
        print('>> ?\n' + s.read(4096).decode(errors='replace').strip())
        return
    if c == 'CTRLX':
        s.write(b'\x18')
        time.sleep(1.5)
        print('>> CTRL-X\n' + s.read(4096).decode(errors='replace').strip())
        return
    if c == 'WAITIDLE':
        for _ in range(2000):
            s.write(b'?')
            time.sleep(0.15)
            r = s.read(4096).decode(errors='replace')
            if '<Idle' in r or '<Alarm' in r:
                print('>> WAITIDLE ' + r.strip())
                break
        return
    s.write((c + '\n').encode())
    out, t0 = '', time.time()
    timeout = 300 if c.upper().startswith('$H') else 5  # le homing ne repond qu'une fois termine
    while time.time() - t0 < timeout:
        out += s.read(4096).decode(errors='replace')
        if out.rstrip().endswith('ok') or 'error' in out or 'ALARM' in out:
            break
    print('>> ' + c + '\n' + out.strip())


def main():
    ap = argparse.ArgumentParser(description='Envoi de commandes Grbl')
    ap.add_argument('--port', default='COM5')
    ap.add_argument('--baud', type=int, default=115200)
    ap.add_argument('-f', '--file', help='fichier de commandes (une par ligne, ; = commentaire)')
    ap.add_argument('cmds', nargs='*')
    a = ap.parse_args()

    # Le fichier passe AVANT les commandes de la ligne de commande (ex. -f reglages.nc '$$' :
    # le $$ final relit bien les reglages appliques).
    cmds = []
    if a.file:
        with open(a.file, encoding='utf-8') as fh:
            for line in fh:
                line = line.split(';', 1)[0].strip()
                if line:
                    cmds.append(line)
    cmds += a.cmds

    s = serial.Serial()
    s.port, s.baudrate, s.timeout = a.port, a.baud, 0.2
    s.dtr = False
    s.rts = False
    s.open()
    time.sleep(0.5)
    init = s.read(4096).decode(errors='replace')
    if 'Grbl' in init or not init:
        # La carte a pu redemarrer a l'ouverture (premier acces apres branchement) :
        # le bootloader + init Grbl prend ~2 s, sinon les premieres commandes sont perdues.
        time.sleep(2)
    s.write(b'\r\n')
    time.sleep(0.5)
    init += s.read(4096).decode(errors='replace')
    if init.strip():
        print('[init]', init.strip())
    for c in cmds:
        send(s, c)
    s.close()


if __name__ == '__main__':
    main()
