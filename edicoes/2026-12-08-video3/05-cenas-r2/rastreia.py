#!/usr/bin/env python3
"""Rastreia o rosto e o movimento das mãos no clipe limpo e grava 02-corte/rastro.json: por quadro, o centro do rosto
(detector YuNet do OpenCV, suavizado) e o centro do movimento (diferença entre quadros na metade de baixo,
só em pele). A câmera do render mira um ponto entre os dois: mais para as mãos quando elas se mexem muito.
Uso: python3 rastreia.py [--teste saida.jpg]"""
import os, sys, json, subprocess
import numpy as np, cv2
E = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 1920; S = 4; w, h = W // S, H // S
det = cv2.FaceDetectorYN_create(os.path.expanduser('~/.cache/yunet/yunet.onnx'), '', (w, h), 0.6, 0.3, 50)
ent = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(E, '02-corte', 'clipe-limpo.mp4'), '-an', '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)
rosto, mao, ener, ant, ult = [], [], [], None, None
while True:
    b = ent.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    f = np.frombuffer(b, np.uint8).reshape(h, w, 3); g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    _, fs = det.detect(f); cand = [tuple(x[:4]) for x in fs] if fs is not None else []
    if cand:
        if ult is not None: cand.sort(key=lambda c: (c[0] + c[2] / 2 - ult[0]) ** 2 + (c[1] + c[3] / 2 - ult[1]) ** 2)
        else: cand.sort(key=lambda c: -c[2])
        x, y, ww, hh = cand[0]; c = (x + ww / 2, y + hh / 2)
        if ult is None or np.hypot(c[0] - ult[0], c[1] - ult[1]) < 60: ult = c
    rosto.append(ult if cand and ult is not None else None)
    ycc = cv2.cvtColor(f, cv2.COLOR_BGR2YCrCb); pele = ((ycc[..., 1] > 135) & (ycc[..., 1] < 175) & (ycc[..., 2] > 85) & (ycc[..., 2] < 130)).astype(np.float32)
    if ant is not None:
        d = (cv2.absdiff(g, ant).astype(np.float32) > 14) * pele; d[:int(h * .42)] = 0
        e = float(d.sum())
        if e > 25: ys, xs = np.nonzero(d); mao.append((float(xs.mean()), float(ys.mean())))
        else: mao.append(None)
        ener.append(e)
    else: mao.append(None); ener.append(0.0)
    ant = g
n = len(rosto); ndet = sum(r is not None for r in rosto)
def preenche(v, padrao):
    a = np.array([p if p is not None else (np.nan, np.nan) for p in v], np.float32)
    for k in range(2):
        col = a[:, k]; ok = ~np.isnan(col)
        a[:, k] = np.interp(np.arange(n), np.nonzero(ok)[0], col[ok]) if ok.sum() > 1 else padrao[k]
    return a
def suave(a, s): return np.stack([cv2.GaussianBlur(a[:, k].reshape(-1, 1), (1, 0), s).ravel() for k in range(a.shape[1])], 1)
R = suave(preenche(rosto, (w * .6, h * .3)), 6) * S; M = suave(preenche(mao, (w * .5, h * .6)), 5) * S
Em = cv2.GaussianBlur(np.array(ener, np.float32).reshape(-1, 1), (1, 0), 8).ravel(); peso = np.clip((Em - np.percentile(Em, 40)) / (np.percentile(Em, 92) - np.percentile(Em, 40) + 1e-6), 0, 1) * 0.38
alvo = suave(R * (1 - peso[:, None]) + M * peso[:, None], 7)
json.dump({'quadros': n, 'rosto_detectado_pct': round(100 * ndet / n, 1), 'rosto': R.round(1).tolist(), 'mao': M.round(1).tolist(), 'peso_mao': peso.round(3).tolist(), 'alvo': alvo.round(1).tolist()},
          open(os.path.join(E, '02-corte', 'rastro.json'), 'w'))
print(f'{n} quadros · rosto detectado em {100 * ndet / n:.1f} % · rosto x {R[:, 0].min():.0f}–{R[:, 0].max():.0f} y {R[:, 1].min():.0f}–{R[:, 1].max():.0f} · peso médio das mãos {peso.mean():.2f}')
