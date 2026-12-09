#!/usr/bin/env python3
"""Compara a transcrição do bruto com o roteiro para achar tomadas repetidas e erros de gravação.

O bruto vem com a mesma frase gravada mais de uma vez (ele erra, para e recomeça). Este script:
  1. quebra a transcrição em pedaços nas pausas de 450 ms ou mais (medidas pelo FIM da palavra anterior e pelo fim da seguinte menos
     a duração provável dela, porque a transcrição estica o começo da 1ª palavra de cada tomada);
  2. para cada frase do roteiro acha TODAS as passagens da transcrição que batem com ela (alinhamento local palavra a palavra);
  3. imprime a linha do tempo: cada pedaço com índice das palavras, tempo e a frase do roteiro a que pertence, e marca com
     REPETIDA as passagens de uma frase que têm outra passagem mais adiante.

É só um mapa para decidir à mão: a escolha da tomada boa (em geral a última completa) é conferida lendo e, na dúvida, ouvindo/
retranscrevendo o trecho. O que for decidido entra em ERROS_MS, no pausas.py.

Uso: python3 02-corte/tomadas.py"""
import os, re, json, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, '..', '01-bruto')
ws = json.load(open(os.path.join(B, 'palavras.json'), encoding='utf-8'))['palavras']
def norm(p):
    p = unicodedata.normalize('NFD', p.lower()); p = ''.join(c for c in p if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9&]', '', p)
IGUAIS = {'pro': 'para', 'pra': 'para', 'ia': 'ia', 'fi': 'f&i', 'fni': 'f&i', 'ta': 'esta', 'to': 'estou'}
eq = lambda p: IGUAIS.get(p, p)
T = [eq(norm(w['palavra'])) for w in ws]
frases = []
for l in open(os.path.join(AQUI, '..', 'roteiro.md'), encoding='utf-8'):
    if l.startswith('- '): frases.append(l[2:].strip())
F = [[eq(norm(p)) for p in f.split() if norm(p)] for f in frases]

def alinha(f, t):
    """Smith-Waterman em palavras: devolve as passagens de t que batem com a frase f (início, fim, acertos), sem sobreposição."""
    n, m = len(f), len(t); achados = []; usado = [False] * m
    for _ in range(12):
        H = [[0] * (m + 1) for _ in range(n + 1)]; best = (0, 0, 0)
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                if usado[j - 1]: continue
                ok = f[i - 1] == t[j - 1] or (len(f[i - 1]) > 4 and f[i - 1][:5] == t[j - 1][:5])
                v = max(0, H[i - 1][j - 1] + (2 if ok else -1), H[i - 1][j] - 1, H[i][j - 1] - 1); H[i][j] = v
                if v > best[0]: best = (v, i, j)
        if best[0] < min(2 * n, max(5, n)): break           # menos de metade da frase batendo (3 palavras nas curtas): não é passagem dela
        v, i, j = best; j1 = j; ac = 0
        while i > 0 and j > 0 and H[i][j] > 0:
            ok = f[i - 1] == t[j - 1] or (len(f[i - 1]) > 4 and f[i - 1][:5] == t[j - 1][:5])
            if H[i][j] == H[i - 1][j - 1] + (2 if ok else -1): ac += ok; i -= 1; j -= 1
            elif H[i][j] == H[i - 1][j] - 1: i -= 1
            else: j -= 1
        for k in range(j, j1): usado[k] = True
        achados.append((j, j1 - 1, ac))
    return sorted(achados)

dono = [None] * len(T); passagens = []
for k, f in enumerate(F):
    for a, b, ac in alinha(f, T):
        passagens.append((a, b, k, ac))
        for i in range(a, b + 1):
            if dono[i] is None: dono[i] = k
passagens.sort()
ultimo = {}
for a, b, k, ac in passagens: ultimo[k] = max(ultimo.get(k, -1), a)

print(f'{len(ws)} palavras no bruto · {len(F)} frases no roteiro\n')
print('PASSAGENS DE CADA FRASE DO ROTEIRO (em ordem de tempo):')
for a, b, k, ac in passagens:
    rep = '' if ultimo[k] == a else '   ← REPETIDA mais adiante'
    print(f"  F{k + 1:02d} {100 * ac // len(F[k]):3d}%  palavras {a:3d}–{b:3d}  {ws[a]['ini_ms'] / 1000:7.2f}–{ws[b]['fim_ms'] / 1000:7.2f} s  “{' '.join(w['palavra'] for w in ws[a:b + 1])}”{rep}")
falt = [k for k in range(len(F)) if k not in ultimo]
if falt: print('\nFRASES DO ROTEIRO SEM PASSAGEM NO BRUTO:', ', '.join(f'F{k + 1:02d} “{frases[k]}”' for k in falt))

print('\nLINHA DO TEMPO DO BRUTO (quebra em pausa ≥ 450 ms; [Fnn] = frase do roteiro; [--] = fora do roteiro):')
ini = 0
for i in range(len(ws)):
    fim_bloco = i == len(ws) - 1 or ws[i + 1]['ini_ms'] - ws[i]['fim_ms'] >= 450 or (ws[i + 1]['fim_ms'] - ws[i + 1]['ini_ms'] > 900 and len(ws[i + 1]['palavra']) < 12)
    if fim_bloco:
        ds = [dono[j] for j in range(ini, i + 1)]; rot = sorted(set(d for d in ds if d is not None))
        et = ','.join(f'F{d + 1:02d}' for d in rot) if rot else '--'
        gap = (ws[i + 1]['fim_ms'] - ws[i]['fim_ms']) if i < len(ws) - 1 else 0
        print(f"  {ini:3d}–{i:3d}  {ws[ini]['ini_ms'] / 1000:7.2f}–{ws[i]['fim_ms'] / 1000:7.2f} s  [{et}]  {' '.join(w['palavra'] for w in ws[ini:i + 1])}" + (f"   ‖ até o fim da próxima palavra: {gap} ms" if gap > 1500 else ''))
        ini = i + 1
