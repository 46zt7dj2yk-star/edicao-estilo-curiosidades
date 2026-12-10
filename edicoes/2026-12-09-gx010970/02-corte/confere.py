#!/usr/bin/env python3
"""Confere o corte: compara, palavra por palavra, o que deveria ter ficado (os textos de MANTER, no escolhe.py) com a retranscrição
do áudio já cortado. Mostra só as diferenças. Uso: python3 02-corte/confere.py <retranscricao.txt>"""
import os, re, sys, difflib, unicodedata, importlib.util
AQUI = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(AQUI, 'escolhe.py'), encoding='utf-8').read()
ns = {}; exec(src[src.index('MANTER = ['):src.index('FORA = [')], ns)
def norm(t):
    t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    t = re.sub(r'\[[^\]]*\]', ' ', t)                       # tira os tempos [00:00:00.000 --> ...]
    return [{'pra': 'para', 'pro': 'para', 'ea': 'ia'}.get(p, p) for p in re.sub(r'[^a-z0-9 ]', ' ', t).split()]
esperado = norm(' '.join(m[2] for m in ns['MANTER'])); obtido = norm(open(sys.argv[1], encoding='utf-8').read())
sm = difflib.SequenceMatcher(None, esperado, obtido, autojunk=False); dif = 0
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op == 'equal': continue
    dif += 1
    print(f"  {op:8s} esperado “{' '.join(esperado[max(0, a0 - 3):a0])} [{' '.join(esperado[a0:a1])}] {' '.join(esperado[a1:a1 + 3])}”  →  retranscrição “[{' '.join(obtido[b0:b1])}]”")
print(f'{len(esperado)} palavras esperadas · {len(obtido)} na retranscrição ·', 'IGUAIS' if not dif else f'{dif} diferença(s)')
