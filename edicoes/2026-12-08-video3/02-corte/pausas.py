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
# atenção: ele diz “na empresa” (103,46–103,87 s) já estendendo o braço para a câmera; cortar antes de 103,93 s come essas duas palavras
# (testado: a retranscrição perdeu “na empresa”). A mão é escondida na edição com um cartão em tela cheia.
ERROS_MS = [(103930, 105790, 228, 229, '“E aí” solto e pausa antes de “E uma coisa muito importante pra esses dois”')]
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
n0 += 1                # tira desde o quadro 0: deixar o quadro 0 sozinho dava um quadro solto (olhando para o lado) na abertura
if n0 > 12: out.append({'f0': 0, 'n': n0, 'de_ms': 0, 'ate_ms': round(n0 * FD), 'tirou_ms': round(n0 * FD), 'silencio_ms': [0, int(ini0)],
                        'sobrou_ms': 130, 'tipo': 'cabeça (preparação antes da fala)', 'entre': f"início | {ws[0]['palavra']}"})
for t0, t1, a, b, motivo in ERROS_MS:
    f0 = int(round(t0 / FD)); n = int((t1 - t0) // FD)
    out.append({'f0': f0, 'n': n, 'de_ms': round(f0 * FD), 'ate_ms': round((f0 + n) * FD), 'tirou_ms': round(n * FD), 'silencio_ms': [t0, t1],
                'sobrou_ms': 90, 'tipo': 'erro de gravação', 'entre': f"{ws[a]['palavra']} | {ws[b]['palavra']} · {motivo}"})
dentro_ms = lambda i: any(x[2] <= i < x[3] for x in ERROS_MS)
# emendas de tomada: ele vai até a câmera para parar e recomeçar a gravação. A transcrição estica a 1ª palavra da tomada seguinte
# por cima desse tempo morto e o corte automático não vê a pausa. Medido no envelope de 10 ms e quadro a quadro (emendas.py):
# (tira_de_ms, tira_até_ms, última palavra antes da emenda)
EMENDAS = [(7260, 11070, 15), (25350, 29410, 51), (54620, 56990, 114), (129600, 131820, 286)]
for t0, t1, a in EMENDAS:
    f0 = int(round(t0 / FD)); n = int((t1 - t0) // FD)
    out.append({'f0': f0, 'n': n, 'de_ms': round(f0 * FD), 'ate_ms': round((f0 + n) * FD), 'tirou_ms': round(n * FD), 'silencio_ms': [t0, t1],
                'sobrou_ms': 120, 'tipo': 'emenda de tomada', 'entre': f"{ws[a]['palavra']} | {ws[a + 1]['palavra']} · vai até a câmera e volta"})
emenda = lambda i: any(i == x[2] for x in EMENDAS)
for a, b, motivo in ERROS:
    t0, t1 = fim_fala(a) + 50, ini_fala(b) - 60
    f0 = int(round(t0 / FD)); n = int((t1 - t0) // FD)
    out.append({'f0': f0, 'n': n, 'de_ms': round(f0 * FD), 'ate_ms': round((f0 + n) * FD), 'tirou_ms': round(n * FD), 'silencio_ms': [int(t0), int(t1)],
                'sobrou_ms': 110, 'tipo': 'erro de gravação', 'entre': f"{ws[a]['palavra']} | {ws[b]['palavra']} · {motivo}"})
dentro = lambda i: any(a <= i < b for a, b, _ in ERROS)
for i in range(len(ws) - 1):
    if dentro(i) or dentro_ms(i) or emenda(i): continue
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
# 2ª passada, independente da transcrição: todo trecho contínuo abaixo de LIM2 (média de 50 ms) com 330 ms ou mais é pausa, mesmo quando
# a transcrição esticou uma palavra por cima dele ou o ruído de fundo da tomada fica acima do limiar da 1ª passada.
# Sobram 80 ms depois da fala e 100 ms antes da fala seguinte. Os intervalos das duas passadas são fundidos antes de virar quadros.
LIM2 = -29.0; q = sm < LIM2; fim_fala_ms = ws[-1]['fim_ms'] - 100; iv = [[c['de_ms'], c['ate_ms'], c['tipo'], c['entre'], c['sobrou_ms']] for c in out if c['f0'] > 0]
cab = [c for c in out if c['f0'] == 0]; j = int(cab[0]['ate_ms'] // 10) + 20 if cab else 0; novos = 0
while j < len(q):
    if q[j]:
        k = j
        while k + 1 < len(q) and q[k + 1]: k += 1
        t0, t1 = j * 10 + 80, (k + 1) * 10 - 100
        if (k + 1 - j) * 10 >= 330 and j * 10 < fim_fala_ms and t1 - t0 >= 2 * FD:
            antes = max((i for i in range(len(ws)) if ws[i]['ini_ms'] <= j * 10), default=0); novos += 1
            iv.append([t0, t1, 'pausa (envelope)', f"{ws[antes]['palavra']} | {ws[min(len(ws) - 1, antes + 1)]['palavra']}", 180])
        j = k + 1
    else: j += 1
iv.sort(); fund = []
for x in iv:
    if fund and x[0] <= fund[-1][1]:
        y = fund[-1]; forte = y if not y[2].startswith(('pausa', 'meio', 'fim')) else x     # emenda/erro mandam no rótulo
        fund[-1] = [y[0], max(y[1], x[1]), forte[2], forte[3], forte[4]]
    else: fund.append(list(x))
out = cab
for t0, t1, tipo, entre, sobra in fund:
    n = int((t1 - t0 + 1.0) // FD)                     # +1 ms: de_ms/ate_ms já vêm arredondados em quadros
    if n < 2: continue
    f0 = int(round((t0 + (t1 - t0 - n * FD) / 2) / FD))
    out.append({'f0': f0, 'n': n, 'de_ms': round(f0 * FD), 'ate_ms': round((f0 + n) * FD), 'tirou_ms': round(n * FD), 'silencio_ms': [int(t0), int(t1)], 'sobrou_ms': sobra, 'tipo': tipo, 'entre': entre})
print('2ª passada:', novos, 'trechos quietos de 330 ms ou mais')
out.sort(key=lambda c: c['f0'])
json.dump(out, open(os.path.join(AQUI, 'manuais.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('limiar', round(THR, 1), '·', len(out), 'cortes ·', sum(c['tirou_ms'] for c in out), 'ms')
for c in out:
    if c['tirou_ms'] > 2000: print(c['tipo'], '  erro:', c['de_ms'], '→', c['ate_ms'], '·', c['tirou_ms'], 'ms')
