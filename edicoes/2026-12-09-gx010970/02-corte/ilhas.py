#!/usr/bin/env python3
"""Acha as ilhas de fala do bruto direto no envelope (sem depender dos tempos da transcrição, que esticam palavras por cima das
pausas longas de leitura) e diz, para cada uma, quanto do tempo o rosto está virado para a câmera (olhar.json).

Ilha = trecho em que o envelope (média de 50 ms) fica acima de LIM; buracos de menos de JUNTA ms não separam; ilhas de menos de
MIN ms são descartadas (estalos, cadeira). Grava 02-corte/ilhas.json: [{i, ini_ms, fim_ms, pico_db, camera}].

Uso: python3 02-corte/ilhas.py [LIM=-30] [JUNTA=350]"""
import os, sys, json, csv
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, '..', '01-bruto'); FD = 1001 / 24.0
env = np.array([float(r['db']) for r in csv.DictReader(open(os.path.join(B, 'envelope.csv')))])
sm = np.convolve(env, np.ones(5) / 5, mode='same')
LIM = float(sys.argv[1]) if len(sys.argv) > 1 else -30.0; JUNTA = int(sys.argv[2]) if len(sys.argv) > 2 else 350; MIN = 160
ol = np.array(json.load(open(os.path.join(AQUI, 'olhar.json'))))
print('envelope: p5', round(float(np.percentile(env, 5)), 1), 'p25', round(float(np.percentile(env, 25)), 1), 'p50', round(float(np.percentile(env, 50)), 1),
      'p75', round(float(np.percentile(env, 75)), 1), 'p95', round(float(np.percentile(env, 95)), 1), '· LIM', LIM)
q = sm > LIM; il = []; j = 0
while j < len(q):
    if q[j]:
        k = j
        while k + 1 < len(q) and q[k + 1]: k += 1
        il.append([j * 10, (k + 1) * 10]); j = k + 1
    else: j += 1
fund = []
for a, b in il:
    if fund and a - fund[-1][1] < JUNTA: fund[-1][1] = b
    else: fund.append([a, b])
fund = [x for x in fund if x[1] - x[0] >= MIN]
def camera(a, b):                      # fração dos quadros com o rosto de frente (|giro| < 0,35 e queda < 0,62)
    f0, f1 = int(a / FD), max(int(a / FD) + 1, int(b / FD)); o = ol[f0:f1]
    if not len(o): return 0.0
    return float(((np.abs(o[:, 4]) < 0.35) & (o[:, 5] < 0.62) & (o[:, 6] > 0)).mean())
out = [{'i': n, 'ini_ms': a, 'fim_ms': b, 'pico_db': round(float(sm[a // 10:b // 10].max()), 1), 'camera': round(camera(a, b), 2)} for n, (a, b) in enumerate(fund)]
json.dump(out, open(os.path.join(AQUI, 'ilhas.json'), 'w'), indent=0)
print(len(out), 'ilhas ·', round(sum(o['fim_ms'] - o['ini_ms'] for o in out) / 1000, 1), 's de som em', round(len(env) / 100, 1), 's')
for n, o in enumerate(out):
    ant = o['ini_ms'] - out[n - 1]['fim_ms'] if n else o['ini_ms']
    print(f"{o['i']:3d}  {o['ini_ms'] / 1000:7.2f}–{o['fim_ms'] / 1000:7.2f} s  {(o['fim_ms'] - o['ini_ms']) / 1000:5.2f} s  pico {o['pico_db']:6.1f}  câmera {100 * o['camera']:3.0f}%  silêncio antes {ant / 1000:5.2f} s")
