#!/usr/bin/env python3
"""Mede, quadro a quadro no bruto, para onde o rosto está virado: para a câmera (falando) ou para baixo/para o lado (lendo o roteiro).

Este bruto é uma gravação só, sem emendas de tomada: ele lê a frase no roteiro (cabeça baixa, virada para a esquerda dele),
levanta o rosto e fala para a câmera, e repete a frase quando erra. O corte precisa ficar só com os trechos falados para a câmera.

Usa o YuNet (rosto + 5 pontos: olhos, nariz, cantos da boca) em 360x640:
  - giro   = deslocamento horizontal do nariz em relação ao meio dos olhos, dividido pela distância entre os olhos (0 = de frente);
  - queda  = (nariz − meio dos olhos) / (meio da boca − meio dos olhos) na vertical (≈ 0,5 de frente; sobe quando o rosto baixa).
Grava 02-corte/olhar.json: por quadro [cx, cy, largura, altura, giro, queda, nota] (em px de 1080x1920; zeros quando não achou rosto).

Uso: python3 02-corte/olhar.py"""
import os, json, subprocess
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); VID = os.path.join(AQUI, '..', '01-bruto', 'bruto-24.mp4')
W, H = 360, 640
det = cv2.FaceDetectorYN.create(os.path.expanduser('~/.cache/yunet/yunet.onnx'), '', (W, H), 0.5, 0.3, 50)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VID, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
out = []
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    q = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    _, f = det.detect(q)
    if f is None or not len(f): out.append([0, 0, 0, 0, 0, 0, 0]); continue
    r = max(f, key=lambda r: r[2] * r[3]); x, y, w, h = r[:4]
    od, oe, nz, bd, be = r[4:6], r[6:8], r[8:10], r[10:12], r[12:14]
    mo = (od + oe) / 2; mb = (bd + be) / 2; dist = max(1e-3, float(np.hypot(*(oe - od))))
    giro = float((nz[0] - mo[0]) / dist); queda = float((nz[1] - mo[1]) / max(1e-3, mb[1] - mo[1]))
    out.append([round(float(x + w / 2) * 3, 1), round(float(y + h / 2) * 3, 1), round(float(w) * 3, 1), round(float(h) * 3, 1), round(giro, 3), round(queda, 3), round(float(r[14]), 2)])
json.dump(out, open(os.path.join(AQUI, 'olhar.json'), 'w'))
a = np.array(out); ok = a[:, 6] > 0
print(len(out), 'quadros · rosto achado em', f'{100 * ok.mean():.1f}%', '· giro: mediana', round(float(np.median(a[ok, 4])), 3), 'p10', round(float(np.percentile(a[ok, 4], 10)), 3),
      'p90', round(float(np.percentile(a[ok, 4], 90)), 3), '· queda: mediana', round(float(np.median(a[ok, 5])), 3), 'p10', round(float(np.percentile(a[ok, 5], 10)), 3), 'p90', round(float(np.percentile(a[ok, 5], 90)), 3))
