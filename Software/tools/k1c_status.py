"""Lecture (seule) de l'etat de la Creality K1C via son WebSocket Creality Print (port 9999).

    python k1c_status.py [--ip 192.168.1.11] [--secondes 8] [--brut]

N'envoie aucune commande a l'imprimante (hors "heart_beat" si elle en demande un) : ecoute les messages
JSON qu'elle diffuse et affiche un resume (etat, progression, temperatures, fichier, couche).
--snapshot enregistre aussi une image de la camera (port 8080).
"""
import argparse
import json
import time
import urllib.request

import websocket

CLES = [
    ('state', 'etat'), ('printProgress', 'progression %'), ('printFileName', 'fichier'),
    ('printJobTime', 'duree impression s'), ('printLeftTime', 'temps restant s'),
    ('layer', 'couche'), ('TotalLayer', 'couches totales'),
    ('nozzleTemp', 'buse C'), ('targetNozzleTemp', 'buse consigne C'),
    ('bedTemp0', 'lit C'), ('targetBedTemp0', 'lit consigne C'), ('boxTemp', 'chambre C'),
    ('curFeedratePct', 'vitesse %'), ('fan', 'ventilateur'), ('err', 'erreur'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ip', default='192.168.1.11')
    ap.add_argument('--secondes', type=float, default=8)
    ap.add_argument('--brut', action='store_true')
    ap.add_argument('--snapshot')
    a = ap.parse_args()

    etat = {}
    ws = websocket.create_connection('ws://%s:9999' % a.ip, timeout=3)
    t0 = time.time()
    while time.time() - t0 < a.secondes:
        try:
            msg = ws.recv()
        except websocket.WebSocketTimeoutException:
            continue
        if not msg:
            continue
        if a.brut:
            print(msg[:600])
        try:
            d = json.loads(msg)
        except ValueError:
            if 'heart_beat' in msg:
                ws.send('ok')
            continue
        if isinstance(d, dict):
            if d.get('ModeCode') == 'heart_beat':
                ws.send(json.dumps({'ModeCode': 'heart_beat', 'msg': time.strftime('%Y-%m-%d %H:%M:%S')}))
                continue
            etat.update(d)
    ws.close()

    print('--- K1C %s ---' % a.ip)
    for k, nom in CLES:
        if k in etat:
            print('%-22s %s' % (nom, etat[k]))
    autres = sorted(k for k in etat if k not in dict(CLES))
    print('(autres champs : %s)' % ', '.join(autres))
    if a.snapshot:
        with urllib.request.urlopen('http://%s:8080/?action=snapshot' % a.ip, timeout=8) as r:
            open(a.snapshot, 'wb').write(r.read())
        print('image camera ->', a.snapshot)


if __name__ == '__main__':
    main()
