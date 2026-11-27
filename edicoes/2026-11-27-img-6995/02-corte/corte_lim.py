#!/usr/bin/env python3
"""Roda o corte.py da skill com outro limiar de silêncio (o bruto tem ruído de fundo ≈ −45 dBFS, medido;
o limiar fixo de −45 do motor não achava as pausas). Uso: corte_lim.py <LIM> <args do corte.py>"""
import sys, os
S = '/root/.claude/skills/edicao-estilo-curiosidades/motor/corte.py'
lim = sys.argv[1]; sys.argv = [S] + sys.argv[2:]
src = open(S, encoding='utf-8').read().replace('LIM, MIN, ALVO_FRASE, ALVO_MEIO = -45.0,', f'LIM, MIN, ALVO_FRASE, ALVO_MEIO = {float(lim)},')
exec(compile(src, S, 'exec'), {'__name__': '__main__', '__file__': S})
