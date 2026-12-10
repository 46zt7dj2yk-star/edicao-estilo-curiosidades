#!/usr/bin/env python3
"""Mural de investigação: um quadro de cortiça escura, grande, onde as pistas da história (fotos presas com alfinete, documentos,
bilhetes, tiras batidas à máquina, carimbos, barbante e riscos de marcador) vão sendo colocadas no tempo da fala, e uma câmera
que passeia de uma pista à outra. Pedido do apresentador em 09/12/2026: "estilo investigação, tipo fotos em cima de um mural,
profissional, de boa qualidade".

Como funciona:
  - o quadro inteiro é uma imagem só (BW x BH px); cada peça entra num quadro do vídeo com uma animação curta e, quando a animação
    acaba, é "assentada" (pintada de vez) no quadro. Por isso os quadros do vídeo têm de ser pedidos em ordem crescente;
  - a câmera de cada tomada é uma lista de chegadas (quadro, centro x, centro y, zoom, duração do movimento); entre as chegadas ela
    fica quase parada (aproximação lenta, respiração de câmera na mão) e treme de leve quando um carimbo bate;
  - o movimento rápido ganha borrão (média de 4 subquadros), a luz é um foco no meio com as bordas caindo para o preto e um pouco
    de desfoque nos cantos, como lente.
Este arquivo é o motor (texturas, peças, câmera). O que vai em cada lugar do mural deste vídeo está em mural_plano.py."""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BW, BH = 3700, 8000
AQUI = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(AQUI)
FD = os.path.join(AQUI, 'fontes'); FOTOS = os.path.join(E, '05-imagens', 'mural')
MAQ, MARC, MAO, CAR, COUR = 'SpecialElite-Regular.ttf', 'PermanentMarker-Regular.ttf', 'Kalam-Bold.ttf', 'Anton-Regular.ttf', 'CourierPrime-Bold.ttf'
PAPEL, TINTA = (238, 232, 218), (34, 30, 30)                       # RGB
VERM, VERDE_M, AZUL_C = (196, 34, 38), (26, 150, 84), (36, 58, 132)   # RGB: marcador/carimbo vermelho, marcador verde, caneta azul
_f = {}
def fnt(nome, s):
    k = (nome, int(s))
    if k not in _f: _f[k] = ImageFont.truetype(os.path.join(FD, nome), int(s))
    return _f[k]
def bgr(c): return (c[2], c[1], c[0])

# ---------- sprites: BGR pré-multiplicado + alfa (uint8) ----------
def premult(rgb, alfa):
    """rgb (h, w, 3) RGB reto + alfa (h, w) 0..255 → sprite BGR pré-multiplicado."""
    a = np.asarray(alfa, np.float32) / 255.0; out = np.empty(rgb.shape[:2] + (4,), np.uint8)
    out[..., :3] = (np.asarray(rgb, np.float32)[..., ::-1] * a[..., None] + 0.5).astype(np.uint8); out[..., 3] = (a * 255 + 0.5).astype(np.uint8); return out
def sombra(spr, dx=9, dy=15, blur=13, alfa=0.55):
    """Sprite com a sombra projetada embaixo (a luz vem de cima, da esquerda)."""
    m = int(blur * 3 + max(abs(dx), abs(dy)) + 4); h, w = spr.shape[:2]
    sh = np.zeros((h + 2 * m, w + 2 * m), np.float32); sh[m + dy:m + dy + h, m + dx:m + dx + w] = spr[..., 3] / 255.0
    sh = cv2.GaussianBlur(sh, (0, 0), blur) * alfa
    out = np.zeros((h + 2 * m, w + 2 * m, 4), np.float32); a = np.zeros_like(sh); a[m:m + h, m:m + w] = spr[..., 3] / 255.0
    out[m:m + h, m:m + w, :3] = spr[..., :3]; out[..., 3] = (a + sh * (1 - a)) * 255
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)
def cola_spr(base, spr, cx, cy):
    """Cola um sprite sobre outro (os dois pré-multiplicados), centrado em (cx, cy) do de baixo. Aumenta o de baixo se precisar."""
    h, w = spr.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    ex = max(0, -x0, -y0, x0 + w - base.shape[1], y0 + h - base.shape[0])
    if ex: base = cv2.copyMakeBorder(base, ex, ex, ex, ex, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); x0 += ex; y0 += ex
    reg = base[y0:y0 + h, x0:x0 + w].astype(np.float32); a = spr[..., 3:4].astype(np.float32) / 255.0
    base[y0:y0 + h, x0:x0 + w] = np.clip(spr.astype(np.float32) + reg * (1 - a) + 0.5, 0, 255).astype(np.uint8)
    return base, ex

# ---------- texturas ----------
def cortica(w, h, seed=5):
    """Cortiça escura: grânulos (células de Voronoi) de tons diferentes, com vãos escuros entre eles e manchas largas de luz."""
    rng = np.random.default_rng(seed); n = int(w * h / 110)
    pts = np.ones((h, w), np.uint8); pts[rng.integers(0, h, n), rng.integers(0, w, n)] = 0
    d, lab = cv2.distanceTransformWithLabels(pts, cv2.DIST_L2, 3, labelType=cv2.DIST_LABEL_PIXEL); del pts
    nl = int(lab.max()) + 1; tons = rng.normal(1.0, 0.17, nl).astype(np.float32); k = rng.random(nl)
    tons[k < 0.08] *= 0.50; tons[k > 0.93] *= 1.32; mist = rng.random(nl).astype(np.float32)
    t = tons[lab] * (1 - 0.42 * np.clip((d - 2.6) / 3.2, 0, 1)); u = mist[lab]; del lab, d
    t = cv2.GaussianBlur(t, (0, 0), 0.75); u = cv2.GaussianBlur(u, (0, 0), 0.75)
    gr = cv2.GaussianBlur(rng.normal(0, 1, (h // 16 + 2, w // 16 + 2)).astype(np.float32), (0, 0), 9); gr = cv2.resize(gr / (np.abs(gr).max() + 1e-6), (w, h), interpolation=cv2.INTER_CUBIC)
    t *= 1 + 0.16 * gr; del gr
    c1, c2 = np.array([30, 50, 78], np.float32), np.array([20, 31, 50], np.float32)                 # BGR: castanho claro e escuro do grânulo
    out = np.empty((h, w, 3), np.uint8)
    for c in range(3): out[..., c] = np.clip((c2[c] + (c1[c] - c2[c]) * u) * t + rng.normal(0, 1.6, (h, w)).astype(np.float32), 0, 255)
    return out
def papel(w, h, cor=PAPEL, seed=0):
    """Folha de papel (RGB): grão fino, manchas largas muito leves, bordas um nada mais escuras."""
    rng = np.random.default_rng(seed); f1 = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.7) * 3.0
    f2 = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (h // 8 + 2, w // 8 + 2)).astype(np.float32), (0, 0), 2.5), (w, h), interpolation=cv2.INTER_CUBIC) * 14
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); borda = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    luz = (1 - 0.11 * np.exp(-borda / 10.0)) * (1.025 - 0.06 * yy / h)
    return np.clip((np.array(cor, np.float32)[None, None] + (f1 + f2)[..., None]) * luz[..., None], 0, 255).astype(np.uint8)
def _rasgo(w, h, rng, amp=5, lados='lr'):
    """Máscara 0..255 de um papel com as pontas (esquerda/direita) rasgadas à mão."""
    m = np.full((h, w), 255, np.uint8)
    def perfil(n): return np.clip(cv2.GaussianBlur(rng.normal(0, 1, (n, 1)).astype(np.float32), (0, 0), 2.2)[:, 0] * amp * 2.2 + amp, 0, 3 * amp).astype(int)
    if 'l' in lados:
        for y, k in enumerate(perfil(h)): m[y, :k] = 0
    if 'r' in lados:
        for y, k in enumerate(perfil(h)): m[y, w - k:] = 0
    return cv2.GaussianBlur(m, (0, 0), 0.7)
def _tinta(rgb, mk, cor, alfa=1.0):
    """Pinta `cor` no papel onde a máscara mk (0..255) manda."""
    a = (np.asarray(mk, np.float32) / 255.0 * alfa)[..., None]; return (rgb * (1 - a) + np.array(cor, np.float32) * a).astype(np.uint8)
def _mk_texto(tam, itens, falha=0.0, seed=0):
    """Máscara L com textos: itens = [(x, y, texto, fonte, espaço, âncora)], âncora 'l' (esquerda) ou 'm' (centro em x).
    falha > 0: tinta irregular (máquina de escrever, carimbo)."""
    im = Image.new('L', tam, 0); d = ImageDraw.Draw(im); rng = np.random.default_rng(seed)
    for x, y, t, f, esp, anc in itens:
        larg = sum(f.getlength(ch) + esp for ch in t) - esp
        if anc == 'm': x -= larg / 2
        for ch in t:
            d.text((x, y + (rng.integers(-1, 2) if falha else 0)), ch, font=f, fill=int(rng.uniform(205, 255)) if falha else 255); x += f.getlength(ch) + esp
    mk = np.array(im, np.float32)
    if falha:
        n = cv2.GaussianBlur(rng.normal(0, 1, (tam[1], tam[0])).astype(np.float32), (0, 0), 1.3); n = n / (n.std() + 1e-6)
        mk *= np.clip(1 - falha * np.clip(n - 0.2, 0, 2), 0.25, 1)
    return mk
def larg_txt(t, f, esp=0): return sum(f.getlength(ch) + esp for ch in t) - esp
def fonte_cabe(nome, t, larg, smax, esp=0, smin=18):
    s = smax
    while s > smin and larg_txt(t, fnt(nome, s), esp) > larg: s -= 2
    return fnt(nome, s)

# ---------- peças ----------
_pin = {}
def pino(cor=(206, 36, 40), r=19):
    """Alfinete de cabeça redonda visto de cima, com reflexo e sombra curta."""
    k = (cor, r)
    if k in _pin: return _pin[k]
    S = 4; n = (r * 2 + 8) * S; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); c = n / 2; R = r * S
    d = np.hypot(xx - c, yy - c) / R; corpo = np.clip((1 - d) * R / 1.5, 0, 1)
    luz = 0.62 + 0.55 * np.clip(1 - np.hypot(xx - (c - 0.30 * R), yy - (c - 0.34 * R)) / (1.25 * R), 0, 1) ** 1.4
    brilho = np.exp(-(((xx - (c - 0.34 * R)) / (0.20 * R)) ** 2 + ((yy - (c - 0.40 * R)) / (0.15 * R)) ** 2))
    rgb = np.clip(np.array(cor, np.float32)[None, None] * (luz * (1 - 0.35 * np.clip(d - 0.72, 0, 1) / 0.28))[..., None] + 235 * brilho[..., None] * 0.85, 0, 255)
    rgb = cv2.resize(rgb, (n // S, n // S), interpolation=cv2.INTER_AREA); a = cv2.resize(corpo * 255, (n // S, n // S), interpolation=cv2.INTER_AREA)
    _pin[k] = sombra(premult(rgb, a), int(r * 0.55), int(r * 0.85), r * 0.32, 0.62); return _pin[k]
P_VERM, P_VERDE, P_AMAR, P_PRETO = (206, 36, 40), (30, 168, 92), (232, 178, 40), (52, 50, 52)

def _carrega(nome):
    for ext in ('.jpg', '.jpeg', '.png', '.webp'):
        p = os.path.join(FOTOS, nome + ext)
        if os.path.exists(p): return cv2.imread(p, cv2.IMREAD_COLOR)
    return None
def _pendente(nome, w, h):
    im = np.zeros((h, w, 3), np.uint8); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    im[:] = (38 + 30 * (1 - np.hypot((xx - w / 2) / w, (yy - h / 2) / h) * 1.6))[..., None]
    cv2.putText(im, nome, (24, h // 2), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (150, 150, 150), 2, cv2.LINE_AA)
    cv2.putText(im, '(foto a gerar)', (24, h // 2 + 44), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (110, 110, 110), 2, cv2.LINE_AA); return im
def foto(nome, w, h, pb=True, borda=24, pin=P_VERM, seed=0, foco=(0.5, 0.5)):
    """Foto revelada em papel, com margem clara e alfinete em cima. pb=True: preto e branco de "prova"; False: cor contida.
    Devolve (sprite, dy do alfinete em relação ao centro)."""
    im = _carrega(nome); rng = np.random.default_rng(seed + 11)
    if im is None: im = _pendente(nome, w, h)
    ih, iw = im.shape[:2]; k = max(w / iw, h / ih); cw, ch = w / k, h / k
    x0 = int(np.clip(foco[0] * iw - cw / 2, 0, iw - cw)); y0 = int(np.clip(foco[1] * ih - ch / 2, 0, ih - ch))
    im = cv2.resize(im[y0:y0 + int(ch), x0:x0 + int(cw)], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    g = im @ np.array([0.114, 0.587, 0.299], np.float32)
    if pb:
        x = np.clip((g - 0.03) / 0.94, 0, 1); x = x * x * (3 - 2 * x) * 0.55 + x * 0.45
        im = np.stack([x * 0.93, x * 0.975, x * 1.0], -1)                                         # P&B levemente quente (BGR)
    else:
        im = im * 0.66 + g[..., None] * 0.34; im = np.clip((im - 0.02) / 0.96, 0, 1); im = (im * im * (3 - 2 * im)) * 0.4 + im * 0.6
        im = im * np.array([0.94, 0.985, 1.02], np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); vin = 1 - 0.30 * (((xx - w / 2) / (w * 0.72)) ** 2 + ((yy - h / 2) / (h * 0.72)) ** 2)
    im = np.clip(im * vin[..., None] + rng.normal(0, 0.016, (h, w, 1)).astype(np.float32), 0, 1)
    im += (0.045 * np.exp(-((xx * 0.8 + yy * 0.6 - 0.42 * (w + h)) / (0.16 * (w + h))) ** 2))[..., None]   # reflexo do papel brilhante
    fw, fh = w + 2 * borda, h + 2 * borda; folha = papel(fw, fh, (241, 237, 228), seed)[..., ::-1].copy()      # BGR
    folha[borda - 2:borda + h + 2, borda - 2:borda + w + 2] = (folha[borda - 2:borda + h + 2, borda - 2:borda + w + 2] * 0.80).astype(np.uint8)
    folha[borda:borda + h, borda:borda + w] = np.clip(im * 255, 0, 255).astype(np.uint8)
    spr = np.dstack([folha, np.full((fh, fw), 255, np.uint8)]); spr = sombra(spr, 10, 17, 15, 0.60)
    dy = -(fh / 2) + 20
    if pin: spr, _ = cola_spr(spr, pino(pin), spr.shape[1] / 2, spr.shape[0] / 2 + dy)
    return spr, dy
def tira(texto, tam=70, fonte=MAQ, cor=PAPEL, tinta=TINTA, esp=2, pad=(38, 22), seed=0, pin=None, sublinha=None):
    """Tira de papel com texto batido à máquina, pontas rasgadas. sublinha=(cor RGB): risco de marcador embaixo do texto."""
    f = fnt(fonte, tam); asc, desc = f.getmetrics(); tw = int(larg_txt(texto, f, esp)); w, h = tw + 2 * pad[0], asc + desc + 2 * pad[1] + (14 if sublinha else 0)
    rng = np.random.default_rng(seed + 3); rgb = papel(w, h, cor, seed)
    rgb = _tinta(rgb, _mk_texto((w, h), [(pad[0], pad[1] + 4, texto, f, esp, 'l')], 0.55, seed), tinta, 0.94)
    if sublinha:
        mk = np.zeros((h, w), np.uint8); xs = np.linspace(pad[0] - 6, w - pad[0] + 6, 40); ys = h - pad[1] - 2 + 3 * np.sin(xs / 37.0) + rng.normal(0, 0.8, 40)
        cv2.polylines(mk, [np.stack([xs, ys], 1).astype(np.int32)], False, 255, 9, cv2.LINE_AA); rgb = _tinta(rgb, mk, sublinha, 0.9)
    spr = sombra(premult(rgb, _rasgo(w, h, rng)), 6, 10, 9, 0.55)
    if pin: spr, _ = cola_spr(spr, pino(pin, 15), spr.shape[1] / 2 - w / 2 + 30, spr.shape[0] / 2)
    return spr
def postit(linhas, lado=330, cor=(244, 211, 94), tinta=(26, 26, 32), fonte=MARC, smax=92, seed=0):
    """Bilhete adesivo quadrado com 1 a 3 linhas escritas com marcador."""
    if isinstance(linhas, str): linhas = [linhas]
    rgb = papel(lado, lado, cor, seed).astype(np.float32); yy, xx = np.mgrid[0:lado, 0:lado].astype(np.float32)
    rgb *= (1.04 - 0.16 * np.clip((xx + yy) / (2 * lado) - 0.45, 0, 1) - 0.07 * np.clip(1 - yy / 46.0, 0, 1))[..., None]      # faixa da cola em cima, canto de baixo levantado
    f = min((fonte_cabe(fonte, t, lado * 0.84, smax) for t in linhas), key=lambda q: q.size); asc, desc = f.getmetrics(); alt = (asc + desc) * 0.92
    y = lado / 2 - alt * len(linhas) / 2 + 6
    mk = _mk_texto((lado, lado), [(lado / 2, y + i * alt, t, f, 0, 'm') for i, t in enumerate(linhas)])
    rgb = _tinta(np.clip(rgb, 0, 255), mk, tinta, 0.93)
    return sombra(premult(rgb, np.full((lado, lado), 255, np.uint8)), 7, 16, 12, 0.55)
def fita(texto, tam=54, cor=(226, 208, 168), tinta=(30, 30, 36), seed=0):
    """Pedaço de fita crepe com uma palavra escrita a marcador (identifica o que está preso embaixo)."""
    f = fnt(MARC, tam); asc, desc = f.getmetrics(); tw = int(larg_txt(texto, f)); w, h = tw + 76, asc + desc + 10
    rng = np.random.default_rng(seed + 5); rgb = papel(w, h, cor, seed)
    rgb = _tinta(rgb, _mk_texto((w, h), [(w / 2, 2, texto, f, 0, 'm')]), tinta, 0.92)
    a = (_rasgo(w, h, rng, 3).astype(np.float32) * 0.93).astype(np.uint8)
    return sombra(premult(rgb, a), 4, 6, 6, 0.45)
def documento(titulo, campos, w=480, h=640, seed=0, pin=P_VERM):
    """Folha de formulário batida à máquina: título, campos com linha e um bloco de texto ilegível (riscos cinza) com assinatura."""
    rng = np.random.default_rng(seed + 7); rgb = papel(w, h, (240, 236, 226), seed); itens = []; mk = np.zeros((h, w), np.float32)
    ft = fonte_cabe(COUR, titulo, w - 70, 40); itens.append((w / 2, 62, titulo, ft, 1, 'm')); y = 150; fc = fnt(COUR, 24)
    linhas = np.zeros((h, w), np.uint8); cv2.line(linhas, (36, 118), (w - 36, 118), 255, 3)
    for c in campos:
        itens.append((40, y, c, fc, 0, 'l')); x1 = 40 + int(fc.getlength(c)) + 10; cv2.line(linhas, (x1, y + 26), (w - 40, y + 26), 150, 2); y += 54
    y += 14
    while y < h - 150:
        cv2.line(linhas, (40, y), (int(w - 40 - rng.uniform(0, 120)), y), 105, 5); y += 26
    xs = np.linspace(w - 250, w - 60, 60); ys = h - 92 + 16 * np.sin(xs / 9.0) * np.exp(-((xs - (w - 150)) / 80.0) ** 2) + 6 * np.sin(xs / 23.0)
    rub = np.zeros((h, w), np.uint8); cv2.polylines(rub, [np.stack([xs, ys], 1).astype(np.int32)], False, 255, 3, cv2.LINE_AA); cv2.line(linhas, (w - 260, h - 62), (w - 40, h - 62), 150, 2)
    rgb = _tinta(rgb, _mk_texto((w, h), itens, 0.5, seed), TINTA, 0.92); rgb = _tinta(rgb, linhas, (70, 68, 70), 0.55); rgb = _tinta(rgb, rub, AZUL_C, 0.85)
    spr = sombra(np.dstack([rgb[..., ::-1], np.full((h, w), 255, np.uint8)]), 8, 14, 12, 0.58)
    if pin: spr, _ = cola_spr(spr, pino(pin, 16), spr.shape[1] / 2, spr.shape[0] / 2 - h / 2 + 22)
    return spr
def carimbo(texto, tam=190, cor=VERM, seed=0, moldura=True):
    """Carimbo de tinta: letras pesadas dentro de moldura dupla, com falhas de tinta."""
    f = fnt(CAR, tam); esp = int(tam * 0.06); tw = int(larg_txt(texto, f, esp)); asc, desc = f.getmetrics(); px, py = int(tam * 0.34), int(tam * 0.16)
    w, h = tw + 2 * px, asc + desc + 2 * py - int(tam * 0.12); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); x = px
    for ch in texto: d.text((x, py - int(tam * 0.10)), ch, font=f, fill=255); x += f.getlength(ch) + esp
    if moldura:
        g = max(6, tam // 16); d.rounded_rectangle((g // 2, g // 2, w - 1 - g // 2, h - 1 - g // 2), tam // 7, outline=255, width=g)
        d.rounded_rectangle((g * 2.1, g * 2.1, w - 1 - g * 2.1, h - 1 - g * 2.1), tam // 9, outline=255, width=max(2, g // 3))
    rng = np.random.default_rng(seed + 9); mk = np.array(im, np.float32)
    n1 = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (h // 6 + 2, w // 6 + 2)).astype(np.float32), (0, 0), 1.6), (w, h), interpolation=cv2.INTER_CUBIC); n1 /= n1.std() + 1e-6
    n2 = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0); n2 /= n2.std() + 1e-6
    mk *= np.clip(1.05 - 0.55 * np.clip(n1 - 0.35, 0, 2) - 0.5 * np.clip(n2 - 1.0, 0, 2), 0.12, 1) * 0.9
    mk = cv2.GaussianBlur(mk, (0, 0), 0.9); rgb = np.empty((h, w, 3), np.float32); rgb[:] = cor
    return premult(rgb, mk)
def escrito(texto, tam=120, cor=VERM, fonte=MARC, esp=0):
    """Palavra escrita direto no papel/quadro com marcador (fundo transparente)."""
    f = fnt(fonte, tam); asc, desc = f.getmetrics(); w, h = int(larg_txt(texto, f, esp)) + 40, asc + desc + 30
    mk = _mk_texto((w, h), [(20, 12, texto, f, esp, 'l')]); rgb = np.empty((h, w, 3), np.float32); rgb[:] = cor
    return premult(rgb, mk * 0.94)
def cartao(w, h, itens_maq=(), cor=(240, 236, 226), seed=0, pin=P_VERM, pautado=False):
    """Cartão/ficha de papel com textos batidos à máquina: itens_maq = [(x, y, texto, tamanho, âncora)]. pautado: ficha com linhas."""
    rgb = papel(w, h, cor, seed)
    if pautado:
        ln = np.zeros((h, w), np.uint8)
        for y in range(118, h - 20, 52): cv2.line(ln, (0, y), (w, y), 255, 2)
        rgb = _tinta(rgb, ln, (120, 150, 190), 0.45); ln[:] = 0; cv2.line(ln, (0, 70), (w, 70), 255, 3); rgb = _tinta(rgb, ln, (200, 70, 70), 0.6)
    if itens_maq: rgb = _tinta(rgb, _mk_texto((w, h), [(x, y, t, fnt(MAQ, s), 2, a) for x, y, t, s, a in itens_maq], 0.5, seed), TINTA, 0.93)
    spr = sombra(np.dstack([rgb[..., ::-1], np.full((h, w), 255, np.uint8)]), 8, 14, 12, 0.58)
    if pin: spr, _ = cola_spr(spr, pino(pin, 17), spr.shape[1] / 2, spr.shape[0] / 2 - h / 2 + 24)
    return spr

# ---------- riscos (barbante e marcador): caminhos em coordenadas do mural ----------
def curva_fio(p0, p1, barriga=0.06, n=48):
    """Barbante entre dois alfinetes, com uma barriga leve para baixo."""
    p0, p1 = np.array(p0, np.float32), np.array(p1, np.float32); t = np.linspace(0, 1, n)[:, None]
    c = (p0 + p1) / 2 + np.array([0, np.hypot(*(p1 - p0)) * barriga], np.float32)
    return (1 - t) ** 2 * p0 + 2 * t * (1 - t) * c + t ** 2 * p1
def elipse_mao(cx, cy, rx, ry, seed=0, voltas=1.12, n=90):
    """Círculo feito à mão em volta de algo: começa em cima, à esquerda, e passa um pouco do ponto de partida."""
    rng = np.random.default_rng(seed); t = np.linspace(-2.4, -2.4 + 2 * np.pi * voltas, n); k = np.linspace(1.05, 0.96, n) * (1 + 0.025 * np.sin(3 * t + rng.uniform(0, 6)))
    ang = rng.uniform(-0.12, 0.12); x = rx * k * np.cos(t); y = ry * k * np.sin(t)
    return np.stack([cx + x * np.cos(ang) - y * np.sin(ang), cy + x * np.sin(ang) + y * np.cos(ang)], 1).astype(np.float32)
def visto(cx, cy, s=60):
    p = np.array([[-1.0, 0.05], [-0.62, 0.45], [-0.30, 0.86], [0.05, 0.30], [0.55, -0.42], [1.15, -1.05]], np.float32) * s
    return _suave(p + (cx, cy))
def xis(cx, cy, s=60): return [_suave(np.array([[-1, -1], [0, 0.05], [1, 1]], np.float32) * s + (cx, cy)), _suave(np.array([[1, -1], [0.05, 0], [-1, 1]], np.float32) * s + (cx, cy))]
def risco(p0, p1, onda=5, n=40):
    p0, p1 = np.array(p0, np.float32), np.array(p1, np.float32); t = np.linspace(0, 1, n)[:, None]; d = p1 - p0; nrm = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6)
    return p0 + d * t + nrm * (onda * np.sin(t * 9.0))
def seta(p0, p1, cabeca=46):
    p0, p1 = np.array(p0, np.float32), np.array(p1, np.float32); d = (p1 - p0) / (np.hypot(*(p1 - p0)) + 1e-6); nrm = np.array([-d[1], d[0]])
    return [risco(p0, p1, 4), np.stack([p1 - d * cabeca + nrm * cabeca * 0.6, p1, p1 - d * cabeca - nrm * cabeca * 0.6]).astype(np.float32)]
def _suave(p, n=40):
    """Passa uma curva suave (Catmull-Rom) pelos pontos."""
    p = np.asarray(p, np.float32); q = np.vstack([p[0], p, p[-1]]); out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, max(4, n // (len(p) - 1)), endpoint=False):
            out.append(0.5 * ((2 * q[i]) + (-q[i - 1] + q[i + 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (-q[i - 1] + 3 * q[i] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    out.append(p[-1]); return np.array(out, np.float32)

def _aplica(dst, spr, M, alfa=1.0):
    """Desenha o sprite pré-multiplicado em dst (BGR) com a transformação afim M (2x3, px do sprite → px de dst)."""
    h, w = spr.shape[:2]; esc = math.sqrt(abs(M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]))
    while esc < 0.56 and min(h, w) > 8:                                   # redução forte: encolhe antes (média de área) para não serrilhar
        spr = cv2.resize(spr, (w // 2, h // 2), interpolation=cv2.INTER_AREA); M = M.copy(); M[:, :2] *= np.array([w / (w // 2), h / (h // 2)], np.float32)[None, :]; h, w = spr.shape[:2]; esc *= 2
    cant = np.float32([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]]) @ M.T
    x0, y0 = np.floor(cant.min(0)).astype(int) - 1; x1, y1 = np.ceil(cant.max(0)).astype(int) + 1
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(dst.shape[1], x1), min(dst.shape[0], y1)
    if X0 >= X1 or Y0 >= Y1: return
    Ml = M.astype(np.float32).copy(); Ml[0, 2] -= X0; Ml[1, 2] -= Y0
    r = cv2.warpAffine(spr, Ml, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)).astype(np.float32)
    reg = dst[Y0:Y1, X0:X1]; reg[:] = np.clip(reg * (1 - r[..., 3:4] * (alfa / 255.0)) + r[..., :3] * alfa + 0.5, 0, 255).astype(np.uint8)

class Peca:
    """Uma peça de papel/foto no mural. anim: 'cai' (foto pousa), 'pop' (bilhete), 'carimbo', 'surge' ou 'revela' (escrita aparece
    da esquerda para a direita)."""
    def __init__(s, spr, x, y, rot=0.0, f0=0, anim='cai', dur=5, esc=1.0, som=None):
        s.spr, s.x, s.y, s.rot, s.f0, s.anim, s.dur, s.esc, s.assentado = spr, x, y, rot, f0, anim, dur, esc, False
        s.som = som if som is not None else {'cai': 'pino', 'pop': 'nota', 'carimbo': 'carimbo', 'revela': 'risco'}.get(anim)
    def desenha(s, dst, C, x):
        e, r, a, spr = s.esc, s.rot, 1.0, s.spr; h, w = spr.shape[:2]
        if x < 1:
            if s.anim == 'cai': e *= 1 + 0.20 * (1 - x) ** 2; r += 5 * (1 - x) ** 2; a = min(1.0, x * 2.5)
            elif s.anim == 'pop': e *= 1 + 0.30 * (1 - x) ** 2; r -= 6 * (1 - x) ** 2; a = min(1.0, x * 3)
            elif s.anim == 'carimbo': e *= 1 + 0.9 * (1 - x) ** 3; a = 0.3 + 0.7 * x
            elif s.anim == 'surge': a = x
            elif s.anim == 'revela':
                k = max(2, int(w * x)); spr = spr[:, :k]
        c, sn = math.cos(math.radians(r)) * e, math.sin(math.radians(r)) * e
        A = np.float32([[c, -sn, s.x - (c * w / 2 - sn * h / 2)], [sn, c, s.y - (sn * w / 2 + c * h / 2)]])
        M = np.empty((2, 3), np.float32); M[:, :2] = C[:, :2] @ A[:, :2]; M[:, 2] = C[:, :2] @ A[:, 2] + C[:, 2]
        _aplica(dst, spr, M, a)
class Traco:
    """Barbante ('fio') ou marcador ('marc') que se desenha ao longo do caminho. trechos: lista de arrays (n, 2) no mural."""
    def __init__(s, trechos, f0, dur, tipo='fio', cor=VERM, esp=7, som=None):
        if isinstance(trechos, np.ndarray): trechos = [trechos]
        s.tr = [np.asarray(t, np.float32) for t in trechos]; s.f0, s.dur, s.tipo, s.cor, s.esp, s.assentado = f0, dur, tipo, bgr(cor), esp, False
        s.comp = [np.concatenate([[0], np.cumsum(np.hypot(*np.diff(t, axis=0).T))]) for t in s.tr]; s.total = sum(c[-1] for c in s.comp)
        s.som = som if som is not None else ('fio' if tipo == 'fio' else 'risco')
    def desenha(s, dst, C, x):
        falta = s.total * (1 - (1 - min(1.0, x)) ** 1.6) if x < 1 else s.total + 1; z = math.sqrt(abs(C[0, 0] * C[1, 1] - C[0, 1] * C[1, 0]))
        for t, cp in zip(s.tr, s.comp):
            if falta <= 0: break
            if falta >= cp[-1]: p = t
            else:
                k = int(np.searchsorted(cp, falta)); u = (falta - cp[k - 1]) / max(1e-6, cp[k] - cp[k - 1]); p = np.vstack([t[:k], t[k - 1] + (t[k] - t[k - 1]) * u])
            falta -= cp[-1]
            if len(p) >= 2: (_fio if s.tipo == 'fio' else _marcador)(dst, p @ C[:, :2].T + C[:, 2], s.esp * z, s.cor)
def _reg(dst, P, m):
    x0, y0 = np.floor(P.min(0)).astype(int) - m; x1, y1 = np.ceil(P.max(0)).astype(int) + m
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(dst.shape[1], x1), min(dst.shape[0], y1)
    return (X0, Y0, X1, Y1) if X0 < X1 and Y0 < Y1 else None
def _fx(P): return [np.round(P * 8).astype(np.int32)]
def _fio(dst, P, esp, cor):
    b = _reg(dst, P, int(esp * 4 + 14))
    if not b: return
    X0, Y0, X1, Y1 = b; reg = dst[Y0:Y1, X0:X1]; Q = P - (X0, Y0); e = max(1, int(round(esp)))
    m = np.zeros(reg.shape[:2], np.uint8); cv2.polylines(m, _fx(Q + (esp * 0.8, esp * 1.5)), False, 255, e, cv2.LINE_AA, 3); m = cv2.GaussianBlur(m, (0, 0), max(1.0, esp * 0.55))
    reg[:] = (reg * (1 - 0.50 * m[..., None] / 255.0)).astype(np.uint8)
    esc = tuple(int(c * 0.62) for c in cor); cv2.polylines(reg, _fx(Q), False, esc, e, cv2.LINE_AA, 3)
    if e >= 3:
        cv2.polylines(reg, _fx(Q - (esp * 0.16, esp * 0.16)), False, cor, max(1, int(round(esp * 0.58))), cv2.LINE_AA, 3)
        d = np.hypot(*np.diff(Q, axis=0).T); cp = np.concatenate([[0], np.cumsum(d)])                         # torção do barbante: tracinhos na diagonal
        for u in np.arange(esp, cp[-1], esp * 1.7):
            k = min(len(Q) - 1, int(np.searchsorted(cp, u))); t = (Q[k] - Q[k - 1]) / (d[k - 1] + 1e-6); c0 = Q[k - 1] + t * (u - cp[k - 1]); nrm = np.array([-t[1], t[0]])
            a, bb = c0 + (nrm * 0.42 - t * 0.30) * esp, c0 - (nrm * 0.42 - t * 0.30) * esp
            cv2.line(reg, tuple(np.round(a * 8).astype(int)), tuple(np.round(bb * 8).astype(int)), esc, 1, cv2.LINE_AA, 3)
def _marcador(dst, P, esp, cor):
    b = _reg(dst, P, int(esp * 2 + 6))
    if not b: return
    X0, Y0, X1, Y1 = b; reg = dst[Y0:Y1, X0:X1]; Q = P - (X0, Y0); m = np.zeros(reg.shape[:2], np.uint8); n = len(Q)
    for i in range(0, n - 1, 3):
        e = max(1, int(round(esp * (0.86 + 0.2 * math.sin(i * 0.23) + 0.1 * min(1, i / 8)))))
        cv2.polylines(m, _fx(Q[i:i + 4]), False, 255, e, cv2.LINE_AA, 3)
    a = (cv2.GaussianBlur(m, (0, 0), 0.6).astype(np.float32) * (0.92 / 255.0))[..., None]
    reg[:] = (reg * (1 - a) + np.array(cor, np.float32) * a).astype(np.uint8)

class Mural:
    def __init__(s, seed=5):
        s.tela = cortica(BW, BH, seed); s.elems, s.tomadas, s.impactos, s.sons, s._mips, s._prox = [], [], [], [], {}, 0
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        s.luz = (0.20 + 0.98 * np.exp(-(((xx - 540) / 900) ** 2 + ((yy - 800) / 1250) ** 2) ** 1.15))[..., None] * np.array([0.97, 1.0, 1.03], np.float32)[None, None]
        s.base_esc = (1 - 0.50 * np.clip((yy - 1380) / 420, 0, 1))[..., None]                    # embaixo cai para o preto: é onde vai a legenda
        s.borra = np.clip((np.hypot((xx - 540) / 620, (yy - 880) / 1050) - 0.80) / 0.55, 0, 1)[..., None] * 0.85
        rng = np.random.default_rng(3); s.grao = [rng.normal(0, 2.0, (H, W, 1)).astype(np.float32) for _ in range(5)]
    # --- montagem ---
    def poe(s, e):
        s.elems.append(e)
        if isinstance(e, Peca) and e.anim == 'carimbo': s.impactos.append(e.f0 + 2)
        if e.som: s.sons.append((e.f0 + (2 if e.som == 'carimbo' else 0), e.som, e.dur))
        return e
    def tomada(s, f0, f1, chaves):
        """chaves: [(quadro de chegada, cx, cy, zoom[, quadros de movimento])]; a 1ª vale desde o começo da tomada."""
        s.tomadas.append({'f0': f0, 'f1': f1, 'ch': [(c[0], c[1], c[2], c[3], c[4] if len(c) > 4 else 12) for c in chaves]})
        for c in chaves[1:]:
            if (c[4] if len(c) > 4 else 12) <= 16: s.sons.append((c[0] - (c[4] if len(c) > 4 else 12), 'voo', 0))
    def fecha(s): s.elems.sort(key=lambda e: e.f0)
    def ativo(s, f): return any(t['f0'] <= f < t['f1'] for t in s.tomadas)
    # --- câmera ---
    def camera(s, f):
        T = next((t for t in s.tomadas if t['f0'] <= f < t['f1']), None) or min(s.tomadas, key=lambda t: abs(t['f0'] - f))
        ch = T['ch']; p = np.array([ch[0][1], ch[0][2], math.log(ch[0][3])], np.float64); ult = T['f0']
        for fk, cx, cy, z, d in ch[1:]:
            q = np.array([cx, cy, math.log(z)])
            if f >= fk: p = q; ult = fk
            elif f > fk - d:
                t = (f - (fk - d)) / d; t = t * t * t * (t * (6 * t - 15) + 10); p = p + (q - p) * t; break
            else: break
        k = f - T['f0']; x = min(1.0, (k + 1) / 7.0); cx, cy, z = p[0], p[1], math.exp(p[2])
        z *= (1 + 0.00042 * (f - ult)) * (1 + 0.045 * (1 - x) ** 2)                                # aproximação lenta + pequeno salto na entrada
        cx += 5 * math.sin(k / 31.0); cy += 4 * math.sin(k / 23.0 + 1.3); rot = 0.30 * math.sin(k / 47.0 + 0.5); tx = ty = 0.0
        for fi in s.impactos:
            dk = f - fi
            if 0 <= dk < 8: amp = 15 * math.exp(-dk / 1.7); ty += amp * math.cos(dk * 2.7); tx += 0.45 * amp * math.sin(dk * 3.3)
        return cx, cy, z, rot, tx, ty
    @staticmethod
    def matriz(cx, cy, z, rot=0.0, tx=0.0, ty=0.0):
        c, sn = math.cos(math.radians(rot)) * z, math.sin(math.radians(rot)) * z
        return np.float32([[c, -sn, W / 2 + tx - (c * cx - sn * cy)], [sn, c, H / 2 + ty - (sn * cx + c * cy)]])
    # --- quadro ---
    def assenta(s, f):
        I = np.float32([[1, 0, 0], [0, 1, 0]])
        while s._prox < len(s.elems) and f >= s.elems[s._prox].f0 + s.elems[s._prox].dur:
            e = s.elems[s._prox]; e.desenha(s.tela, I, 1.0); e.assentado = True; s._prox += 1; s._mips.clear()
    def _mip(s, n):
        if n not in s._mips: s._mips[n] = cv2.resize(s.tela if n == 1 else s._mip(n - 1), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
        return s._mips[n]
    def _vista(s, f):
        cam = s.camera(f); C = s.matriz(*cam); z = cam[2]; n = 0 if z >= 0.60 else 1 if z >= 0.30 else 2
        M = C.copy(); M[:, :2] *= 2 ** n
        v = cv2.warpAffine(s.tela if n == 0 else s._mip(n), M, (W, H), flags=cv2.INTER_CUBIC if z > 1.03 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        for e in s.elems[s._prox:]:
            if e.f0 > f: break
            e.desenha(v, C, float(np.clip((f - e.f0 + 1) / e.dur, 0, 1)))
        return v
    def quadro(s, f, legenda=True):
        s.assenta(int(f)); a, b = s.camera(f - 1), s.camera(f)
        mov = b[2] * math.hypot(b[0] - a[0], b[1] - a[1]) + abs(math.log(b[2] / a[2])) * 900
        if mov > 10 and s.ativo(f - 1):                                                         # câmera andando: borrão (obturador de meio quadro)
            n = int(np.clip(mov * 0.5 / 3.0, 4, 36)); v = np.zeros((H, W, 3), np.float32)       # subquadros a no máximo ~3 px um do outro
            for k in range(n): v += s._vista(f - 0.5 * k / (n - 1))
            v /= n; px = b[2] * (b[0] - a[0]) * 0.5 / n; py = b[2] * (b[1] - a[1]) * 0.5 / n; L = math.hypot(px, py)
            if L > 1.2:                                                                           # o que sobra entre dois subquadros vira um risco contínuo
                kn = int(math.ceil(L)) | 1; ker = np.zeros((kn, kn), np.float32); c = kn // 2
                cv2.line(ker, (int(round(c - px / 2)), int(round(c - py / 2))), (int(round(c + px / 2)), int(round(c + py / 2))), 1.0, 1); v = cv2.filter2D(v, -1, ker / ker.sum())
        else: v = s._vista(f).astype(np.float32)
        d = cv2.GaussianBlur(v, (0, 0), 3.2); v = v + (d - v) * s.borra
        v = v * s.luz * (s.base_esc if legenda else 1.0) * (1 + 0.012 * math.sin(f * 1.7) * math.sin(f * 0.31)) + s.grao[int(f) % 5]
        return np.clip(v, 0, 255).astype(np.uint8)
