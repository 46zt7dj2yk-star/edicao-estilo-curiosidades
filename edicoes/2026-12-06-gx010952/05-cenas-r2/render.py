#!/usr/bin/env python3
"""Render do GX010952 no estilo próprio aprovado no IMG_6995, com destaque verde. Um quadro por vez, em cima do clipe limpo.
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
CREME, AMARELO, BRANCO, GRAFITE = (239, 230, 210), (61, 220, 132), (255, 255, 255), (40, 41, 44)
SEAM = 979                    # emenda da tela dividida: 51 % da altura (medido no modelo R3)
ROSTO_Y0 = 430                # janela do rosto na metade de baixo: linhas 480 a 1421 do clipe

B = json.load(open(os.path.join(E, '03-plano', 'beats.json'), encoding='utf-8'))
ws = json.load(open(os.path.join(E, '02-corte', 'palavras-ataque.json'), encoding='utf-8'))['palavras'][:225]
NQ = int(round(B['duracao_ms'] / QMS))
def wt(i): return float(ws[i].get('ataque_ms', ws[i]['ini_ms']))
def q(ms): return int(round(ms / QMS))
BE = {b['n']: (q(b['ini']), q(b['fim']) if b['n'] < len(B['beats']) else NQ) for b in B['beats']}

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


ACC = AMARELO                      # cor de destaque desta edição: verde (61, 220, 132)
ACC_BGR, ACC_ESC, GRAF_BGR = (132, 220, 61), (24, 140, 80), (44, 41, 40)
ROSTOS = {1, 2, 3, 5, 8, 11, 15, 17}     # trechos em que o plano de fundo é o rosto em tela cheia

# ---------- desenhos próprios (sem imagem externa) ----------
def casa(w, h, noite, luz):
    """Casa desenhada em tons de cinza; janelas e porta na cor de destaque com força `luz` (0..1)."""
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    ceu0, ceu1 = (18, 44) if noite else (70, 120)
    im = np.repeat((ceu0 + (ceu1 - ceu0) * yy)[..., None] * np.ones((1, w, 1), np.float32), 3, 2).copy()
    r = np.random.default_rng(3)
    if noite:
        for _ in range(90): cv2.circle(im, (int(r.uniform(0, w)), int(r.uniform(0, h * 0.42))), 1 if r.random() < .8 else 2, (150, 150, 150), -1)
    P = lambda x, y: (int(x * w), int(y * h))
    cv2.rectangle(im, P(0, .78), P(1, 1), (22,) * 3 if noite else (58,) * 3, -1)
    corpo, telh, porta = ((72,) * 3, (46,) * 3, (30,) * 3) if noite else ((178,) * 3, (112,) * 3, (86,) * 3)
    cv2.rectangle(im, P(.26, .48), P(.74, .78), corpo, -1)
    cv2.fillPoly(im, [np.array([P(.20, .48), P(.50, .29), P(.80, .48)], np.int32)], telh)
    cv2.rectangle(im, P(.62, .32), P(.67, .42), telh, -1)
    jan = [(.31, .54, .41, .64), (.59, .54, .69, .64), (.46, .62, .54, .78)]
    m = np.zeros((h, w), np.float32)
    for x0, y0, x1, y1 in jan: cv2.rectangle(m, P(x0, y0), P(x1, y1), 1.0, -1)
    cor = np.array(ACC_BGR, np.float32) * (0.35 + 0.65 * luz) + np.array(porta, np.float32) * (0.65 * (1 - luz))
    im = im * (1 - m[..., None]) + cor * m[..., None]
    for x0, y0, x1, y1 in jan[:2]:
        cv2.line(im, P((x0 + x1) / 2, y0), P((x0 + x1) / 2, y1), corpo, 3); cv2.line(im, P(x0, (y0 + y1) / 2), P(x1, (y0 + y1) / 2), corpo, 3)
    brilho = cv2.GaussianBlur(m, (0, 0), w * 0.06)[..., None]
    im += np.array(ACC_BGR, np.float32) * brilho * 0.85 * luz
    im += cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.1)[..., None] * 5
    return np.clip(im, 0, 255).astype(np.uint8)
CASA6 = casa(W, SEAM, False, 1.0)
CASA7A, CASA7B = casa(W, H, True, 0.15).astype(np.float32), casa(W, H, True, 1.0).astype(np.float32)

_dc = {}
def datacenter(f):
    """Parede de racks com luzes que piscam, 1080 x SEAM."""
    if 'base' not in _dc:
        b = np.full((SEAM, W, 3), 20, np.uint8); r = np.random.default_rng(5); leds = []
        for c in range(4):
            x0 = 50 + c * 250; cv2.rectangle(b, (x0, 60), (x0 + 220, SEAM - 90), (48, 46, 44), -1); cv2.rectangle(b, (x0, 60), (x0 + 220, SEAM - 90), (86, 84, 80), 3)
            for k in range(16):
                y = 84 + k * 50; cv2.rectangle(b, (x0 + 14, y), (x0 + 206, y + 36), (33, 32, 31), -1)
                for j in range(5): cv2.line(b, (x0 + 26 + j * 16, y + 8), (x0 + 26 + j * 16, y + 28), (58, 56, 54), 2)
                for j in range(3): leds.append((x0 + 150 + j * 20, y + 18, int(r.integers(0, 40)), int(r.integers(5, 12))))
        g = np.linspace(0, 1, 90, dtype=np.float32)[:, None, None]; b[-90:] = (b[-90:] * (1 - 0.6 * g)).astype(np.uint8)
        _dc['base'], _dc['leds'] = b, leds
    im = _dc['base'].copy(); luz = np.zeros((SEAM, W), np.float32)
    for x, y, fase, per in _dc['leds']:
        if ((f + fase) // per) % 3 != 0: cv2.circle(luz, (x, y), 5, 1.0, -1)
    glow = cv2.GaussianBlur(luz, (0, 0), 7)[..., None] * 0.9 + luz[..., None]
    return np.clip(im + np.array(ACC_BGR, np.float32) * glow, 0, 255).astype(np.uint8)

def computador(out, ligado):
    """Monitor desenhado no centro da cena clara; `ligado` de 0 a 1."""
    tela = np.array((176, 238, 160), np.float32) * ligado + np.array((78, 78, 78), np.float32) * (1 - ligado)
    cv2.rectangle(out, (290, 690), (790, 1030), GRAF_BGR, -1); cv2.rectangle(out, (308, 708), (772, 1012), tuple(int(v) for v in tela), -1)
    if ligado > 0.5:
        for k, larg in enumerate((300, 380, 240, 340, 200)): cv2.line(out, (340, 750 + k * 50), (340 + larg, 750 + k * 50), (70, 120, 80), 8)
    cv2.rectangle(out, (510, 1030), (570, 1100), GRAF_BGR, -1); cv2.rectangle(out, (410, 1100), (670, 1122), GRAF_BGR, -1)
    cv2.circle(out, (760, 1021), 5, ACC_BGR if ligado > 0.5 else (120, 120, 120), -1)
def pilula(out, txt, ativo, alfa):
    cor = ACC_BGR if ativo else (150, 150, 150)
    if alfa <= 0: return
    cv2.rectangle(out, (260, 1230), (820, 1330), cor, -1)
    cola(out, texto(txt, SERIF_B, 56, GRAFITE, 0, 3), W / 2, 1280, alfa)
def predio(out, nvis, nlit):
    """Prédio de 4 x 5 casinhas; aparecem `nvis` e acendem `nlit` (ordem de leitura)."""
    cv2.rectangle(out, (270, 640), (810, 1350), GRAF_BGR, 6); cv2.line(out, (250, 640), (830, 640), GRAF_BGR, 10)
    for k in range(20):
        if k >= nvis: break
        c, l = k % 4, k // 4; x = 300 + c * 125; y = 690 + l * 128
        cor = ACC_BGR if k < nlit else (170, 170, 170)
        cv2.rectangle(out, (x, y + 30), (x + 95, y + 100), cor, -1); cv2.fillPoly(out, [np.array([(x - 8, y + 30), (x + 47, y), (x + 103, y + 30)], np.int32)], GRAF_BGR)
        cv2.rectangle(out, (x + 36, y + 60), (x + 59, y + 100), GRAF_BGR, -1)

# ---------- b-roll gerado (Higgsfield), em 05-imagens/originais ----------
def clipe(arq, n, alto=H, oy=0):
    """n quadros 1080 x alto do vídeo inteiro, esticado no tempo para caber em n quadros."""
    cam = os.path.join(ORIG, arq)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', cam], capture_output=True, text=True).stdout)
    k = (n * QMS / 1000.0) / dur
    vf = f"setpts={k:.5f}*(PTS-STARTPTS),minterpolate=fps={FPS_N}/{FPS_D}:mi_mode=blend,scale={W}:{H}:flags=bicubic,crop={W}:{alto}:0:{oy}"
    pr = subprocess.run(['ffmpeg', '-v', 'error', '-i', cam, '-an', '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    a = np.frombuffer(pr.stdout, np.uint8); m = len(a) // (W * alto * 3); a = a[:m * W * alto * 3].reshape(m, alto, W, 3)
    if m < n: a = np.concatenate([a, np.repeat(a[-1:], n - m, 0)])
    return a
def so_luz(im):
    """Preto e branco, deixando em cor só a luz quente das janelas."""
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 8) & (hsv[..., 0] <= 36) & (hsv[..., 1] > 60) & (hsv[..., 2] > 120)).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] * np.array([1.03, 1.0, 0.97], np.float32)
    return np.clip(im * m + g * (1 - m), 0, 255).astype(np.uint8)
CL = {}
def broll(n):
    if n not in CL:
        CL.clear(); nq = BE[n][1] - BE[n][0]
        CL[n] = clipe({6: 'hf-casa-entardecer.mp4', 7: 'hf-casa-noite.mp4', 14: 'hf-datacenter.mp4'}[n], nq, H if n == 7 else SEAM, OY.get(n, 0))
    return CL[n]
OY = {6: 640, 14: 320}

def quadro(f, rosto):
    n = next(k for k, (a, b) in BE.items() if a <= f < b) if f < NQ else len(BE)
    f0, f1 = BE[n]; r = f - f0; p = r / max(1, f1 - f0 - 1); Q = lambda i, d=0: q(wt(i) + d)
    if n in (11, 15, 17):                                                      # rosto + legenda
        out = rosto.copy(); legenda(out, f, 0.64 * H)
    elif n in (1, 3, 5, 8):                                                    # texto grande sobre o rosto (sem legenda)
        out = (rosto * (1 - GRAD_BAIXO)).astype(np.uint8)
        L = {1: (('COMECEI UM', 84, BRANCO, 1), ('NOVO PROJETO', 124, ACC, 5)), 3: (('A PRIMEIRA COISA', 88, BRANCO, 20), ('QUE VEIO À CABEÇA', 96, ACC, 24)),
             5: (('DE FORMA', 96, BRANCO, 45), ('SIMPLES', 190, ACC, 48)), 8: (('O QUE ISSO', 100, BRANCO, 77), ('QUER DIZER?', 132, ACC, 77))}[n]
        (t1, s1, c1, w1), (t2, s2, c2, w2) = L
        cola(out, texto(t1, SERIF_B, s1, c1, 6, 3), W / 2, 1380, entra(f, max(f0, Q(w1))))
        ini = max(f0, Q(w2)); cola(out, texto(t2, SERIF_B, s2, c2, 8, 4), W / 2, 1380 + s1 * 0.55 + s2 * 0.6, entra(f, ini, 3), 1.0 + 0.05 * (1 - entra(f, ini, 5)))
    elif n == 2:                                                               # “IA” por trás da pessoa
        out = rosto.copy()
        if f >= Q(11):
            fundo = rosto.copy(); ini = Q(13, -40)
            cola(fundo, texto('FUNCIONÁRIO DE', SERIF_B, 104, BRANCO, 6, 6), W / 2, 210, entra(f, Q(11)))
            if f >= ini: cola(fundo, texto('IA', SERIF_B, 600, ACC, 10), W / 2, 520, entra(f, ini, 3), 1.0 + 0.07 * (1 - entra(f, ini, 6)))
            m = pessoa(rosto); out = (rosto * m + fundo * (1 - m)).astype(np.uint8)
        legenda(out, f, 0.64 * H)
    elif n == 4:                                                               # título: 24 horas / 7 dias
        out = FE.copy()
        cola(out, texto('trabalhando', SERIF_I, 62, CREME), W / 2, 690, 0.8 * entra(f, Q(32)))
        cola(out, texto('24 HORAS', SERIF_B, 190, CREME, 0, 6), W / 2, 830, entra(f, Q(36)))
        cola(out, texto('por dia', SERIF_I, 62, CREME), W / 2, 960, 0.8 * entra(f, Q(38)))
        cola(out, texto('7 DIAS', SERIF_B, 190, ACC, 0, 6), W / 2, 1100, entra(f, Q(40)))
        cola(out, texto('por semana', SERIF_I, 62, CREME), W / 2, 1230, 0.8 * entra(f, Q(42)))
        legenda(out, f, 0.78 * H)
    elif n == 6:                                                               # tela dividida: casa
        out = dividida(rosto, broll(6)[r]); legenda(out, f, SEAM)
    elif n == 7:                                                               # casa à noite, janelas acendem em “casa”
        out = so_luz(broll(7)[r]); legenda(out, f, 0.885 * H)
    elif n in (9, 10):                                                         # computador da empresa: ligado → desligado
        out = FC.copy()
        if n == 9:
            cola(out, texto('Instalado num computador', SERIF_B, 78, GRAFITE), W / 2, 290, entra(f, Q(88)))
            cola(out, texto('dentro da empresa', SERIF_I, 70, GRAFITE), W / 2, 390, entra(f, Q(95)))
            computador(out, 1.0); pilula(out, 'TRABALHANDO', True, entra(f, Q(93)))
        else:
            d = f >= Q(102)
            cola(out, texto('Desligou o computador,' if d else 'Instalado num computador', SERIF_B, 78, GRAFITE), W / 2, 290, entra(f, Q(102)) if d else 1)
            cola(out, texto('a ferramenta para de trabalhar.' if f >= Q(109) else 'dentro da empresa', SERIF_I, 70, GRAFITE), W / 2, 390, entra(f, Q(109)) if f >= Q(109) else (0 if d else 1))
            computador(out, 1.0 - ease((f - Q(102)) / 6.0)); pilula(out, 'PARADA' if f >= Q(111) else 'TRABALHANDO', f < Q(111), 1)
        legenda(out, f, 0.82 * H, escura=True)
    elif n in (12, 13):                                                        # prédio de casas: aparecem e depois acendem
        out = FC.copy()
        cola(out, texto('VPS', SERIF_B, 160, GRAFITE, 0, 6), W / 2, 250, entra(f, Q(131)) if n == 12 else 1)
        if n == 12:
            cola(out, texto('é como um prédio', SERIF_I, 70, GRAFITE), W / 2, 390, entra(f, Q(136)))
            cola(out, texto('alugando várias casas', SERIF_I, 70, GRAFITE), W / 2, 475, entra(f, Q(138)))
            if f >= Q(136): predio(out, int(np.clip((f - Q(138)) / 1.2 + 1, 0, 20)), 0)
        else:
            cola(out, texto('abertas e ligadas', SERIF_I, 70, GRAFITE), W / 2, 390, entra(f, Q(144)))
            cola(out, texto('24 horas · 7 dias', SERIF_B, 84, ACC_ESC), W / 2, 480, entra(f, Q(148)))
            predio(out, 20, int(np.clip((f - Q(144)) / 2.0 + 1, 0, 20)))
        legenda(out, f, 0.82 * H, escura=True)
    elif n == 14:                                                              # tela dividida: data center
        out = dividida(rosto, broll(14)[r]); legenda(out, f, SEAM)
    elif n == 16:                                                              # lista de três itens
        out = FC.copy()
        cola(out, texto('Agora estamos definindo', SERIF_I, 70, GRAFITE), W / 2, 330, entra(f, Q(188)))
        for k, (t, i) in enumerate((('REGRAS', 192), ('MODELOS MENTAIS', 193), ('CONTEXTO', 196))):
            a = entra(f, Q(i))
            if a <= 0: continue
            y = 720 + k * 190; cv2.rectangle(out, (150, y - 40), (230, y + 40), ACC_BGR, -1)
            cv2.line(out, (166, y), (186, y + 20), GRAF_BGR, 8); cv2.line(out, (186, y + 20), (216, y - 20), GRAF_BGR, 8)
            tx = texto(t, SERIF_B, 72, GRAFITE, 0, 3); cola(out, tx, 270 + tx.shape[1] / 2 - 30, y, a)
        legenda(out, f, 0.82 * H, escura=True)
    if n > 1 and not (n in ROSTOS and n - 1 in ROSTOS) and n not in (10, 13):  # clarão de luz na troca de plano (não entre planos de rosto nem dentro da mesma cena)
        a = {0: 0.8, 1: 0.55, 2: 0.35, 3: 0.2, 4: 0.1}.get(r, 0)
        if a: out = np.clip(out + (np.array([225, 240, 255], np.float32) - out) * a * CLARAO, 0, 255).astype(np.uint8)
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--folha'); ap.add_argument('--extra', default='')
    ap.add_argument('--saida', default=os.path.join(E, '06-render', 'corte-01-sem-som.mp4')); a = ap.parse_args()
    alvo = None
    if a.folha: alvo = sorted(set([int(BE[k][0] + 0.75 * (BE[k][1] - BE[k][0])) for k in BE] + [int(x) for x in a.extra.split(',') if x]))
    ent = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(E, '02-corte', 'clipe-limpo.mp4'), '-an', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    sai = None
    if not a.folha:
        os.makedirs(os.path.dirname(a.saida), exist_ok=True)
        sai = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', f'{FPS_N}/{FPS_D}', '-i', '-',
                                '-c:v', 'libx264', '-crf', '22', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.saida], stdin=subprocess.PIPE)
    tiras = []
    for f in range(NQ):
        buf = ent.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if alvo is not None and f not in alvo: continue
        out = quadro(f, np.frombuffer(buf, np.uint8).reshape(H, W, 3))
        if sai:
            sai.stdin.write(out.tobytes())
            if f % 240 == 0: print('quadro', f, '/', NQ, flush=True)
        else:
            t = cv2.resize(out, (270, 480)); cv2.putText(t, f'q{f}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2); tiras.append(t)
    ent.kill()
    if sai: sai.stdin.close(); sai.wait(); print('render ok', a.saida, 'quadros', f + 1)
    else:
        cols = 9; linhas = [np.hstack(tiras[i:i + cols] + [np.zeros_like(tiras[0])] * (cols - len(tiras[i:i + cols]))) for i in range(0, len(tiras), cols)]
        cv2.imwrite(a.folha, np.vstack(linhas)); print('folha ok', len(tiras))

if __name__ == '__main__': main()
