#!/usr/bin/env python3
"""Render da rodada 2 (estilo próprio, modelo R3) do IMG_6995. Um quadro por vez, em cima do clipe limpo.
Uso: python3 render.py [--folha saida.jpg] [--de F0 --ate F1] [--saida video.mp4]
Formas: rosto+legenda · tela dividida · P&B com detalhe em cor · título em fundo texturizado · contador com número grande ·
texto grande sobre o rosto · frase grande sobre rosto escurecido · número por trás da pessoa · cena clara com gráfico."""
import os, sys, json, subprocess, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

E = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
FPS_N, FPS_D = 24000, 1001
QMS = 1000.0 * FPS_D / FPS_N
ORIG = os.path.join(E, '05-imagens', 'originais'); TRAT = os.path.join(E, '05-imagens', 'tratadas')
SERIF_B = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
SERIF_I = '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
CREME, AMARELO, BRANCO, GRAFITE = (239, 230, 210), (242, 196, 0), (255, 255, 255), (40, 41, 44)
SEAM = 979                    # emenda da tela dividida: 51 % da altura (medido no modelo R3)
ROSTO_Y0 = 480                # janela do rosto na metade de baixo: linhas 480 a 1421 do clipe

B = json.load(open(os.path.join(E, '03-plano', 'beats-r2.json'), encoding='utf-8'))
ws = json.load(open(os.path.join(E, '02-corte', 'palavras-ataque.json'), encoding='utf-8'))['palavras']
NQ = int(round(B['duracao_ms'] / QMS))
def wt(i): return float(ws[i].get('ataque_ms', ws[i]['ini_ms']))
def q(ms): return int(round(ms / QMS))
BE = {b['n']: (q(b['ini']), q(b['fim']) if b['n'] < 22 else NQ) for b in B['beats']}

# ---------- texto ----------
_fc = {}
def fonte(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
_tc = {}
def texto(t, p, s, cor, sombra=0, esp=0):
    """RGBA (numpy) de uma linha de texto; sombra = raio do borrão preto por baixo; esp = espaço extra entre letras."""
    k = (t, p, s, cor, sombra, esp)
    if k in _tc: return _tc[k]
    f = fonte(p, s); m = 30 + sombra * 3
    larg = int(sum(f.getlength(c) + esp for c in t)) if esp else int(f.getlength(t))
    asc, desc = f.getmetrics()
    im = Image.new('RGBA', (larg + 2 * m, asc + desc + 2 * m), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def escreve(dr, fill):
        if esp:
            x = m
            for c in t: dr.text((x, m), c, font=f, fill=fill); x += f.getlength(c) + esp
        else: dr.text((m, m), t, font=f, fill=fill)
    if sombra:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); escreve(ImageDraw.Draw(sh), (0, 0, 0, 255))
        sh = sh.filter(ImageFilter.GaussianBlur(sombra)); im = Image.alpha_composite(im, sh); im = Image.alpha_composite(im, sh)
        d = ImageDraw.Draw(im)
    escreve(d, cor + (255,))
    _tc[k] = np.array(im); return _tc[k]

def cola(dst, rgba, cx, cy, alfa=1.0, escala=1.0):
    """Cola RGBA (cores RGB) centrado em (cx, cy) sobre dst BGR."""
    if alfa <= 0: return
    if escala != 1.0: rgba = cv2.resize(rgba, None, fx=escala, fy=escala, interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if xa >= xb or ya >= yb: return
    r = rgba[ya - y0:yb - y0, xa - x0:xb - x0]
    a = (r[..., 3:4].astype(np.float32) / 255.0) * alfa
    dst[ya:yb, xa:xb] = (dst[ya:yb, xa:xb] * (1 - a) + r[..., 2::-1] * a).astype(np.uint8)

def entra(f, f0, n=4):
    """0→1 em n quadros a partir de f0 (aparecer de um texto)."""
    return float(np.clip((f - f0 + 1) / n, 0, 1))
def ease(x): x = float(np.clip(x, 0, 1)); return x * x * (3 - 2 * x)

# ---------- legenda: 1 a 3 palavras, serifada, branca, sem tarja ----------
def blocos():
    out, cur = [], []
    for i, w in enumerate(ws):
        cur.append(i); t = ' '.join(ws[j]['palavra'] for j in cur)
        fim = w['palavra'][-1] in ',.?!' or i == len(ws) - 1
        pausa = i + 1 < len(ws) and ws[i + 1]['ini_ms'] - w['fim_ms'] > 300
        prox = len(t) + 1 + len(ws[i + 1]['palavra']) if i + 1 < len(ws) else 99
        if fim or pausa or len(cur) == 3 or prox > 20:
            out.append((cur[0], cur[-1], t)); cur = []
    return out
BL = blocos()
def legenda(dst, f, cy, escura=False):
    t = f * QMS
    for k, (i0, i1, txt) in enumerate(BL):
        ini = wt(i0) - 20; fim = wt(BL[k + 1][0]) - 20 if k + 1 < len(BL) else B['duracao_ms']
        fim = min(fim, ws[i1]['fim_ms'] + 500)
        if ini <= t < fim:
            cola(dst, texto(txt, SERIF_B, 54, GRAFITE if escura else BRANCO, 0 if escura else 5), W / 2, cy); return

def credito(dst, t):
    cola(dst, texto(t, SERIF_I, 30, BRANCO, 3), 40 + texto(t, SERIF_I, 30, BRANCO, 3).shape[1] / 2 - 39, 62, 0.85)

# ---------- fundos ----------
rng = np.random.default_rng(7)
def fundo_escuro():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    luz = np.exp(-(((xx - 380) / 700) ** 2 + ((yy - 620) / 900) ** 2))
    base = np.array([28, 25, 23], np.float32)[None, None] * (0.55 + 0.9 * luz[..., None])
    g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2) * 9
    manchas = cv2.resize(rng.normal(0, 1, (H // 40, W // 40)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 5
    return np.clip(base + (g + manchas)[..., None], 0, 255).astype(np.uint8)
def fundo_claro():
    im = np.full((H, W, 3), 222, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    faixas = (np.sin((xx * 0.6 + yy) / 150.0) > 0.55).astype(np.float32)
    im -= cv2.GaussianBlur(faixas, (0, 0), 30)[..., None] * 14
    x0, x1, y0, y1 = 120, 960, 560, 1400
    for x in range(x0, x1 + 1, 60): cv2.line(im, (x, y0), (x, y1), (188, 188, 188), 2)
    for y in range(y0, y1 + 1, 60): cv2.line(im, (x0, y), (x1, y), (188, 188, 188), 2)
    im += cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1)[..., None] * 3
    return np.clip(im, 0, 255).astype(np.uint8)
FE, FC = fundo_escuro(), fundo_claro()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
CLARAO = np.clip(1.15 - ((xx / W) * 0.5 + (yy / H) * 0.7), 0.25, 1.0)[..., None]      # clarão de luz: mais forte em cima à esquerda
GRAD_BAIXO = np.clip((yy - 950) / 700, 0, 1)[..., None] * 0.62                        # escurece a parte de baixo para o texto grande
GRAD_CIMA = np.clip((700 - yy) / 620, 0, 1)[..., None] * 0.6

# ---------- b-roll ----------
def clipe(arq, ss, dur, n, alto=H, oy=0):
    """n quadros 1080 x alto do trecho [ss, ss+dur] de um vídeo vertical, esticados no tempo para caber em n quadros."""
    k = (n * QMS / 1000.0) / dur
    vf = f"setpts={k:.5f}*(PTS-STARTPTS),fps={FPS_N}/{FPS_D},scale={W}:{H}:flags=bicubic,crop={W}:{alto}:0:{oy}"
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(dur), '-i', os.path.join(ORIG, arq), '-an', '-vf', vf,
                        '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8); m = len(a) // (W * alto * 3)
    a = a[:m * W * alto * 3].reshape(m, alto, W, 3)
    if m < n: a = np.concatenate([a, np.repeat(a[-1:], n - m, 0)])
    return a
def so_amarelo(im):
    """Preto e branco, deixando em cor só o amarelo das máquinas."""
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 15) & (hsv[..., 0] <= 35) & (hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.float32)
    m = cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), (0, 0), 3)[..., None]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = np.clip((g - 128) * 1.18 + 122, 0, 255)[..., None] * np.array([1.02, 1.0, 0.97], np.float32)
    return np.clip(im * m + g * (1 - m), 0, 255).astype(np.uint8)

CL = {}
def prepara(sel):
    n = lambda k: BE[k][1] - BE[k][0]
    if 2 in sel: CL[2] = clipe('xcmg-reel-bauma.mp4', 0.0, 3.5, n(2), SEAM, 300)
    if 4 in sel: CL[4] = clipe('xcmg-reel-bauma.mp4', 3.5, 2.9, n(4), SEAM, 300)
    if 5 in sel: CL[5] = clipe('xcmg-reel-bauma.mp4', 8.3, 1.65, n(5))
    if 9 in sel: CL[9] = clipe('fabrica-t9.mp4', 5.3, 3.2, n(9), SEAM, 150)
    if 11 in sel:
        a = n(11) // 2
        CL[11] = np.concatenate([clipe('fabrica-t9.mp4', 14.8, 3.6, a, SEAM, 520), clipe('fabrica-t9.mp4', 22.2, 4.6, n(11) - a, SEAM, 820)])
    if 20 in sel: CL[20] = clipe('kennedy-reel.mp4', 20.0, 7.6, n(20))
    if 21 in sel: CL[21] = clipe('kennedy-reel.mp4', 46.5, 5.9, n(21), SEAM, 400)
FOTO6 = cv2.imread(os.path.join(ORIG, 'xcmg-whatsapp.jpeg'))
MAPA = cv2.imread(os.path.join(TRAT, 'mapa-mundi.png'))

_seg = None
def pessoa(im):
    """Máscara 0..1 da pessoa (modelo u2net_human_seg, licença Apache-2.0)."""
    global _seg
    if _seg is None:
        import onnxruntime as ort
        _seg = ort.InferenceSession(os.path.expanduser('~/.u2net/u2net_human_seg.onnx'), providers=['CPUExecutionProvider'])
    x = cv2.resize(im, (320, 320)).astype(np.float32)[:, :, ::-1] / 255.0
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    y = _seg.run(None, {_seg.get_inputs()[0].name: x})[0][0, 0]
    y = (y - y.min()) / (y.max() - y.min() + 1e-6)
    m = cv2.resize(y, (W, H), interpolation=cv2.INTER_CUBIC)
    return np.clip((cv2.GaussianBlur(m, (0, 0), 2.5) - 0.35) / 0.3, 0, 1)[..., None]

# ---------- as formas ----------
def dividida(rosto, cima):
    out = np.empty((H, W, 3), np.uint8)
    out[:SEAM] = cima; out[SEAM:] = rosto[ROSTO_Y0:ROSTO_Y0 + H - SEAM]
    a = np.linspace(0, 1, 60, dtype=np.float32)[:, None, None]                 # emenda suave de 60 px
    faixa_c = np.repeat(cima[-1:], 60, 0).astype(np.float32) * 0.55
    out[SEAM - 30:SEAM + 30] = (out[SEAM - 30:SEAM + 30] * (1 - 0.55 * np.sin(np.pi * a)) ).astype(np.uint8)
    return out
def zoom(im, s):
    """Aproxima a imagem pelo centro (s >= 1), mantendo o tamanho."""
    if s <= 1.0005: return im
    h, w = im.shape[:2]; nh, nw = h / s, w / s
    M = np.float32([[s, 0, -(w - nw) / 2 * s], [0, s, -(h - nh) / 2 * s]])
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR)

def quadro(f, rosto):
    n = next(k for k, (a, b) in BE.items() if a <= f < b) if f < NQ else 22
    f0, f1 = BE[n]; r = f - f0; p = r / max(1, f1 - f0 - 1); Q = lambda i, d=0: q(wt(i) + d)
    if n in (7, 8, 18, 19, 22):                                               # rosto + legenda
        out = rosto.copy(); legenda(out, f, 0.64 * H)
    elif n in (2, 4, 9, 11, 21):                                              # tela dividida com vídeo
        out = dividida(rosto, CL[n][r]); legenda(out, f, SEAM)
        credito(out, 'Imagens: @kennedy__mendess' if n == 21 else 'Imagens: XCMG')
    elif n == 6:                                                              # tela dividida com a foto do grupo, em pan
        x0 = int((1600 - 596) * ease(p)); cima = cv2.resize(FOTO6[150:690, x0:x0 + 596], (W, SEAM), interpolation=cv2.INTER_CUBIC)
        out = dividida(rosto, cima); legenda(out, f, SEAM); credito(out, 'Foto: SICEPOT-MG')
    elif n in (5, 20):                                                        # P&B com o amarelo em cor
        out = so_amarelo(zoom(CL[n][r], 1.0 + 0.05 * p)); legenda(out, f, 0.64 * H)
        credito(out, 'Imagens: XCMG' if n == 5 else 'Imagens: @kennedy__mendess')
    elif n == 10:                                                             # mapa: da China ao Brasil
        k = ease((f - Q(86)) / 30.0); cx = 3846 + (1572 - 3846) * k; cy = 751 + (1615 - 751) * k
        hh = 1500 - 80 * p + 500 * np.sin(np.pi * k); ww = hh * W / H
        x0 = int(np.clip(cx - ww / 2, 0, MAPA.shape[1] - ww)); y0 = int(np.clip(cy - hh / 2, 0, MAPA.shape[0] - hh))
        out = cv2.resize(MAPA[y0:y0 + int(hh), x0:x0 + int(ww)], (W, H), interpolation=cv2.INTER_AREA)
        out = np.clip(out.astype(np.float32) + (FE.astype(np.float32) - 26) * 0.9, 0, 255).astype(np.uint8)
        legenda(out, f, 0.72 * H)
    elif n == 3:                                                              # título: BAUMA
        out = FE.copy()
        cola(out, texto('essa feira se chama', SERIF_I, 62, CREME), W / 2, 800, 0.8 * entra(f, Q(18)))
        cola(out, texto('BAUMA', SERIF_B, 250, CREME, 0, 10), W / 2, 960, entra(f, Q(21)), 1.0 + 0.04 * p)
        legenda(out, f, 0.72 * H)
    elif n == 13:                                                             # título: 2014 → exportação
        out = FE.copy()
        cola(out, texto('a partir de', SERIF_I, 62, CREME), W / 2, 640, 0.8 * entra(f, Q(128)))
        cola(out, texto('2014', SERIF_B, 290, CREME, 0, 8), W / 2, 820, entra(f, Q(129)), 1.0 + 0.03 * p)
        cola(out, texto('investindo cada vez mais em', SERIF_I, 56, CREME), W / 2, 1040, 0.8 * entra(f, Q(133)))
        cola(out, texto('EXPORTAÇÃO', SERIF_B, 132, AMARELO, 0, 6), W / 2, 1150, entra(f, Q(141)))
        legenda(out, f, 0.72 * H)
    elif n in (12, 14):                                                       # contador + número grande, na parede acima da cabeça
        out = (rosto * (1 - GRAD_CIMA)).astype(np.uint8)
        if n == 12: pos, mostra = 6, f >= Q(116)
        else: pos = 6 if f < Q(148) else 5 if f < Q(150) else 4 if f < Q(152) else 3; mostra = True
        for j, v in enumerate((6, 5, 4, 3)):
            at = v == pos
            cola(out, texto(f'{v}º', SERIF_B, 60, AMARELO if at else CREME), 300 + j * 160, 170, (1.0 if at else 0.45) * entra(f, f0 + 2))
            if j < 3: cola(out, texto('·', SERIF_B, 60, CREME), 380 + j * 160, 170, 0.45 * entra(f, f0 + 2))
        if mostra:
            ini = Q(116) if n == 12 else (Q(152) if pos == 3 else f0)
            cola(out, texto(f'{pos}ª', SERIF_B, 300, AMARELO, 8), 330, 400, entra(f, ini, 3), 1.0 + 0.06 * (1 - entra(f, ini, 5)))
            cola(out, texto('maior fabricante', SERIF_B, 58, BRANCO, 5), 720, 360, entra(f, ini + 3))
            cola(out, texto('do mundo', SERIF_B, 58, BRANCO, 5), 720, 430, entra(f, ini + 3))
        legenda(out, f, 0.64 * H)
    elif n == 1:                                                              # texto grande sobre o rosto
        out = (rosto * (1 - GRAD_BAIXO)).astype(np.uint8)
        cola(out, texto('QUEM É DO RAMO DE', SERIF_B, 76, BRANCO, 6, 3), W / 2, 1340, entra(f, Q(0)))
        cola(out, texto('MÁQUINAS', SERIF_B, 178, AMARELO, 8, 4), W / 2, 1480, entra(f, Q(5), 3), 1.0 + 0.05 * (1 - entra(f, Q(5), 5)))
        cola(out, texto('sabe', SERIF_I, 84, BRANCO, 6), W / 2, 1630, entra(f, Q(6)))
    elif n == 15:                                                             # frase grande sobre o rosto escurecido
        g = cv2.cvtColor(rosto, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32)
        out = ((rosto * 0.35 + g * 0.65) * 0.42).astype(np.uint8)
        cola(out, texto('E sabe o que eu', SERIF_B, 96, BRANCO, 6), W / 2, 1040, entra(f, Q(157)))
        cola(out, texto('FIQUEI', SERIF_B, 150, AMARELO, 8, 4), W / 2, 1190, entra(f, Q(162), 3))
        cola(out, texto('SABENDO?', SERIF_B, 150, AMARELO, 8, 4), W / 2, 1350, entra(f, Q(163), 3))
    elif n == 16:                                                             # 51% por trás da pessoa
        out = rosto.copy()
        if f >= Q(170, -40):
            fundo = rosto.copy(); ini = Q(170, -40)
            cola(fundo, texto('51%', SERIF_B, 430, AMARELO, 10), W / 2, 560, entra(f, ini, 3), 1.0 + 0.07 * (1 - entra(f, ini, 6)))
            cola(fundo, texto('EXPORTAÇÃO', SERIF_B, 112, BRANCO, 6, 6), W / 2, 270, entra(f, Q(177)))
            m = pessoa(rosto); out = (rosto * m + fundo * (1 - m)).astype(np.uint8)
        legenda(out, f, 0.64 * H)
    elif n == 17:                                                             # cena clara com gráfico e título por etapas
        out = FC.copy()
        cola(out, texto('O primeiro ano', SERIF_B, 92, GRAFITE), W / 2, 300, entra(f, Q(185)))
        cola(out, texto('na história da XCMG', SERIF_I, 70, GRAFITE), W / 2, 400, entra(f, Q(188)))
        base = 1340
        for x, alt, cor, rot, val, i in ((300, 612, (0, 196, 242), 'EXPORTAÇÃO', '51%', 196), (600, 588, (120, 122, 126), 'MERCADO INTERNO', '49%', 201)):
            if f < Q(i): continue
            h = int(alt * ease((f - Q(i)) / 12.0))
            cv2.rectangle(out, (x, base - h), (x + 180, base), cor, -1)
            cola(out, texto(val, SERIF_B, 96, GRAFITE), x + 90, base - h - 70, entra(f, Q(i) + 8))
            cola(out, texto(rot, SERIF_B, 40, GRAFITE, 0, 2), x + 90, base + 50, entra(f, Q(i)))
        legenda(out, f, 0.82 * H, escura=True)
    if n > 1 and not (n in (8, 19) or (n in (7, 8, 18, 19, 22) and n - 1 in (7, 8, 18, 19, 22))):   # clarão de luz na troca de plano
        a = {0: 0.8, 1: 0.55, 2: 0.35, 3: 0.2, 4: 0.1}.get(r, 0)
        if a: out = np.clip(out + (np.array([225, 240, 255], np.float32) - out) * a * CLARAO, 0, 255).astype(np.uint8)
    if n < 22 and f1 - f <= 2 and not (n in (7, 18) or (n + 1 in (8, 19))):
        nx = n + 1
        if not (n in (7, 8, 18, 19, 22) and nx in (7, 8, 18, 19, 22)):
            a = {2: 0.25, 1: 0.55}[f1 - f]; out = np.clip(out + (np.array([225, 240, 255], np.float32) - out) * a * CLARAO, 0, 255).astype(np.uint8)
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--folha'); ap.add_argument('--de', type=int, default=0); ap.add_argument('--ate', type=int, default=NQ)
    ap.add_argument('--saida', default=os.path.join(E, '06-render', 'corte-01-sem-som.mp4')); ap.add_argument('--passo', type=int, default=0)
    a = ap.parse_args()
    if a.folha:                                                              # um quadro por trecho (a 70 % do trecho), para conferir
        alvo = sorted(set([int(BE[k][0] + 0.7 * (BE[k][1] - BE[k][0])) for k in BE] + ([int(x) for x in range(a.de, a.ate, a.passo)] if a.passo else [])))
    else: alvo = None
    sel = set(BE) if not alvo else {next(k for k, (x, y) in BE.items() if x <= f < y) for f in alvo}
    if not a.folha: sel = {k for k, (x, y) in BE.items() if y > a.de and x < a.ate}
    if a.folha: prepara(sel)
    ent = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(E, '02-corte', 'clipe-limpo.mp4'), '-an', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    sai = None
    if not a.folha:
        os.makedirs(os.path.dirname(a.saida), exist_ok=True)
        sai = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', f'{FPS_N}/{FPS_D}', '-i', '-',
                                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.saida], stdin=subprocess.PIPE)
    tiras = []
    for f in range(NQ):
        buf = ent.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if f >= a.ate: break
        if alvo is not None:
            if f not in alvo: continue
        elif f < a.de: continue
        if not a.folha:                                                  # carrega o b-roll de um trecho por vez (memória)
            na = next(k for k, (x, y) in BE.items() if x <= f < y)
            if na in (2, 4, 5, 9, 11, 20, 21) and na not in CL: CL.clear(); prepara({na})
        out = quadro(f, np.frombuffer(buf, np.uint8).reshape(H, W, 3))
        if sai: sai.stdin.write(out.tobytes())
        else:
            t = cv2.resize(out, (270, 480)); cv2.putText(t, f'q{f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2); tiras.append(t)
        if sai and f % 240 == 0: print('quadro', f, '/', NQ, flush=True)
    ent.kill()
    if sai: sai.stdin.close(); sai.wait(); print('render ok', a.saida)
    else:
        cols = 8; linhas = [np.hstack(tiras[i:i + cols] + [np.zeros_like(tiras[0])] * (cols - len(tiras[i:i + cols]))) for i in range(0, len(tiras), cols)]
        cv2.imwrite(a.folha, np.vstack(linhas)); print('folha ok', len(tiras))

if __name__ == '__main__': main()
