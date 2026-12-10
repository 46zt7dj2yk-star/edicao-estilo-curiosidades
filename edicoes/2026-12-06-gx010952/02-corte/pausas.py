#!/usr/bin/env python3
"""Corte de pausas para gravação com ruído de fundo alto: em cada intervalo entre palavras (>= 350 ms pela transcrição) acha o
trecho mais silencioso (até 4 dB acima do mínimo do intervalo) e encurta para 110 ms (fim de frase) ou 90 ms (meio).
Também tira a cauda depois da última frase completa. Grava 02-corte/manuais.json para o corte.py. Uso: python3 pausas.py <ultima_palavra>"""
import json, csv, sys, os
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, '..', '01-bruto')
ws = json.load(open(os.path.join(B, 'palavras.json'), encoding='utf-8'))['palavras']
env = np.array([float(r['db']) for r in csv.DictReader(open(os.path.join(B, 'envelope.csv')))])
FD = 1001 / 24.0; NQ = int(sys.argv[2]); ULT = int(sys.argv[1])
out = []
for i in range(ULT):
    a, b = ws[i], ws[i + 1]
    g0, g1 = a['fim_ms'], b['ini_ms']
    if g1 - g0 < 350: continue
    s = np.convolve(env[g0 // 10:g1 // 10], np.ones(5) / 5, mode='same'); thr = -32.0     # média de 50 ms; pausa = abaixo de -32 dBFS (medido: pausas -33 a -38, fala acima de -30)
    melhor, j = (0, 0), 0
    while j < len(s):
        if s[j] < thr:
            k = j
            while k + 1 < len(s) and (s[k + 1] < thr or (k + 2 < len(s) and s[k + 2] < thr)): k += 1
            if k - j > melhor[1] - melhor[0]: melhor = (j, k + 1)
            j = k + 1
        else: j += 1
    melhor = (melhor[0] + 4, melhor[1] - 4)                                                # 40 ms de folga de cada lado
    if melhor[1] <= melhor[0]: continue
    s0, s1 = g0 + melhor[0] * 10, g0 + melhor[1] * 10
    fim = a['palavra'][-1] in '.?!'; alvo = 110 if fim else 90
    n = int((s1 - s0 - alvo) // FD)
    if n < 2: continue
    f0 = int(round((s0 + (s1 - s0 - n * FD) / 2) / FD))
    out.append({'f0': f0, 'n': n, 'de_ms': round(f0 * FD), 'ate_ms': round((f0 + n) * FD), 'tirou_ms': round(n * FD), 'silencio_ms': [int(s0), int(s1)],
                'sobrou_ms': round(s1 - s0 - n * FD), 'tipo': 'fim de frase' if fim else 'meio de frase', 'entre': f"{a['palavra']} | {b['palavra']}"})
# cauda: tudo depois da última palavra boa + 250 ms
t = ws[ULT]['fim_ms']; s = env[t // 10:]; thr = np.percentile(env, 5) + 3
k = next((j for j in range(len(s)) if (s[j:j + 8] < thr).all()), 20)
f0 = int(round((t + k * 10 + 200) / FD))
if f0 < NQ - 2: out.append({'f0': f0, 'n': NQ - f0 - 1, 'de_ms': round(f0 * FD), 'ate_ms': round(NQ * FD), 'tirou_ms': round((NQ - f0) * FD), 'silencio_ms': [int(f0 * FD), int(NQ * FD)],
                        'sobrou_ms': 0, 'tipo': 'erro de gravação (cauda)', 'entre': f"{ws[ULT]['palavra']} | fim (tira o “E aí” solto)"})
json.dump(out, open(os.path.join(AQUI, 'manuais.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), 'cortes ·', sum(c['tirou_ms'] for c in out), 'ms')
