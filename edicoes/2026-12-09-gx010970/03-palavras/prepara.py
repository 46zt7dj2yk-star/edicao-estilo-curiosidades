#!/usr/bin/env python3
"""Palavras da legenda. Os tempos por palavra da transcrição do BRUTO não servem neste vídeo (ela estica palavras por cima das
pausas de leitura), então o corte limpo foi transcrito de novo (03-palavras/palavras.json) e é dele que saem as palavras.
Aplica as correções de texto, grava 02-corte/palavras-corte.json (substitui o que o corte.py gravou) e roda o ataques.py.
Uso: python3 03-palavras/prepara.py"""
import os, sys, json, subprocess
AQUI = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(AQUI)
P = json.load(open(os.path.join(AQUI, 'palavras.json'), encoding='utf-8')); ws = P['palavras']
# índice: (o que a transcrição escreveu, o que ele diz) — conferido na retranscrição bloco a bloco do bruto
CORRIGE = {60: ('branco,', 'banco,'), 100: ('multibanco.', 'multibancos.'), 68: ('Caso', 'caso')}
for i, (era, fica) in CORRIGE.items():
    assert ws[i]['palavra'] == era, (i, ws[i]['palavra']); ws[i]['palavra_whisper'] = era; ws[i]['palavra'] = fica
# começo de cada trecho de fala: o instante é conhecido (início da ilha de fala medido no envelope do bruto, levado para o tempo do corte).
# A 1ª palavra de cada trecho recebe esse ataque quando o tempo da transcrição foge mais de 60 ms dele.
C = json.load(open(os.path.join(E, '02-corte', 'cortes.json'), encoding='utf-8')); fd = 1001 / 24.0
def remap(ms):
    t = ms
    for c in C['cortes']:
        ini, fim = c['f0'] * fd, (c['f0'] + c['n']) * fd
        if ms >= fim: t -= (fim - ini)
        elif ms > ini: t -= (ms - ini)
    return int(round(t))
src = open(os.path.join(E, '02-corte', 'escolhe.py'), encoding='utf-8').read(); ns = {}; exec(src[src.index('MANTER = ['):src.index('FORA = [')], ns)
man = {}; ant_fim = -10 ** 9
for a0, b0, txt in ns['MANTER']:
    t0 = remap(a0)
    # palavras curtas ("E", "faz") que a transcrição pôs inteiras na pausa antes do trecho: na verdade abrem o trecho
    soltas = [k for k, w in enumerate(ws) if w['ini_ms'] >= ant_fim + 20 and w['fim_ms'] <= t0 + 20]
    for n, k in enumerate(soltas): man[str(k)] = t0 + 90 * n
    i = next((k for k, w in enumerate(ws) if w['fim_ms'] > t0 + 20), None)      # o FIM das palavras da transcrição é confiável; o começo não
    if i is not None:
        if soltas: man[str(i)] = max(ws[i]['ini_ms'], t0 + 90 * len(soltas))
        elif abs(ws[i]['ini_ms'] - t0) > 60: man[str(i)] = t0
    ant_fim = remap(b0)
for i, t in man.items(): ws[int(i)]['ini_ms'] = t
json.dump(man, open(os.path.join(E, '02-corte', 'ataques-manuais.json'), 'w'))
print('1ª palavra de trecho com início corrigido:', {i: (ws[int(i)]['palavra'], t) for i, t in man.items()})
json.dump({'fps': 24000 / 1001, 'palavras': ws}, open(os.path.join(E, '02-corte', 'palavras-corte.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
subprocess.run([sys.executable, '/root/.claude/skills/edicao-estilo-curiosidades/motor/ataques.py', os.path.join(E, '02-corte')], check=True)
