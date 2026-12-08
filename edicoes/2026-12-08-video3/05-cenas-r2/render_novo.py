#!/usr/bin/env python3
"""Vídeo 3 (os dois agentes de IA da Triama) no estilo novo (movimento, legenda, cenas de objeto e som).
Medido nas 3 referências novas (00-referencias/mede.py): plano mediano de 1,0 a 2,0 s; aproximação no rosto em degrau
(5 a 7 % por salto, em 1 a 3 quadros), sem zoom contínuo; bloco de legenda mediano de 520 a 670 ms; palavra-chave grande em cor.
Tudo aqui é desenho próprio: fonte Inter Bold (OFL), cores e sons gerados neste arquivo.
Uso: python3 render_novo.py [--folha saida.jpg]"""
import os, sys, json, subprocess, argparse, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

E = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
FPS_N, FPS_D = 24000, 1001
QMS = 1000.0 * FPS_D / FPS_N
SANS = '/root/.claude/skills/edicao-estilo-curiosidades/motor/fontes/Inter-Bold.ttf'
if not os.path.exists(SANS):
    SANS = subprocess.run(['find', '/root/.claude/skills/edicao-estilo-curiosidades', '-name', 'Inter-Bold.ttf'], capture_output=True, text=True).stdout.split('\n')[0]
BRANCO, VERDE = (255, 255, 255), (61, 220, 132)
ws = json.load(open(os.path.join(E, '02-corte', 'palavras-ataque.json'), encoding='utf-8'))['palavras']
def wt(i): return float(ws[i].get('ataque_ms', ws[i]['ini_ms']))
def Q(i, d=0): return int(round((wt(i) + d) / QMS))
_fc, _tc = {}, {}
def texto(t, s, cor, sombra=8, esp=0):
    k = (t, s, cor, sombra, esp)
    if k in _tc: return _tc[k]
    f = _fc.setdefault(s, ImageFont.truetype(SANS, s)); m = 40 + sombra * 3
    larg = int(sum(f.getlength(c) + esp for c in t)); asc, desc = f.getmetrics()
    im = Image.new('RGBA', (larg + 2 * m, asc + desc + 2 * m), (0, 0, 0, 0))
    def escreve(d, fill):
        x = m
        for c in t: d.text((x, m), c, font=f, fill=fill); x += f.getlength(c) + esp
    if sombra:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); escreve(ImageDraw.Draw(sh), (0, 0, 0, 255))
        sh = sh.filter(ImageFilter.GaussianBlur(sombra)); im = Image.alpha_composite(Image.alpha_composite(im, sh), sh)
    escreve(ImageDraw.Draw(im), cor + (255,)); _tc[k] = np.array(im); return _tc[k]
def cola(dst, rgba, cx, cy, alfa=1.0, escala=1.0):
    if alfa <= 0: return
    if abs(escala - 1) > 1e-3: rgba = cv2.resize(rgba, None, fx=escala, fy=escala, interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    r = rgba[ya - y0:yb - y0, xa - x0:xb - x0]; a = (r[..., 3:4].astype(np.float32) / 255.0) * alfa
    dst[ya:yb, xa:xb] = (dst[ya:yb, xa:xb] * (1 - a) + r[..., 2::-1] * a).astype(np.uint8)
def pop(f, f0, n=4):
    """Entrada em 'estalo': escala 1,18 → 1,0 e opacidade 0 → 1 em n quadros."""
    x = float(np.clip((f - f0 + 1) / n, 0, 1)); return x, 1.0 + 0.18 * (1 - x) ** 2


NW = len(ws); DUR = json.load(open(os.path.join(E, '02-corte', 'cortes.json'), encoding='utf-8'))['duracao_corte_ms']; NQ = int(round(DUR / QMS))
ESC, VERDE_ESC = (40, 41, 44), (16, 150, 84)
ORIG = os.path.join(E, '05-imagens', 'originais')
RASTRO = np.array(json.load(open(os.path.join(E, '02-corte', 'rastro.json')))['alvo'], np.float32)
ROSTO = np.array(json.load(open(os.path.join(E, '02-corte', 'rastro.json')))['rosto'], np.float32)   # centro do rosto, para o foco de luz

# ---------- roteiro (índices de palavra da legenda) ----------
# cenas de apoio em vídeo: (1ª palavra, palavra seguinte ao fim, clipe, início dentro do clipe em s, [(texto, tamanho, cor, y, palavra em que entra)])
# se o clipe ainda não existe em 05-imagens/originais, a cena fica no rosto com os mesmos títulos
OBJ = [
 (3, 9, 'hf3-1-dois.mp4', 0.3, [('agora são', 80, BRANCO, 300, 3), ('DOIS', 230, VERDE, 460, 4), ('funcionários de IA', 84, BRANCO, 1600, 5)]),
 (62, 70, 'hf3-2-braco.mp4', 0.5, [('meu', 80, BRANCO, 300, 65), ('BRAÇO DIREITO', 150, VERDE, 430, 67)]),
 (75, 84, 'hf3-3-celular.mp4', 0.9, [('meus grupos mais', 80, BRANCO, 300, 77), ('IMPORTANTES', 150, VERDE, 430, 81)]),
 (84, 93, 'hf3-4-edicao.mp4', 0.3, [('ele vai editar', 80, BRANCO, 300, 84), ('ESTE VÍDEO', 150, VERDE, 430, 87)]),
 (120, 133, 'hf3-5-busto.mp4', 0.0, [('ALEXANDRE', 150, VERDE, 1340, 121), ('o Grande', 96, BRANCO, 1465, 122), ('agente da liderança', 80, BRANCO, 1640, 128)]),
 (139, 151, 'hf-v7-cofre.mp4', 0.3, [('nenhuma informação', 80, BRANCO, 300, 143), ('PERDIDA', 170, VERDE, 440, 149)]),
 (165, 171, 'hf3-6-maquina.mp4', 0.4, [('e faz a', 80, BRANCO, 300, 165), ('TRANSCRIÇÃO', 150, VERDE, 430, 168)]),
 (304, NW, 'hf3-7-memoria.mp4', 0.0, [('ele vira a', 80, BRANCO, 250, 308), ('MEMÓRIA', 190, VERDE, 385, 312), ('da nossa empresa', 90, BRANCO, 1600, 313)]),
]
# cartão em tela cheia: (palavra inicial, palavra final, linha verde, linha branca, palavra em que a linha branca entra).
# Aqui ele esconde o trecho em que o apresentador diz “na empresa” já estendendo o braço para parar a gravação.
CARTAO = [(225, 229, 'SEJA PERDIDA', 'na empresa', 227)]
BROLL = [(100, 106)]                                                               # corredor de servidores em “nossa estrutura de inteligência”
# lista em tela cheia: (1ª palavra, palavra seguinte ao fim, [(texto, palavra em que entra, é continuação da linha anterior?)])
LISTA = [(259, 272, [('mexer em dinheiro', 259, False), ('editar informações', 263, False), ('mandar mensagens', 266, False), ('sem se identificar', 269, True)])]
CHAVE = {20: ('NINGUÉM FAZ NADA', 'SOZINHO', 24), 25: ('UM CUIDA DA', 'AGENDA', 30), 32: ('OUTRO CUIDA DO', 'PAGAMENTO', 37), 39: ('E OUTRO DA', 'VENDA', 42),
         49: ('A GENTE FAZ DA', 'MESMA FORMA', 52), 52: ('', 'JARVIS', 54), 72: ('CUIDA DOS MEUS', 'E-MAILS', 75), 106: ('EU SOLICITO', 'PRA ELE', 110),
         111: ('ELE SÓ TRABALHA', 'COMIGO', 115), 115: ('O SEGUNDO', 'AGENTE', 120), 160: ('PARTICIPA DE TODAS AS', 'REUNIÕES', 165),
         178: ('ELENCA AS', 'RESPONSABILIDADES', 183), 187: ('ELE', 'ACOMPANHA', 192), 217: ('NENHUMA', 'DECISÃO', 220), 
         232: ('MUITO', 'IMPORTANTE', 237), 242: ('NADA QUE NÃO É', 'SOLICITADO', 249), 252: ('REGRAS MUITO CLARAS', 'NÃO FAZER', 259),
         284: ('O QUE', 'NÃO FAZER', 287), 287: ('NO', 'PRÓXIMO VÍDEO', 290)}
tem_clipe = lambda o: os.path.exists(os.path.join(ORIG, o[2]))
def Qf(i): return NQ if i >= NW else Q(i, -42)
def cena(f):
    for o in OBJ:
        if Qf(o[0]) <= f < Qf(o[1]): return 'obj', o
    for c in CARTAO:
        if Qf(c[0]) <= f < Qf(c[1]): return 'cartao', c
    for l in LISTA:
        if Qf(l[0]) <= f < Qf(l[1]): return 'lista', l
    for b in BROLL:
        if Qf(b[0]) <= f < Qf(b[1]): return 'broll', b
    return 'rosto', None
# aproximações no rosto: um salto no começo de cada frase ou depois de uma pausa, alternando o tamanho
PUNCH, niveis, k = [(0, 1.12)], [1.24, 1.12, 1.28, 1.16, 1.22, 1.10], 0
for i in range(1, NW):
    ini = ws[i - 1]['palavra'][-1] in ',.?!' or ws[i]['ini_ms'] - ws[i - 1]['fim_ms'] > 320 or i in CHAVE or any(i == o[1] for o in OBJ) or any(i == b[1] for b in BROLL + [c[:2] for c in CARTAO] + [l[:2] for l in LISTA])
    if ini and Q(i) - Q(PUNCH[-1][0]) >= 20: PUNCH.append((i, 1.30 if i in CHAVE else niveis[k % len(niveis)])); k += 1
def escala_rosto(f):
    alvo, ant, f_ini = 1.12, 1.12, 0
    for i, s in PUNCH:
        if f >= Q(i, -42): ant, alvo, f_ini = alvo, s, Q(i, -42)
    x = float(np.clip((f - f_ini + 1) / 3.0, 0, 1)); x = 1 - (1 - x) ** 2
    return ant + (alvo - ant) * x
def aproxima(im, s, f):
    cx, cy = RASTRO[min(f, len(RASTRO) - 1)]; cy -= 60
    cx = float(np.clip(cx, W / (2 * s), W - W / (2 * s))); cy = float(np.clip(cy, H / (2 * s), H - H / (2 * s)))
    return cv2.warpAffine(im, np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]]), (W, H), flags=cv2.INTER_LINEAR)
def blocos():
    out, cur = [], []
    for i in range(NW):
        cur.append(i); t = ' '.join(ws[j]['palavra'] for j in cur)
        fim = ws[i]['palavra'][-1] in ',.?!' or i == NW - 1
        pausa = i + 1 < NW and ws[i + 1]['ini_ms'] - ws[i]['fim_ms'] > 250
        prox = len(t) + 1 + len(ws[i + 1]['palavra']) if i + 1 < NW else 99
        if fim or pausa or len(cur) == 2 or prox > 14: out.append((cur[0], cur[-1], t)); cur = []
    return out
BL = blocos()
SEM_LEG = [(o[0], o[1]) for o in OBJ] + [(c[0], c[1]) for c in CARTAO] + [(l[0], l[1]) for l in LISTA] + [(w, v[2]) for w, v in CHAVE.items()]
def legenda(dst, f, cy=1250):
    t = f * QMS
    for k2, (i0, i1, txt) in enumerate(BL):
        if any(a <= i0 < b for a, b in SEM_LEG): continue
        ini = wt(i0) - 20; fim = min(wt(BL[k2 + 1][0]) - 20 if k2 + 1 < len(BL) else 1e9, ws[i1]['fim_ms'] + 450)
        if ini <= t < fim:
            a, e = pop(f, int(round(ini / QMS)), 3); cola(dst, texto(txt.strip(',.'), 70, BRANCO, 7), W / 2, cy, a, 1.0 + (e - 1) * 0.5); return
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
FUNDO = np.clip(np.array([10, 16, 10], np.float32) + np.array([40, 105, 30], np.float32) * np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 900) / 760) ** 2))[..., None], 0, 255).astype(np.uint8)
VINH = np.clip(1.08 - 0.5 * (((xx - 540) / 900) ** 2 + ((yy - 960) / 1500) ** 2), 0.55, 1.0)[..., None]
VINH_CLARA = np.clip(1.04 - 0.22 * (((xx - 540) / 900) ** 2 + ((yy - 960) / 1500) ** 2), 0.8, 1.0)[..., None]

ESC_TOPO = (1 - 0.58 * np.clip((640 - yy) / 640, 0, 1))[..., None]                       # escurece o alto do quadro para o título ler bem
ESC_BASE = (1 - 0.55 * np.clip((yy - 1330) / 560, 0, 1))[..., None]                     # idem embaixo, quando a cena tem linha de texto lá
# ---------- tratamento de cor do rosto: "escuro profissional" (pedido do apresentador em 08/12/2026) ----------
# pretos fundos, meios-tons mais baixos, altas seguradas, um pouco menos de cor e um foco de luz que acompanha o rosto: o fundo cai
# e o rosto continua fácil de ver. Os clipes gerados e os cartões já são escuros e não passam por aqui.
NIVEIS_COR = {1: (0.040, 1.14, 0.95, 0.60, 0.10), 2: (0.050, 1.18, 0.95, 0.44, 0.14)}      # preto, gama, teto, piso do foco, dessaturação
def prepara_cor(nivel):
    global LUT_COR, FOCO, DESSAT
    if not nivel: LUT_COR = None; return
    preto, gama, teto, piso, DESSAT = NIVEIS_COR[nivel]; x = np.arange(256, dtype=np.float32) / 255
    def curva(pr, g):
        y = np.clip((x - pr) / (1 - pr), 0, 1) ** g; return (y * y * (3 - 2 * y) * 0.35 + y * 0.65) * teto      # leve S: mais contraste
    lut = np.stack([curva(preto, gama) + 0.012 * (1 - x) ** 3, curva(preto, gama), curva(preto + 0.005, gama + 0.02)], -1)   # sombra um nada fria
    LUT_COR = (np.clip(lut, 0, 1) * 255).astype(np.uint8).reshape(256, 1, 3)
    gy, gx = np.mgrid[-H:H, -W:W].astype(np.float32)
    foco = piso + (1 - piso) * np.exp(-((gx / 540) ** 2 + (gy / 780) ** 2) ** 1.1)
    FOCO = np.repeat((foco * 255).astype(np.uint8)[..., None], 3, -1)
prepara_cor(int(os.environ.get('COR', '2')))
def grada(im, f):
    if LUT_COR is None: return im
    cx, cy = ROSTO[min(f, len(ROSTO) - 1)]; cx = int(np.clip(cx, 0, W)); cy = int(np.clip(cy + 170, 0, H))     # centro do foco: entre o rosto e o peito
    im = cv2.LUT(im, LUT_COR); cinza = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    im = cv2.addWeighted(im, 1 - DESSAT, cinza, DESSAT, 0)
    return cv2.multiply(im, FOCO[H - cy:2 * H - cy, W - cx:2 * W - cx], scale=1 / 255)
_cl = {}
def clipe_obj(c):
    """Quadros 1080x1920 do clipe da cena, a partir de `ss`. Roda na velocidade natural; só desacelera (com mescla de quadros)
    se a cena durar mais do que o que sobra do clipe."""
    a0, a1, nome, ss, _ = c
    if nome not in _cl:
        _cl.clear(); n = Qf(a1) - Qf(a0); cam = os.path.join(ORIG, nome)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', cam], capture_output=True, text=True).stdout) - ss - 0.05
        k = (n * QMS / 1000.0) / dur
        vf = (f"setpts={k:.5f}*(PTS-STARTPTS),minterpolate=fps={FPS_N}/{FPS_D}:mi_mode=blend," if k > 1.02 else f"fps={FPS_N}/{FPS_D},") + f"scale={W}:{H}:flags=lanczos"
        pr = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', cam, '-an', '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
        a = np.frombuffer(pr.stdout, np.uint8); m = len(a) // (W * H * 3); _cl[nome] = a[:m * W * H * 3].reshape(m, H, W, 3)
    return _cl[nome]
def zoom_centro(im, s):
    if s <= 1.001: return im
    return cv2.warpAffine(im, np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]]), (W, H), flags=cv2.INTER_LINEAR)
_br = {}
def broll(f, b):
    if b not in _br:
        n = Qf(b[1]) - Qf(b[0]); cam = os.path.join(E, '..', '2026-12-06-gx010952', '05-imagens', 'originais', 'hf-datacenter.mp4')
        vf = f"fps={FPS_N}/{FPS_D},scale={W}:{H}:flags=bicubic"
        pr = subprocess.run(['ffmpeg', '-v', 'error', '-i', cam, '-an', '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
        a = np.frombuffer(pr.stdout, np.uint8); m = len(a) // (W * H * 3); _br[b] = a[:m * W * H * 3].reshape(m, H, W, 3)
    q = _br[b]; return q[min(len(q) - 1, f - Qf(b[0]))]

def cabe(rgba, larg=960):
    """Fator para o texto caber na largura útil da tela."""
    return min(1.0, larg / max(1, rgba.shape[1] - 120))

# ---------- cenas de texto em tela cheia (lista "NÃO FAZER" e cartão), refeitas a pedido do apresentador em 08/12/2026 ----------
# Ele achou a versão anterior simples demais nas letras e sem profundidade, e pediu mais escuro. Agora: fundo quase preto com três
# planos de pontos de luz desfocados em velocidades diferentes, título com degradê e brilho, itens em cartões de vidro com sombra.
DIR_INTER = '/usr/share/fonts/opentype/inter'
def fonte(nome, s):
    p = os.path.join(DIR_INTER, nome + '.otf'); return ImageFont.truetype(p if os.path.exists(p) else SANS, int(s))
def ease(x): x = float(np.clip(x, 0, 1)); return 1 - (1 - x) ** 3
def larg_texto(t, f, esp=0): return f.getlength(t) if not esp else sum(f.getlength(ch) + esp for ch in t) - esp
def fonte_que_cabe(nome, t, larg, esp=0, smax=220):
    s = smax
    while s > 40 and larg_texto(t, fonte(nome, s), esp) > larg: s -= 2
    return fonte(nome, s)
def mascara(t, f, esp=0, m=0):
    asc, desc = f.getmetrics(); im = Image.new('L', (int(larg_texto(t, f, esp)) + 2 * m, asc + desc + 2 * m), 0); d = ImageDraw.Draw(im)
    if not esp: d.text((m, m), t, font=f, fill=255)
    else:
        x = m
        for ch in t: d.text((x, m), ch, font=f, fill=255); x += f.getlength(ch) + esp
    return im
def camada(mk, cor, alfa=1.0):
    """Máscara L → imagem RGBA de uma cor só (alfa > 1 reforça brilhos desfocados)."""
    a = np.array(mk, np.float32) * alfa; im = np.zeros(a.shape + (4,), np.uint8); im[..., :3] = cor; im[..., 3] = np.clip(a, 0, 255); return Image.fromarray(im, 'RGBA')
def sobre(tam, *cams):
    im = Image.new('RGBA', tam, (0, 0, 0, 0))
    for c in cams: im = Image.alpha_composite(im, c)
    return im
def texto_pro(t, f, cor=(244, 248, 246), esp=0, sombra=8, m=40, alfa=1.0):
    mk = mascara(t, f, esp, m); cams = [camada(ImageChops.offset(mk, 0, max(1, sombra // 2)).filter(ImageFilter.GaussianBlur(sombra)), (0, 0, 0), 0.75)] if sombra else []
    return np.array(sobre(mk.size, *cams, camada(mk, cor, alfa)))
def titulo_pro(t, f, esp=0, topo=(248, 255, 251), base=VERDE, m=110):
    """Título com degradê (quase branco em cima → verde da marca embaixo), brilho verde atrás e sombra curta que o descola do fundo."""
    mk = mascara(t, f, esp, m); w, h = mk.size; _, y0, _, y1 = mk.getbbox()
    g = np.clip((np.arange(h, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None, None] ** 1.25
    cor = (np.array(topo, np.float32) * (1 - g) + np.array(base, np.float32) * g) * np.ones((1, w, 1), np.float32)
    letras = Image.fromarray(np.dstack([cor.astype(np.uint8), np.array(mk)]), 'RGBA')
    return np.array(sobre(mk.size, camada(mk.filter(ImageFilter.GaussianBlur(44)), base, 0.62),
                          camada(ImageChops.offset(mk, 0, 12).filter(ImageFilter.GaussianBlur(11)), (0, 0, 0), 0.8), letras))
def ret_arred(w, h, r, borda=0):
    """Máscara L de um retângulo arredondado (ou só a borda dele), com canto suave por superamostragem de 3x."""
    S = 3; im = Image.new('L', (w * S, h * S), 0); d = ImageDraw.Draw(im)
    if borda: d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, outline=255, width=borda * S)
    else: d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=255)
    return im.resize((w, h), Image.LANCZOS)
def no_quadro(tam, mk, x, y):
    im = Image.new('L', tam, 0); im.paste(mk, (int(x), int(y))); return im
MV = 100                                                                                     # margem em volta dos cartões (sombra e brilho)
def cartao_vidro(w, h, r=44):
    tam = (w + 2 * MV, h + 2 * MV); corpo = no_quadro(tam, ret_arred(w, h, r), MV, MV); borda = no_quadro(tam, ret_arred(w, h, r, 2), MV, MV)
    gy = np.clip((np.arange(tam[1], dtype=np.float32) - MV) / h, 0, 1)[:, None]
    def grad(mk, a0, a1, cor):
        x = np.zeros((tam[1], tam[0], 4), np.uint8); x[..., :3] = cor; x[..., 3] = np.clip(np.array(mk, np.float32) * (a0 + (a1 - a0) * gy), 0, 255); return Image.fromarray(x, 'RGBA')
    return np.array(sobre(tam, camada(ImageChops.offset(corpo, 0, 28).filter(ImageFilter.GaussianBlur(38)), (0, 0, 0), 0.72),      # sombra: o cartão flutua
                          grad(corpo, 0.150, 0.055, (198, 255, 226)),                                                              # vidro: mais claro em cima
                          grad(borda, 0.62, 0.14, (228, 255, 242))))                                                               # fio de luz na borda
def aro(w, h, r=44, cor=VERDE):
    tam = (w + 2 * MV, h + 2 * MV); borda = no_quadro(tam, ret_arred(w, h, r, 3), MV, MV)
    return np.array(sobre(tam, camada(borda.filter(ImageFilter.GaussianBlur(16)), cor, 2.2), camada(borda, cor, 0.9)))
def selo_x(s=104, m=54):
    """Selo vermelho com X branco: degradê, brilho em volta e reflexo em cima."""
    n = s + 2 * m; tam = (n, n); mk = no_quadro(tam, ret_arred(s, s, 30), m, m)
    gy = np.clip((np.arange(n, dtype=np.float32) - m) / s, 0, 1)[:, None, None]
    cor = (np.array((255, 110, 100), np.float32) * (1 - gy) + np.array((202, 40, 68), np.float32) * gy) * np.ones((1, n, 1), np.float32)
    corpo = Image.fromarray(np.dstack([cor.astype(np.uint8), np.array(mk)]), 'RGBA')
    luz = ImageChops.multiply(no_quadro(tam, ret_arred(s - 10, s // 2, 24), m + 5, m + 5), mk).filter(ImageFilter.GaussianBlur(2))
    S = 3; x = Image.new('L', (n * S, n * S), 0); d = ImageDraw.Draw(x); c0, k, e = n * S / 2, 20 * S, 11 * S
    for xa, ya, xb, yb in ((c0 - k, c0 - k, c0 + k, c0 + k), (c0 + k, c0 - k, c0 - k, c0 + k)):
        d.line((xa, ya, xb, yb), fill=255, width=e)
        for px, py in ((xa, ya), (xb, yb)): d.ellipse((px - e / 2, py - e / 2, px + e / 2, py + e / 2), fill=255)
    x = x.resize(tam, Image.LANCZOS)
    return np.array(sobre(tam, camada(mk.filter(ImageFilter.GaussianBlur(24)), (255, 64, 78), 0.60), corpo, camada(luz, (255, 255, 255), 0.17),
                          camada(ImageChops.offset(x, 0, 3).filter(ImageFilter.GaussianBlur(3)), (110, 8, 28), 0.65), camada(x, (255, 255, 255))))
def pilula(t):
    """Rótulo pequeno em caixa-alta espaçada, dentro de uma cápsula com fio verde e um ponto."""
    f = fonte('Inter-SemiBold', 34); mk = mascara(t, f, 9); mk = mk.crop(mk.getbbox()); tw, th = mk.size; w, h, m = tw + 118, 76, 40; tam = (w + 2 * m, h + 2 * m)
    ponto = Image.new('L', (tam[0] * 3, tam[1] * 3), 0); ImageDraw.Draw(ponto).ellipse(((m + 40 - 8) * 3, (m + h / 2 - 8) * 3, (m + 40 + 8) * 3, (m + h / 2 + 8) * 3), fill=255); ponto = ponto.resize(tam, Image.LANCZOS)
    return np.array(sobre(tam, camada(no_quadro(tam, ret_arred(w, h, h // 2), m, m), VERDE, 0.11), camada(no_quadro(tam, ret_arred(w, h, h // 2, 2), m, m), VERDE, 0.60),
                          camada(ponto.filter(ImageFilter.GaussianBlur(7)), VERDE, 1.2), camada(ponto, VERDE),
                          camada(no_quadro(tam, mk, m + 66, m + (h - th) / 2), (206, 246, 224))))
_fv = {}
def fundo_vivo(k):
    """Fundo das cenas de texto: quase preto, com um verde fundo atrás do título, grade fina, três planos de pontos de luz desfocados
    que sobem em velocidades diferentes (é o que dá profundidade), uma faixa de luz que atravessa devagar, vinheta e grão
    (o grão evita as faixas que o degradê escuro ganha na compressão). k = quadros desde o começo da cena."""
    if not _fv:
        rng = np.random.default_rng(7)
        luz = np.exp(-(((xx - 540) / 600) ** 2 + ((yy - 500) / 600) ** 2)); luz2 = np.exp(-(((xx - 830) / 520) ** 2 + ((yy - 1580) / 520) ** 2))
        base = np.array([5, 7, 3], np.float32) + np.array([20, 35, 5], np.float32) * luz[..., None] + np.array([13, 12, 1], np.float32) * luz2[..., None]   # BGR
        grade = (((xx % 120) < 1.5) | ((yy % 120) < 1.5)).astype(np.float32) * np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 900) / 900) ** 2))
        _fv['base'] = base + grade[..., None] * np.array([13, 19, 8], np.float32)
        _fv['vinh'] = np.clip(1.06 - 0.82 * (((xx - 540) / 860) ** 2 + ((yy - 900) / 1500) ** 2), 0.20, 1.0)[..., None]
        _fv['planos'] = []
        for n, r0, r1, blur, alfa, vel in ((70, 2, 5, 1.5, 0.50, 9), (24, 7, 15, 7, 0.26, 21), (8, 36, 84, 32, 0.13, 44)):      # longe, meio, perto
            im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); mg = r1 + 3 * blur + 44                            # ninguém encosta na borda: o plano dá a volta
            for _ in range(n):
                x, y, r = rng.uniform(mg, W - mg), rng.uniform(mg, H - mg), rng.uniform(r0, r1); d.ellipse((x - r, y - r, x + r, y + r), fill=int(rng.uniform(110, 255)))
            _fv['planos'].append((np.array(im.filter(ImageFilter.GaussianBlur(blur)), np.float32) * alfa / 255, vel))
        _fv['diag'] = xx * 0.8 + yy * 0.6
        _fv['grao'] = [rng.normal(0, 1.8, (H, W, 1)).astype(np.float32) for _ in range(5)]
    luzes = np.exp(-((_fv['diag'] - (150 + k * 11.5)) / 270) ** 2) * 0.055
    for i, (pl, vel) in enumerate(_fv['planos']):
        luzes += np.roll(np.roll(pl, -int(vel * k / 24.0), axis=0), int(9 * (i + 1) * np.sin(k / 55.0 + i)), axis=1)
    img = (_fv['base'] + luzes[..., None] * np.array([150, 236, 112], np.float32)) * _fv['vinh'] + _fv['grao'][k % 5]
    return np.clip(img, 0, 255).astype(np.uint8)
_lp, _cp = {}, {}
def cena_lista(f, c):
    l0, l1, itens = c; k = f - Qf(l0)
    if not _lp:
        _lp['pil'] = pilula('REGRAS CLARAS'); _lp['tit'] = titulo_pro('NÃO FAZER', fonte_que_cabe('InterDisplay-Black', 'NÃO FAZER', 870, 2, 200), 2); _lp['selo'] = selo_x()
        fio = np.zeros((4, 640, 4), np.uint8); fio[..., :3] = VERDE; fio[..., 3] = (np.sin(np.pi * np.linspace(0, 1, 640)) ** 0.7 * 230)[None, :]; _lp['fio'] = fio
        cards = []
        for t, w, cont in itens:
            if cont: cards[-1]['linhas'].append((t, w))
            else: cards.append({'linhas': [(t, w)]})
        y = 752
        for i, cd in enumerate(cards):
            cd['h'] = 176 + 76 * (len(cd['linhas']) - 1); cd['cy'] = y + cd['h'] / 2; y += cd['h'] + 30
            cd['vidro'] = cartao_vidro(900, cd['h']); cd['aro'] = aro(900, cd['h']); cd['num'] = texto_pro(f'{i + 1:02d}', fonte('Inter-SemiBold', 30), (150, 236, 190), 4, 0, 20, 0.6)
            cd['tx'] = [texto_pro(t, fonte('Inter-SemiBold', 65), (245, 249, 247) if j == 0 else (206, 228, 216)) for j, (t, w) in enumerate(cd['linhas'])]
        _lp['cards'] = cards
    out = fundo_vivo(k); cards = _lp['cards']; ent = [Q(cd['linhas'][0][1], -42) for cd in cards]
    x = ease((k + 1) / 7); cola(out, _lp['pil'], W / 2, 362 + 24 * (1 - x), x)
    x = ease(k / 8); cola(out, _lp['tit'], W / 2, 510 + 34 * (1 - x), x, 1 + 0.06 * (1 - x))
    x = ease((k - 4) / 14)
    if x > 0.02: cola(out, cv2.resize(_lp['fio'], (max(8, int(640 * x)), 4), interpolation=cv2.INTER_LINEAR), W / 2, 640, 1.0)
    for i, cd in enumerate(cards):
        fa = ent[i]
        if f < fa: continue
        x = ease((f - fa + 1) / 7); cy = cd['cy'] + 46 * (1 - x); esc = 0.965 + 0.035 * x
        passou = ease((f - ent[i + 1]) / 10) if i + 1 < len(cards) and f >= ent[i + 1] else 0.0      # o item seguinte entrou: este recua um pouco
        cola(out, cd['vidro'], W / 2, cy, x * (1 - 0.25 * passou), esc); cola(out, cd['aro'], W / 2, cy, x * (1 - passou) * 0.85, esc)
        xs = float(np.clip((f - fa) / 5.0, 0, 1)); cola(out, _lp['selo'], 90 + 98, cy, xs * (1 - 0.30 * passou), 1 + 0.30 * (1 - xs) ** 2)
        n = len(cd['linhas']); abre = ease((f - Q(cd['linhas'][-1][1], -42) + 1) / 7) if n > 1 else 1.0     # a 2ª linha entrou: a 1ª sobe para dar lugar
        for j, (t, w) in enumerate(cd['linhas']):
            fl = Q(w, -42) if j else fa
            if f < fl: continue
            xl = ease((f - fl + 1) / 7); tx = cd['tx'][j]
            cola(out, tx, 266 - 40 + tx.shape[1] / 2, cy + (j - (n - 1) / 2) * 78 * abre + 2 + 18 * (1 - xl) * (1 if j else 0), x * xl * (1 - 0.32 * passou))
        cola(out, cd['num'], 938, cy - cd['h'] / 2 + 44, x * (1 - 0.4 * passou))
    return out
def cena_cartao(f, c):
    k = f - Qf(c[0]); out = fundo_vivo(k)
    if c not in _cp: _cp[c] = (titulo_pro(c[2], fonte_que_cabe('InterDisplay-Black', c[2], 900, 2, 170), 2), texto_pro(c[3], fonte('Inter-Medium', 84), (236, 244, 240), 0, 10, 50))
    tit, sub = _cp[c]; x = ease((k + 1) / 6); cola(out, tit, W / 2, 890 + 30 * (1 - x), x, 1 + 0.06 * (1 - x)); fa = Q(c[4], -42)
    if f >= fa: x = ease((f - fa + 1) / 6); cola(out, sub, W / 2, 1052 + 20 * (1 - x), x)
    return out

def quadro(f, rosto):
    tipo, c = cena(f)
    if tipo == 'rosto' or (tipo == 'obj' and not tem_clipe(c)): rosto = grada(rosto, f)
    if tipo == 'obj':
        a0, a1, nome, ss, linhas = c; f0, f1 = Qf(a0), Qf(a1); p = (f - f0) / max(1, f1 - f0 - 1)
        if tem_clipe(c):
            q = clipe_obj(c); x = float(np.clip((f - f0 + 1) / 5.0, 0, 1))
            out = zoom_centro(q[min(len(q) - 1, f - f0)], 1.0 + 0.07 * (1 - x) ** 2 + 0.03 * p).astype(np.float32) * ESC_TOPO   # entra com um pequeno salto e segue aproximando
        else: out = aproxima(rosto, escala_rosto(f), f).astype(np.float32) * VINH * ESC_TOPO                                    # sem clipe: rosto com os títulos
        if any(l[3] > 1200 for l in linhas): out = out * ESC_BASE
        out = out.astype(np.uint8)
        for t, tam, corT, y, w in linhas:
            if f >= Q(w, -42):
                a, e = pop(f, Q(w, -42), 4); tx = texto(t, tam, corT, 12 if tam > 100 else 8, 2 if tam > 100 else 0); cola(out, tx, W / 2, y, a, e * cabe(tx))
        return out
    if tipo == 'lista': return cena_lista(f, c)
    if tipo == 'cartao': return cena_cartao(f, c)
    if tipo == 'broll':
        out = (broll(f, c) * VINH).astype(np.uint8); legenda(out, f, 1250); return out
    out = (aproxima(rosto, escala_rosto(f), f) * VINH).astype(np.uint8)
    for w, (peq, gra, ate) in CHAVE.items():
        if Qf(w) <= f < Qf(ate) and cena(Qf(w))[0] == 'rosto':
            a, e = pop(f, Qf(w), 4)
            if peq: cola(out, texto(peq, 60 if len(peq) > 20 else 64, BRANCO, 7, 2), W / 2, 1180, a)
            tam = 210 if len(gra) <= 6 else 170 if len(gra) <= 9 else 130
            tx = texto(gra, tam, VERDE, 12, 4); cola(out, tx, W / 2, 1330, a, e * cabe(tx)); return out
    legenda(out, f); return out

# ---------- som: voz limpa + efeitos gerados aqui + trilha original gerada no Higgsfield (os clipes de apoio entram sem áudio) ----------
def som(saida):
    sr = 48000; voz = saida + '.voz.wav'; tri = saida + '.tri.wav'; dur = NQ * QMS / 1000
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(E, '02-corte', 'audio-corte.wav'), '-af',
                    'highpass=f=80,afftdn=nr=10:nf=-38:tn=1,loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', str(sr), '-ac', '2', voz], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(E, '07-som', 'trilha-original.mp3'), '-af',
                    f'loudnorm=I=-33:TP=-6:LRA=9,afade=t=in:st=0:d=0.6,afade=t=out:st={dur - 1.8:.2f}:d=1.8', '-t', f'{dur:.3f}', '-ar', str(sr), '-ac', '2', tri], check=True)
    def le(p):
        w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768; w.close(); return a
    x = le(voz); n = int(dur * sr); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]; m = le(tri); x[:len(m)] += m[:n]
    rng = np.random.default_rng(1)
    def passagem(d=0.22):
        k = int(sr * d); r = rng.normal(0, 1, k); y = np.convolve(r, np.ones(24) / 24, mode='same') * np.sin(np.pi * np.linspace(0, 1, k)) ** 2; return y / np.abs(y).max()
    def estalo(d=0.09):
        k = np.arange(int(sr * d)) / sr; return np.sin(2 * np.pi * (150 - 600 * k) * k) * np.exp(-k * 45)
    def poe(y, f, g):
        i = int(f * QMS / 1000 * sr); j = min(len(x), i + len(y))
        if 0 <= i < len(x): x[i:j] += (y[:j - i] * g)[:, None]
    trocas = sorted({Qf(o[0]) for o in OBJ if tem_clipe(o)} | {Qf(o[1]) for o in OBJ if tem_clipe(o)} | {Qf(l[0]) for l in LISTA} | {Qf(l[1]) for l in LISTA} | {Qf(c[0]) for c in CARTAO} | {Qf(c[1]) for c in CARTAO} | {Qf(b[0]) for b in BROLL} | {Qf(b[1]) for b in BROLL})
    for f in trocas:
        if 0 < f < NQ: poe(passagem(), f - 2, 0.05)
    for w in CHAVE: poe(estalo(), Qf(w), 0.14)
    for l in LISTA:
        for it in l[2]:
            if not it[2]: poe(estalo(), Q(it[1], -42), 0.12)
    for o in OBJ:
        for l in o[4]:
            if l[1] > 100: poe(estalo(), Q(l[4], -42), 0.12)
    ab = np.abs(x); x = np.where(ab > 0.7, np.sign(x) * (0.7 + 0.15 * np.tanh((ab - 0.7) / 0.3)), x)   # limitador suave: nenhum pico passa de -1,4 dBFS
    o = wave.open(saida, 'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes((x * 32767).astype(np.int16).tobytes()); o.close()
    os.remove(voz); os.remove(tri); return len(trocas)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--folha'); ap.add_argument('--saida', default=os.path.join(E, '06-render', 'corte-01.mp4')); a = ap.parse_args()
    alvo = None
    if a.folha:
        marcos = [Qf(o[0]) + int(0.8 * (Qf(o[1]) - Qf(o[0]))) for o in OBJ] + [Qf(w) + 8 for w in CHAVE] + [Qf(c[0]) + 14 for c in CARTAO] + [Qf(l[1]) - 12 for l in LISTA] + [Qf(b[0]) + 20 for b in BROLL] + [0, 20, 133, 139, 453, 459, 700, 1027, 1033, 2554, 2560, NQ - 1]
        alvo = sorted(set(min(NQ - 1, m) for m in marcos))
    ent = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(E, '02-corte', 'clipe-limpo.mp4'), '-an', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    os.makedirs(os.path.dirname(a.saida), exist_ok=True)
    sai = None if a.folha else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', f'{FPS_N}/{FPS_D}', '-i', '-',
                                                 '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-pix_fmt', 'yuv420p', a.saida + '.v.mp4'], stdin=subprocess.PIPE)
    tiras = []; feitos = 0
    for f in range(NQ):
        buf = ent.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if alvo is not None and f not in alvo: continue
        out = quadro(f, np.frombuffer(buf, np.uint8).reshape(H, W, 3)); feitos += 1
        if sai:
            sai.stdin.write(out.tobytes())
            if f % 480 == 0: print('quadro', f, '/', NQ, flush=True)
        else: t = cv2.resize(out, (216, 384)); cv2.putText(t, f'{f * QMS / 1000:.1f}s', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2); tiras.append(t)
    ent.kill()
    if sai:
        sai.stdin.close(); sai.wait(); nt = som(a.saida + '.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.saida + '.v.mp4', '-i', a.saida + '.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', a.saida], check=True)
        os.remove(a.saida + '.v.mp4'); os.remove(a.saida + '.wav'); print('render ok', a.saida, feitos, 'quadros ·', len(PUNCH), 'aproximações ·', nt, 'trocas de cena')
    else:
        cols = 11; linhas = [np.hstack(tiras[i:i + cols] + [np.zeros_like(tiras[0])] * (cols - len(tiras[i:i + cols]))) for i in range(0, len(tiras), cols)]
        cv2.imwrite(a.folha, np.vstack(linhas)); print('folha ok', len(tiras), '·', len(PUNCH), 'aproximações')
if __name__ == '__main__': main()
