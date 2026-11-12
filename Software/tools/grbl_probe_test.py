"""Test de l'entree sonde (A5) : lance un G38.2 et attend le contact plaque/outil.

    python grbl_probe_test.py --port COM5 --axis Z --dist -20 --feed 50 [--unlock] [--delay 5]

--unlock envoie $X avant (machine non referencee, par exemple moteurs hors tension pour un essai a vide).
Le palpage est relatif (G91). Affiche le resultat et la position de detection [PRB:...:1].
"""
import argparse
import time

import serial


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', default='COM5')
    ap.add_argument('--axis', default='Z', choices=['X', 'Y', 'Z'])
    ap.add_argument('--dist', type=float, default=-20)
    ap.add_argument('--feed', type=float, default=50)
    ap.add_argument('--unlock', action='store_true')
    ap.add_argument('--delay', type=float, default=5)
    a = ap.parse_args()

    s = serial.Serial()
    s.port, s.baudrate, s.timeout = a.port, 115200, 0.2
    s.dtr = False
    s.rts = False
    s.open()
    time.sleep(0.5)
    s.read(4096)
    s.write(b'\r\n')
    time.sleep(0.5)
    s.read(4096)

    def cmd(c, w=0.5):
        s.write((c + '\n').encode())
        time.sleep(w)
        r = s.read(4096).decode(errors='replace')
        print('>>', c, '|', r.strip(), flush=True)
        return r

    if a.unlock:
        cmd('$X')
    cmd('G21 G91')
    time.sleep(a.delay)
    line = 'G38.2 %s%.3f F%.0f' % (a.axis, a.dist, a.feed)
    print('>>', line, ' -> CONTACT A FAIRE MAINTENANT', flush=True)
    s.write((line + '\n').encode())
    t0, buf = time.time(), ''
    while time.time() - t0 < abs(a.dist) / a.feed * 60 + 15:
        buf += s.read(4096).decode(errors='replace')
        if 'ok' in buf or 'ALARM' in buf or 'error' in buf:
            break
    print('t = %.1f s | %s' % (time.time() - t0, buf.strip()))
    time.sleep(0.5)
    extra = s.read(4096).decode(errors='replace').strip()
    if extra:
        print(extra)
    s.write(b'?')
    time.sleep(0.3)
    print(s.read(4096).decode(errors='replace').strip())
    s.write(b'$#\n')
    time.sleep(0.6)
    print([l for l in s.read(4096).decode(errors='replace').split() if 'PRB' in l])
    cmd('G90')
    s.close()


if __name__ == '__main__':
    main()
