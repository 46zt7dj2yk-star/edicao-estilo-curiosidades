#!/usr/bin/env python3
"""Rastreia o rosto e o movimento das mãos no clipe limpo e grava 02-corte/rastro.json.

Diferenças para o rastreia.py do vídeo 3, por causa deste bruto (uma gravação só, com 37 trechos e 17 trocas de tomada):
  - nada é suavizado por cima de um corte: cada trecho contínuo é suavizado sozinho, senão a câmera "escorrega" depois de cada salto;
  - a diferença entre quadros (movimento das mãos) é zerada no primeiro quadro de cada trecho;
  - grava a ALTURA do rosto por quadro (suavizada dentro da tomada), porque ele fica mais perto ou mais longe da câmera de uma
    tomada para outra e também dentro da tomada (rosto de 195 a 372 px em 1920): o render usa isso para manter o rosto do mesmo tamanho;
  - grava em que quadros do corte há emenda e quais delas são troca de tomada (buraco de mais de 1,5 s no bruto).
Por quadro: centro do rosto (YuNet, suavizado), centro do movimento na parte de baixo (só em pele) e o alvo da câmera, um ponto
entre os dois: mais para as mãos quando elas se mexem muito.
Uso: python3 05-cenas-r2/rastreia.py"""
import os, json, subprocess
import numpy as np, cv2
E = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1920; S = 4; w, h = W // S, H // S
C = json.load(open(os.path.join(E, '02-corte', 'cortes.json'), encoding='utf-8')); seg = [s for s in C['segmentos_quadros'] if s[1] > s[0]]
ini, tomada, pos = [], [], 0                      # início de cada trecho no corte; tomada a que o trecho pertence
for k, (a, b) in enumerate(seg):
    ini.append(pos); pos += b - a
    tomada.append(0 if k == 0 else tomada[-1] + (1 if a - seg[k - 1][1] > 36 else 0))
NQ = pos; fim = ini[1:] + [NQ]
det = cv2.FaceDetectorYN.create(os.path.expanduser('~/.cache/yunet/yunet.onnx'), '', (w, h), 0.6, 0.3, 50)
ent = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(E, '02-corte', 'clipe-limpo.mp4'), '-an', '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)
rosto, alt, mao, ener, ant, ult, n = [], [], [], [], None, None, 0
cortes = set(ini)
while True:
    b = ent.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    f = np.frombuffer(b, np.uint8).reshape(h, w, 3); g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    if n in cortes: ant, ult = None, None
    _, fs = det.detect(f); cand = [tuple(x[:4]) for x in fs] if fs is not None else []
    if cand:
        if ult is not None: cand.sort(key=lambda c: (c[0] + c[2] / 2 - ult[0]) ** 2 + (c[1] + c[3] / 2 - ult[1]) ** 2)
        else: cand.sort(key=lambda c: -c[2])
        x, y, ww, hh = cand[0]; c = (x + ww / 2, y + hh / 2)
        if ult is None or np.hypot(c[0] - ult[0], c[1] - ult[1]) < 60: ult = c; alt.append(hh)
        else: alt.append(np.nan)
    else: alt.append(np.nan)
    rosto.append(ult if cand and ult is not None else None)
    ycc = cv2.cvtColor(f, cv2.COLOR_BGR2YCrCb); pele = ((ycc[..., 1] > 135) & (ycc[..., 1] < 175) & (ycc[..., 2] > 85) & (ycc[..., 2] < 130)).astype(np.float32)
    if ant is not None:
        d = (cv2.absdiff(g, ant).astype(np.float32) > 14) * pele; d[:int(h * .42)] = 0
        e = float(d.sum())
        if e > 25: ys, xs = np.nonzero(d); mao.append((float(xs.mean()), float(ys.mean())))
        else: mao.append(None)
        ener.append(e)
    else: mao.append(None); ener.append(0.0)
    ant = g; n += 1
assert n == NQ, (n, NQ)
ndet = sum(r is not None for r in rosto)
def preenche(v, a, b, padrao):
    x = np.array([p if p is not None else (np.nan, np.nan) for p in v[a:b]], np.float32)
    for k in range(2):
        col = x[:, k]; ok = ~np.isnan(col)
        x[:, k] = np.interp(np.arange(b - a), np.nonzero(ok)[0], col[ok]) if ok.sum() > 0 else padrao[k]
    return x
def suave(x, s):
    if len(x) < 3: return x
    return np.stack([cv2.GaussianBlur(x[:, k].reshape(-1, 1).copy(), (1, 0), s, borderType=cv2.BORDER_REPLICATE).ravel() for k in range(x.shape[1])], 1)
Em = np.array(ener, np.float32); lo, hi = np.percentile(Em, 40), np.percentile(Em, 92)
R, M, P, A = np.zeros((NQ, 2), np.float32), np.zeros((NQ, 2), np.float32), np.zeros(NQ, np.float32), np.zeros((NQ, 2), np.float32)
for a, b in zip(ini, fim):
    r = suave(preenche(rosto, a, b, (w * .55, h * .44)), 6) * S; m = suave(preenche(mao, a, b, (w * .5, h * .62)), 5) * S
    e = cv2.GaussianBlur(Em[a:b].reshape(-1, 1).copy(), (1, 0), 8, borderType=cv2.BORDER_REPLICATE).ravel() if b - a >= 3 else Em[a:b]
    p = np.clip((e - lo) / (hi - lo + 1e-6), 0, 1) * 0.38
    R[a:b], M[a:b], P[a:b] = r, m, p; A[a:b] = suave(r * (1 - p[:, None]) + m * p[:, None], 7)
alt = np.array(alt, np.float32) * S; tq = np.zeros(NQ, int)
for k, (a, b) in enumerate(zip(ini, fim)): tq[a:b] = tomada[k]
# altura do rosto: por quadro, suavizada dentro de cada tomada (sigma de 10 quadros). A mediana da tomada não basta: em duas tomadas
# ele começa inclinado para a câmera e recua enquanto fala (rosto de 313 para 195 px em 1,3 s), e a aproximação precisa acompanhar.
altura = np.zeros(NQ, np.float32)
for t in range(tomada[-1] + 1):
    q = np.nonzero(tq == t)[0]; v = alt[q].copy(); ok = ~np.isnan(v)
    v = np.interp(np.arange(len(v)), np.nonzero(ok)[0], v[ok]) if ok.any() else np.full(len(v), float(np.nanmedian(alt)))
    v = cv2.medianBlur(v.astype(np.float32).reshape(-1, 1), 5).ravel() if len(v) >= 5 else v
    altura[q] = cv2.GaussianBlur(v.astype(np.float32).reshape(-1, 1).copy(), (1, 0), 10, borderType=cv2.BORDER_REPLICATE).ravel() if len(v) >= 3 else v
trocas = [ini[k] for k in range(1, len(ini)) if tomada[k] != tomada[k - 1]]
json.dump({'quadros': NQ, 'rosto_detectado_pct': round(100 * ndet / NQ, 1), 'rosto': R.round(1).tolist(), 'mao': M.round(1).tolist(), 'peso_mao': P.round(3).tolist(),
           'alvo': A.round(1).tolist(), 'altura': altura.round(1).tolist(), 'emendas': ini[1:], 'trocas_de_tomada': trocas}, open(os.path.join(E, '02-corte', 'rastro.json'), 'w'))
print(f'{NQ} quadros · rosto detectado em {100 * ndet / NQ:.1f} % · {len(ini)} trechos · {tomada[-1] + 1} tomadas · altura do rosto (mín–máx por tomada): ' + ' '.join(f'{altura[tq == t].min():.0f}–{altura[tq == t].max():.0f}' for t in range(tomada[-1] + 1)))
