"""Test d'acceleration avec detection de pas perdus par mesure du point de declenchement des capteurs."""
import re, sys, time
import serial

PORT = 'COM5'
STEP = 0.02
# axe: (position de depart pres du capteur, sens vers le capteur, va-et-vient A, B)
AXES = {
    'Z': (-1.0, +1, -10.0, -90.0),
    'X': (-299.0, -1, -280.0, -80.0),
    'Y': (-1.0, +1, -20.0, -220.0),
}
CYCLES = 8

s = serial.Serial()
s.port, s.baudrate, s.timeout = PORT, 115200, 0.05
s.dtr = False; s.rts = False
s.open()
time.sleep(0.5); s.read(10000)


def send(line, timeout=10):
    s.write((line + '\n').encode())
    buf = ''
    t0 = time.time()
    while time.time() - t0 < timeout:
        buf += s.read(1000).decode(errors='replace')
        if 'ok' in buf or 'error' in buf or 'ALARM' in buf:
            break
    if 'error' in buf or 'ALARM' in buf:
        raise RuntimeError('%s -> %s' % (line, buf.strip()))
    return buf


def status():
    s.write(b'?')
    buf = ''
    t0 = time.time()
    while time.time() - t0 < 1:
        buf += s.read(500).decode(errors='replace')
        m = re.search(r'<([^>]*)>', buf)
        if m:
            st = m.group(1)
            mp = re.search(r'MPos:([-\d.]+),([-\d.]+),([-\d.]+)', st)
            lim = re.search(r'Lim:(\d+)', st)
            return st.split(',')[0], dict(zip('XYZ', map(float, mp.groups()))), lim.group(1) if lim else '000'
    raise RuntimeError('pas de rapport d etat')


def wait_idle(timeout=120):
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(0.05)
        st, pos, lim = status()
        if st == 'Idle':
            return pos, lim
        if st == 'Alarm':
            raise RuntimeError('Alarm')
    raise RuntimeError('timeout')


def measure(ax):
    start, d, _, _ = AXES[ax]
    send('G90 G53 G1 %s%.3f F600' % (ax, start)); wait_idle()
    pos, lim = wait_idle()
    if '1' in lim:
        raise RuntimeError('capteur deja actif au depart %s' % ax)
    for i in range(int(2.5 / STEP)):
        send('G91 G1 %s%.3f F30' % (ax, d * STEP))
        pos, lim = wait_idle()
        if '1' in lim:
            trig = pos[ax]
            send('G90 G53 G1 %s%.3f F300' % (ax, start)); wait_idle()
            return trig
    raise RuntimeError('capteur %s non vu' % ax)


def shake(ax):
    _, _, a, b = AXES[ax]
    send('G90')
    for _ in range(CYCLES):
        send('G53 G0 %s%.1f' % (ax, a), 30)
        send('G53 G0 %s%.1f' % (ax, b), 30)
    wait_idle(300)


try:
    print(send('$H', 300).strip())
    send('$20=0'); send('$21=0')
    before = {ax: measure(ax) for ax in AXES}
    print('Avant  :', before, flush=True)
    send('G53 G0 Z-10'); wait_idle()
    for ax in AXES:
        t0 = time.time(); shake(ax)
        print('Va-et-vient %s fait en %.1f s' % (ax, time.time() - t0), flush=True)
        send('G53 G0 Z-10'); wait_idle()
    after = {ax: measure(ax) for ax in AXES}
    print('Apres  :', after)
    for ax in AXES:
        print('%s : ecart %.3f mm (%d pas)' % (ax, after[ax] - before[ax], round((after[ax] - before[ax]) * 800)))
finally:
    try:
        wait_idle(60)
    except Exception as e:
        print('wait_idle final :', e)
    for c in ('$21=1', '$20=1', 'G90'):
        try:
            print(c, send(c).strip())
        except Exception as e:
            print(c, 'ECHEC', e)
    st, pos, lim = status()
    print('Fin :', st, pos, lim)
    s.close()
