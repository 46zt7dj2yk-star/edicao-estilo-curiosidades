#!/usr/bin/env python3
"""Corte de pausas e de erros de gravação. Em cada intervalo entre palavras (>= 350 ms) acha o maior trecho abaixo do limiar
(5º percentil do envelope + 4 dB, média de 50 ms) e encurta para 110 ms (fim de frase) ou 90 ms (meio).
ERROS = pares (a, b): tira tudo entre o fim da palavra a e o começo da palavra b (tomadas que o próprio apresentador mandou cortar).
Grava 02-corte/manuais.json para o corte.py. Uso: python3 pausas.py <nq_bruto>"""
import json, csv, sys, os
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, '..', '01-bruto')
ws = json.load(open(os.path.join(B, 'palavras.json'), encoding='utf-8'))['palavras']
env = np.array([float(r['db']) for r in csv.DictReader(open(os.path.join(B, 'envelope.csv')))])
sm = np.convolve(env, np.ones(5) / 5, mode='same'); THR = float(np.percentile(env, 5) + 4.0)
FD = 1001 / 24.0; NQ = int(sys.argv[1])
ERROS = []
# tomada ruim medida à mão (retranscrição por pedaço): “E aí” solto + silêncio entre “empresa” e “E uma coisa muito importante”
ERROS_MS = [(103930, 105790, 228, 237, '“E aí” solto e pausa antes de “E uma coisa muito importante pra esses dois”')]
def fim_fala(i):      # ms em que a fala da palavra i acaba (primeiro trecho de 60 ms abaixo do limiar depois do meio da palavra)
    t = (ws[i]['ini_ms'] + ws[i]['fim_ms']) // 20
    for j in range(t, min(len(sm) - 6, t + 150)):
        if (sm[j:j + 6] < THR).all(): return j * 10
    return ws[i]['fim_ms'] + 80
def ini_fala(i):      # ms em que a fala da palavra i começa (último silêncio antes do ataque)
    t = ws[i]['ini_ms'] // 10 + 12
    for j in range(t, max(6, t - 80), -1):
        if (sm[j - 6:j] < THR).all(): return j * 10
    return ws[i]['ini_ms'] - 40
out = []
# cabeça: a fala só começa perto de 17 s (preparação antes de gravar); a transcrição esticou a 1ª palavra até lá
t = ws[0]['fim_ms'] // 10
ini0 = next((j * 10 for j in range(t, max(6, t - 150), -1) if (sm[j - 6:j] < THR).all()), ws[0]['fim_ms'] - 400)
n0 = int((ini0 - 130) // FD) - 1
if n0 > 12: out.append({'f0': 1, 'n': n0, 'de_ms': round(FD), 'ate_ms': round((1 + n0) * FD), 'tirou_ms': round(n0 * FD), 'silencio_ms': [0, int(ini0)],
                        'sobrou_ms': 130, 'tipo': 'cabeça (preparação antes da fala)', 'entre': f"início | {ws[0]['palavra']}"})
for t0, t1, a, b, motivo in ERROS_MS:
    f0 = int(round(t0 / FD)); n = int((t1 - t0) // FD)
    out.append({'f0': f0, 'n': n, 'de_ms': round(f0 * FD), 'ate_ms': round((f0 + n) * FD), 'tirou_ms': round(n * FD), 'silencio_ms': [t0, t1],
                'sobrou_ms': 90, 'tipo': 'erro de gravação', 'entre': f"{ws[a]['palavra']} | {ws[b - 8]['palavra']} · {motivo}"})
dentro_ms = lambda i: any(x[2] <= i < x[3] for x in ERROS_MS)
for a, b, motivo in ERROS:
    t0, t1 = fim_fala(a) + 50, ini_fala(b) - 60
    f0 = int(round(t0 / FD)); n = int((t1 - t0) // FD)
    out.append({'f0': f0, 'n': n, 'de_ms': round(f0 * FD), 'ate_ms': round((f0 + n) * FD), 'tirou_ms': round(n * FD), 'silencio_ms': [int(t0), int(t1)],
                'sobrou_ms': 110, 'tipo': 'erro de gravação', 'entre': f"{ws[a]['palavra']} | {ws[b]['palavra']} · {motivo}"})
dentro = lambda i: any(a <= i < b for a, b, _ in ERROS)
for i in range(len(ws) - 1):
    if dentro(i) or dentro_ms(i): continue
    a, b = ws[i], ws[i + 1]; g0, g1 = a['fim_ms'], b['ini_ms']
    if g1 - g0 < 350: continue
    s = sm[g0 // 10:g1 // 10]; melhor, j = (0, 0), 0
    while j < len(s):
        if s[j] < THR:
            k = j
            while k + 1 < len(s) and (s[k + 1] < THR or (k + 2 < len(s) and s[k + 2] < THR)): k += 1
            if k - j > melhor[1] - melhor[0]: melhor = (j, k + 1)
            j = k + 1
        else: j += 1
    melhor = (melhor[0] + 4, melhor[1] - 4)
    if melhor[1] <= melhor[0]: continue
    s0, s1 = g0 + melhor[0] * 10, g0 + melhor[1] * 10
    fim = a['palavra'][-1] in '.?!'; alvo = 110 if fim else 90
    n = int((s1 - s0 - alvo) // FD)
    if n < 2: continue
    f0 = int(round((s0 + (s1 - s0 - n * FD) / 2) / FD))
    out.append({'f0': f0, 'n': n, 'de_ms': round(f0 * FD), 'ate_ms': round((f0 + n) * FD), 'tirou_ms': round(n * FD), 'silencio_ms': [int(s0), int(s1)],
                'sobrou_ms': round(s1 - s0 - n * FD), 'tipo': 'fim de frase' if fim else 'meio de frase', 'entre': f"{a['palavra']} | {b['palavra']}"})
out.sort(key=lambda c: c['f0'])
json.dump(out, open(os.path.join(AQUI, 'manuais.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('limiar', round(THR, 1), '·', len(out), 'cortes ·', sum(c['tirou_ms'] for c in out), 'ms')
for c in out:
    if c['tirou_ms'] > 2000: print(c['tipo'], '  erro:', c['de_ms'], '→', c['ate_ms'], '·', c['tirou_ms'], 'ms')
