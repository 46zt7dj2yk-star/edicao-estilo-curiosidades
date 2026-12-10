#!/usr/bin/env python3
"""Acha as emendas de tomada do bruto: os pontos em que o apresentador vai até a câmera para parar a gravação e a tomada
seguinte começa com ele voltando ao lugar. Esses trechos não podem aparecer no vídeo e costumam ter de 2 a 4 s sem fala.

Por que existe: a transcrição estica a 1ª palavra de cada tomada por cima do tempo morto, então o corte de pausas que só olha
entre palavras não vê nada ali (aconteceu no vídeo 3, em 08/12/2026).

O que mede, quadro a quadro no bruto (360x640):
  - salto de imagem (diferença média para o quadro anterior) e buraco digital no áudio (envelope abaixo de -60 dB): a emenda em si;
  - pele ocupando a metade de baixo do quadro e rosto maior que o normal: a mão/o corpo indo até a câmera.
Para cada emenda imprime as palavras em volta, o envelope em passos de 100 ms e uma PROPOSTA de (tira_de_ms, tira_até_ms):
do fim da fala antes da emenda até o começo da fala depois. A proposta é só um ponto de partida: ruído de mão e de cadeira
tem o mesmo volume da fala. Confira na folha de quadros e, na dúvida, retranscreva só o trecho depois da emenda.
O resultado conferido entra à mão em EMENDAS, no pausas.py.

Uso: python3 02-corte/emendas.py [--folha saida.jpg]"""
import os, sys, json, csv, subprocess
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, '..', '01-bruto'); VID = os.path.join(B, 'bruto-24.mp4')
W, H, FD = 360, 640, 1001 / 24.0
ws = json.load(open(os.path.join(B, 'palavras.json'), encoding='utf-8'))['palavras']
env = np.array([float(r['db']) for r in csv.DictReader(open(os.path.join(B, 'envelope.csv')))])
det = cv2.FaceDetectorYN.create(os.path.expanduser('~/.cache/yunet/yunet.onnx'), '', (W, H), 0.5, 0.3, 50)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VID, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
ant, dif, alt, pele = None, [], [], []
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    q = np.frombuffer(b, np.uint8).reshape(H, W, 3); g = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY).astype(np.float32)
    dif.append(float(np.abs(g - ant).mean()) if ant is not None else 0.0); ant = g
    _, f = det.detect(q); alt.append(float(max(f, key=lambda r: r[2] * r[3])[3]) if f is not None and len(f) else 0.0)
    hsv = cv2.cvtColor(q[H // 2:], cv2.COLOR_BGR2HSV)
    pele.append(float(((hsv[..., 0] < 22) & (hsv[..., 1] > 40) & (hsv[..., 1] < 190) & (hsv[..., 2] > 90)).mean()))
dif, alt, pele = np.array(dif), np.array(alt), np.array(pele); NQ = len(dif); alt_n, pele_n = float(np.median(alt[alt > 0])), float(np.median(pele))

# candidatos: salto de imagem OU buraco digital no áudio; juntos quando caem a menos de 300 ms um do outro
cand = [i for i in range(12, NQ - 2) if dif[i] > 20 and dif[i] > 2.5 * np.median(dif[i - 12:i])]
cand += [int(round(j * 10 / FD)) for j in np.where(env < -60)[0] if 20 < j < len(env) - 20]
cand.sort(); em = []
for c in cand:                                   # a menos de 1 s uma da outra é a mesma emenda: fica o maior salto de imagem
    if em and c - em[-1] <= 24: em[-1] = max(em[-1], c, key=lambda k: dif[k])
    else: em.append(c)
# só fica quem tem alguém indo até a câmera nos 2 s antes (pele embaixo ou rosto grande)
em = [c for c in em if c < NQ - 12 and (pele[max(0, c - 48):c + 1].max() > max(0.5, 1.5 * pele_n) or alt[max(0, c - 48):c + 1].max() > 1.3 * alt_n)]
print(f'{NQ} quadros · rosto normal {alt_n:.0f} px de altura · pele embaixo normal {pele_n:.2f} · {len(em)} emenda(s) de tomada')
for c in em:
    t = c * FD
    antes = max((i for i, w in enumerate(ws) if w['fim_ms'] <= t), default=0); depois = min(len(ws) - 1, antes + 1)
    ini_mao = next((k for k in range(max(0, c - 60), c) if pele[k] > max(0.5, 1.5 * pele_n) or alt[k] > 1.25 * alt_n), c)
    if antes == len(ws) - 1: print(f"\nfim do vídeo: ele vai até a câmera a partir de {ini_mao * FD / 1000:.2f} s (a última palavra acaba em {ws[-1]['fim_ms']} ms): aparar o final antes disso"); continue
    # fim da fala: o fim da última palavra antes da emenda (a transcrição acerta o FIM das palavras; o que ela estica é o COMEÇO da
    # 1ª palavra da tomada seguinte). Começo da fala: a subida forte do envelope mais perto do fim dessa 1ª palavra, olhando para trás.
    fim = ws[antes]['fim_ms']; j1 = ws[depois]['fim_ms'] // 10
    ini = next((j * 10 for j in range(j1, max(int(t // 10) + 3, j1 - 80), -1) if env[j] > -22 and env[j] - env[j - 3] > 6), ws[depois]['fim_ms'] - 150)
    e = env[max(0, int((t - 3000) // 10)):int((t + 3000) // 10)]
    print(f"\nemenda no quadro {c} ({t / 1000:.2f} s) · mão/corpo na câmera desde {ini_mao * FD / 1000:.2f} s · salto {dif[c]:.0f}")
    print('  palavras:', ' | '.join(f"{i}:{w['palavra']}@{w['ini_ms']}-{w['fim_ms']}" for i, w in enumerate(ws) if w['fim_ms'] > t - 2500 and w['ini_ms'] < t + 3000))
    print('  envelope (100 ms, de -3 s a +3 s):', ' '.join(f"{e[k:k + 10].mean():.0f}" for k in range(0, len(e), 10)))
    print(f"  PROPOSTA (conferir!): ({fim + 60}, {ini - 60}, {antes})   # fala acaba ≈ {fim} ms em “{ws[antes]['palavra']}” · recomeça ≈ {ini} ms em “{ws[depois]['palavra']}”")
if '--folha' in sys.argv and em:
    out = sys.argv[sys.argv.index('--folha') + 1]; tiras = []
    for c in em:
        a = max(0, c - 40); vf = f"select='between(n,{a},{c + 39})*not(mod(n-{a},4))',scale=144:256,tile=20x1"
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', VID, '-vf', vf, '-vsync', '0', '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'mjpeg', '-'], capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR); cv2.putText(im, f'emenda q{c} · de q{a} de 4 em 4', (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2); tiras.append(im)
    cv2.imwrite(out, np.vstack(tiras)); print('\nfolha', out)
