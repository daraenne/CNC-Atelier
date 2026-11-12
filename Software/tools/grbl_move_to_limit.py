"""Deplace un axe jusqu'a son capteur de fin de course en utilisant les limites materielles.

Active $21=1, lance le mouvement, attend l'alarme "Hard limit" (ou la fin du mouvement si le
capteur n'est jamais vu), puis reset (Ctrl-X), deverrouille ($X), remet $21=0 et degage l'axe.

    python grbl_move_to_limit.py --axis Z --dist 170 --feed 300 --backoff 2
    (dist signee : +170 = vers le +, -50 = vers le -)

Apres une alarme de limite materielle, Grbl bloque tout (meme les rapports d'etat) jusqu'au
Ctrl-X : la position affichee n'est plus fiable, il faudra refaire un homing.
"""
import argparse
import time

import serial


def readall(s, wait=0.3):
    time.sleep(wait)
    return s.read(4096).decode(errors='replace')


def cmd(s, line, wait=0.4):
    s.write((line + '\n').encode())
    r = readall(s, wait)
    print('>> %s\n%s' % (line, r.strip()))
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', default='COM5')
    ap.add_argument('--axis', required=True, choices=['X', 'Y', 'Z'])
    ap.add_argument('--dist', type=float, required=True, help='distance max signee (mm)')
    ap.add_argument('--feed', type=float, default=300)
    ap.add_argument('--backoff', type=float, default=2, help='degagement apres detection (mm)')
    a = ap.parse_args()

    s = serial.Serial()
    s.port, s.baudrate, s.timeout = a.port, 115200, 0.1
    s.dtr = False
    s.rts = False
    s.open()
    init = readall(s, 0.5)
    if 'Grbl' in init or not init:
        init += readall(s, 2)
    s.write(b'\r\n')
    readall(s, 0.5)

    s.write(b'?')
    st = readall(s)
    print('Etat initial :', st.strip())
    if 'Lim:000' not in st:
        print('!! Un capteur est deja declenche (ou etat illisible) : abandon.')
        s.close()
        return

    cmd(s, '$21=1')
    cmd(s, 'G21 G91')
    s.write(('G1 %s%.3f F%.0f\n' % (a.axis, a.dist, a.feed)).encode())
    print('>> G1 %s%.3f F%.0f' % (a.axis, a.dist, a.feed))

    timeout = abs(a.dist) / a.feed * 60 + 10
    t0, buf, hit, running = time.time(), '', False, False
    while time.time() - t0 < timeout:
        s.write(b'?')
        r = readall(s, 0.2)
        buf = (buf + r)[-400:]
        if 'ALARM' in r or 'Reset to continue' in r:
            hit = True
            break
        # Ne considerer la fin du mouvement qu'apres l'avoir vu demarrer : un ancien rapport
        # "<Idle" encore en tampon a deja fait croire a une fin de mouvement.
        states = [l for l in r.split('\r\n') if l.startswith('<')]
        if states and states[-1].startswith('<Run'):
            running = True
        elif running and states and states[-1].startswith('<Idle'):
            break
    print(('Capteur atteint apres %.1f s' if hit else '!! Mouvement termine SANS detection (%.1f s)') % (time.time() - t0))
    print(buf.strip()[-300:])

    if hit:
        # Attendre que Grbl soit entre dans son blocage "[Reset to continue]" : un Ctrl-X envoye
        # juste apres "ALARM: Hard limit" peut arriver trop tot et etre perdu.
        t1 = time.time()
        while 'Reset to continue' not in buf and time.time() - t1 < 2:
            buf += readall(s, 0.2)
        for _ in range(3):
            s.write(b'\x18')
            r = readall(s, 2.5)
            print('>> CTRL-X\n' + r.strip())
            if 'Grbl' in r:
                break
        cmd(s, '$X')
    cmd(s, '$21=0')
    if hit and a.backoff:
        back = -a.backoff if a.dist > 0 else a.backoff
        cmd(s, 'G21 G91')
        cmd(s, 'G1 %s%.3f F%.0f' % (a.axis, back, a.feed))
        time.sleep(abs(back) / a.feed * 60 + 1)
    cmd(s, 'G90')
    s.write(b'?')
    print('Etat final :', readall(s).strip())
    s.close()


if __name__ == '__main__':
    main()
