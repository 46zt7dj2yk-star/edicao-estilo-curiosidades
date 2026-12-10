#!/usr/bin/env python3
"""GX010970 (central multibanco com IA) no estilo novo: aproximações que seguem rosto e mãos, legenda sans, palavra-chave grande,
imagem escura "profissional", voz limpa, efeitos e trilha. As cenas de apoio são um MURAL DE INVESTIGAÇÃO (pedido do apresentador
em 09/12/2026): fotos presas num quadro de cortiça, barbante, carimbos e bilhetes, com a câmera indo de pista em pista. O motor
do mural está em mural.py e o que vai nele, em mural_plano.py; os clipes de vídeo e as listas em tela cheia ficaram sem uso.

Parte do render_novo.py do vídeo 3. O que muda por causa deste bruto (uma gravação só, 37 trechos, 17 tomadas):
  - a fonte é o corte em resolução cheia (02-corte/clipe-limpo-hd.mp4, 1520x2704), porque ele aparece longe da câmera;
  - o rosto fica do mesmo tamanho no vídeo inteiro: a escala de cada tomada parte da altura do rosto medida nela (rastro.json);
  - toda troca de cena ou de aproximação que cai até 8 quadros depois de uma emenda gruda no quadro da emenda, e nada faz
    transição suave por cima de um corte;
  - o tratamento de cor entra depois da aproximação, com o foco de luz centrado no rosto já na tela final;
  - a cena de lista aceita rótulo, título e selo por item; título de cena de apoio pode ter palavra de saída.
Uso: python3 05-cenas-r2/render_novo.py [--folha saida.jpg] [--saida arquivo.mp4]"""
import os, sys, json, subprocess, argparse, wave, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

E = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
FPS_N, FPS_D = 24000, 1001
QMS = 1000.0 * FPS_D / FPS_N
SANS = '/root/.claude/skills/edicao-estilo-curiosidades/motor/fontes/Inter-Bold.ttf'
if not os.path.exists(SANS):
    SANS = subprocess.run(['find', '/root/.claude/skills/edicao-estilo-curiosidades', '-name', 'Inter-Bold.ttf'], capture_output=True, text=True).stdout.split('\n')[0]
BRANCO, VERDE, VERMELHO = (255, 255, 255), (61, 220, 132), (255, 92, 92)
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
ORIG = os.path.join(E, '05-imagens', 'originais')
_R = json.load(open(os.path.join(E, '02-corte', 'rastro.json')))
RASTRO, ROSTO, ALTURA = np.array(_R['alvo'], np.float32), np.array(_R['rosto'], np.float32), np.array(_R['altura'], np.float32)
EMS, TROCAS = sorted(_R['emendas']), sorted(_R['trocas_de_tomada']); EMSET = set(EMS)
FONTE = os.path.join(E, '02-corte', 'clipe-limpo-hd.mp4')
if not os.path.exists(FONTE): FONTE = os.path.join(E, '02-corte', 'clipe-limpo.mp4')
SW, SH = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', FONTE], capture_output=True, text=True).stdout.strip().split(','))
KS = W / SW                                                                         # px da tela final por px da fonte, sem aproximação

# ---------- roteiro (índices de palavra da legenda) ----------
# cenas de apoio em vídeo: (1ª palavra, palavra seguinte ao fim, clipe, início dentro do clipe em s,
#                           [(texto, tamanho, cor, y, palavra em que entra[, palavra em que sai])])
# se o clipe ainda não existe em 05-imagens/originais, a cena fica no rosto com os mesmos títulos
OBJ = []                                                                           # (os sete clipes pedidos em 04-pedidos-higgsfield.md não foram gerados: o apoio virou o mural)
CARTAO = []                                                                        # (1ª palavra, palavra seguinte ao fim, linha verde, linha branca, palavra em que a branca entra)
# lista em tela cheia: (1ª palavra, palavra seguinte ao fim, rótulo, título, [(texto, palavra em que entra, continuação da linha anterior?, selo)])
LISTA = []
# palavra-chave grande sobre o rosto: palavra em que entra → (linha pequena, palavra grande, palavra em que sai[, cor])
CHAVE = {0: ('VÊ SE ISSO JÁ ACONTECEU', 'COM VOCÊ', 7), 20: ('A GENTE COMEÇAVA', 'TUDO DE NOVO', 26),
         53: ('PEGAVA TODO O', 'DOCUMENTO', 57), 57: ('ENVIAVA PRO', 'BANCO', 61), 61: ('ESPERAVA UMA', 'RESPOSTA', 64), 68: ('CASO VIESSE UM', 'NÃO', 72, VERMELHO),
         91: ('MONTANDO UMA INTELIGÊNCIA', 'ARTIFICIAL', 95), 102: ('O PEDIDO É ORGANIZADO', 'UMA SÓ VEZ', 108), 123: ('TUDO ISSO', 'AO MESMO TEMPO', 128),
         129: ('CADA RESPOSTA É ACOMPANHADA', 'ATÉ O FIM', 136), 136: ('PRIMEIRO', 'ANTES DE TUDO', 140), 152: ('COMO O VENDEDOR TEM QUE', 'SE COMPORTAR', 159),
         165: ('BUSCAR INFORMAÇÕES E', 'DOCUMENTOS', 170), 175: ('', 'DURANTE', 176), 209: ('QUEM APROVA É', 'O BANCO', 215), 215: ('NÓS CUIDAMOS DO', 'CLIENTE', 219),
         219: ('A IA CUIDA DO', 'PROCESSO', 225), 227: ('AINDA ESTAMOS NUM', 'PILOTO', 230), 235: ('', 'FAZ SENTIDO?', 237)}
tem_clipe = lambda o: os.path.exists(os.path.join(ORIG, o[2]))
def gruda(f):
    """Se há uma emenda até 8 quadros antes de f, devolve o quadro da emenda: a troca de cena/aproximação cai junto com o corte."""
    k = bisect.bisect_right(EMS, f) - 1
    return EMS[k] if k >= 0 and f - EMS[k] <= 8 else f
def Qf(i): return NQ if i >= NW else gruda(Q(i, -42))
import mural_plano
MURAL = [(a, NW if b is None else b) for a, b in mural_plano.TOMADAS]                 # trechos (em palavras) em que a tela é o mural
MUR = mural_plano.monta(Q, Qf, NW, NQ)
def cena(f):
    if MUR.ativo(f): return 'mural', None
    for o in OBJ:
        if Qf(o[0]) <= f < Qf(o[1]): return 'obj', o
    for c in CARTAO:
        if Qf(c[0]) <= f < Qf(c[1]): return 'cartao', c
    for l in LISTA:
        if Qf(l[0]) <= f < Qf(l[1]): return 'lista', l
    return 'rosto', None
# ---------- câmera ----------
# tamanho: a escala de cada tomada leva o rosto para ALT_REF px de altura (medido por tomada); por cima dela, um salto de aproximação
# no começo de cada frase, depois de pausa, em cada palavra-chave e em toda troca de tomada, alternando o tamanho.
ALT_REF, BASE_MAX, S_MAX = 345.0, 1.72, 2.05
def base(f): return float(np.clip(ALT_REF / ALTURA[min(f, NQ - 1)], 1.0, BASE_MAX))
PRIM_TROCA = {next((i for i in range(NW) if Q(i) >= t - 1), NW - 1) for t in TROCAS}
FIM_CENA = {o[1] for o in OBJ} | {c[1] for c in CARTAO} | {l[1] for l in LISTA} | {b for a, b in MURAL}
PUNCH, niveis, k = [(0, 1.10)], [1.22, 1.10, 1.26, 1.14, 1.20, 1.08], 0
for i in range(1, NW):
    ini = ws[i - 1]['palavra'][-1] in ',.?!' or wt(i) - ws[i - 1]['fim_ms'] > 320 or i in CHAVE or i in FIM_CENA
    if i in PRIM_TROCA or (ini and Q(i) - Q(PUNCH[-1][0]) >= 20):
        PUNCH.append((i, 1.28 if i in CHAVE else niveis[k % len(niveis)])); k += 1
PUNCH_Q = [(Qf(i), s) for i, s in PUNCH]
def punch(f):
    alvo, ant, f_ini = PUNCH_Q[0][1], PUNCH_Q[0][1], 0
    for fi, s in PUNCH_Q:
        if f >= fi: ant, alvo, f_ini = alvo, s, fi
    if f_ini == 0 or f_ini in EMSET: return alvo                                    # mudou junto com um corte: troca seca
    x = float(np.clip((f - f_ini + 1) / 3.0, 0, 1)); x = 1 - (1 - x) ** 2
    return ant + (alvo - ant) * x
def escala_rosto(f): return min(S_MAX, base(f) * punch(f))
def aproxima(im, s, f):
    """Recorta a fonte em volta do alvo (entre rosto e mãos) e devolve o quadro 1080x1920 e onde o rosto ficou nele."""
    i = min(f, len(RASTRO) - 1); cx, cy = RASTRO[i]; cy += 180.0 / s               # o alvo fica 180 px acima do meio da tela: rosto no terço de cima
    cx = float(np.clip(cx, W / (2 * s), W - W / (2 * s))); cy = float(np.clip(cy, H / (2 * s), H - H / (2 * s)))
    g = s * KS; M = np.float32([[g, 0, W / 2 - g * cx / KS], [0, g, H / 2 - g * cy / KS]])
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if g > 1.02 else cv2.INTER_LINEAR)
    rx, ry = ROSTO[i]; return out, (W / 2 + s * (rx - cx), H / 2 + s * (ry - cy))
def blocos():
    out, cur = [], []
    for i in range(NW):
        cur.append(i); t = ' '.join(ws[j]['palavra'] for j in cur)
        fim = ws[i]['palavra'][-1] in ',.?!' or i == NW - 1
        pausa = i + 1 < NW and wt(i + 1) - ws[i]['fim_ms'] > 250
        prox = len(t) + 1 + len(ws[i + 1]['palavra']) if i + 1 < NW else 99
        if fim or pausa or len(cur) == 2 or prox > 14: out.append((cur[0], cur[-1], t)); cur = []
    return out
BL = blocos()
SEM_LEG = [(o[0], o[1]) for o in OBJ] + [(c[0], c[1]) for c in CARTAO] + [(l[0], l[1]) for l in LISTA] + [(w, v[2]) for w, v in CHAVE.items()]
def legenda(dst, f, cy=1290):
    t = f * QMS
    for k2, (i0, i1, txt) in enumerate(BL):
        if any(a <= i0 < b for a, b in SEM_LEG): continue
        ini = wt(i0) - 20; fim = min(wt(BL[k2 + 1][0]) - 20 if k2 + 1 < len(BL) else 1e9, ws[i1]['fim_ms'] + 450)
        if ini <= t < fim:
            a, e = pop(f, int(round(ini / QMS)), 3); cola(dst, texto(txt.strip(',.'), 70, BRANCO, 7), W / 2, cy, a, 1.0 + (e - 1) * 0.5); return
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VINH = np.clip(1.08 - 0.5 * (((xx - 540) / 900) ** 2 + ((yy - 960) / 1500) ** 2), 0.55, 1.0)[..., None]
ESC_TOPO = (1 - 0.58 * np.clip((640 - yy) / 640, 0, 1))[..., None]                       # escurece o alto do quadro para o título ler bem
ESC_BASE = (1 - 0.55 * np.clip((yy - 1330) / 560, 0, 1))[..., None]                     # idem embaixo, quando a cena tem linha de texto lá
# ---------- tratamento de cor do rosto: "escuro profissional" (pedido do apresentador em 08/12/2026) ----------
# pretos fundos, meios-tons mais baixos, altas seguradas, um pouco menos de cor e um foco de luz que acompanha o rosto: o fundo cai
# e o rosto continua fácil de ver. Os clipes gerados e as cenas de texto já são escuros e não passam por aqui.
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
    foco = piso + (1 - piso) * np.exp(-((gx / 640) ** 2 + (gy / 920) ** 2) ** 1.1)
    FOCO = np.repeat((foco * 255).astype(np.uint8)[..., None], 3, -1)
prepara_cor(int(os.environ.get('COR', '2')))
def grada(im, rosto_xy):
    if LUT_COR is None: return im
    cx = int(np.clip(rosto_xy[0], 0, W)); cy = int(np.clip(rosto_xy[1] + 200, 0, H))     # centro do foco: entre o rosto e o peito
    im = cv2.LUT(im, LUT_COR); cinza = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    im = cv2.addWeighted(im, 1 - DESSAT, cinza, DESSAT, 0)
    return cv2.multiply(im, FOCO[H - cy:2 * H - cy, W - cx:2 * W - cx], scale=1 / 255)
def rosto_tratado(src, f):
    out, rxy = aproxima(src, escala_rosto(f), f); return grada(out, rxy)
_cl = {}
def clipe_obj(c):
    """Quadros 1080x1920 do clipe da cena, a partir de `ss`. Roda na velocidade natural; só desacelera (com mescla de quadros)
    se a cena durar mais do que o que sobra do clipe."""
    a0, a1, nome, ss, _ = c; chave = (nome, ss, a0)
    if chave not in _cl:
        _cl.clear(); n = Qf(a1) - Qf(a0); cam = os.path.join(ORIG, nome)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', cam], capture_output=True, text=True).stdout) - ss - 0.05
        k = (n * QMS / 1000.0) / dur
        vf = (f"setpts={k:.5f}*(PTS-STARTPTS),minterpolate=fps={FPS_N}/{FPS_D}:mi_mode=blend," if k > 1.02 else f"fps={FPS_N}/{FPS_D},") + f"scale={W}:{H}:flags=lanczos"
        pr = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', cam, '-an', '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
        a = np.frombuffer(pr.stdout, np.uint8); m = len(a) // (W * H * 3); _cl[chave] = a[:m * W * H * 3].reshape(m, H, W, 3)
    return _cl[chave]
def zoom_centro(im, s):
    if s <= 1.001: return im
    return cv2.warpAffine(im, np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]]), (W, H), flags=cv2.INTER_LINEAR)
def cabe(rgba, larg=960):
    """Fator para o texto caber na largura útil da tela."""
    return min(1.0, larg / max(1, rgba.shape[1] - 120))

# ---------- cenas de texto em tela cheia (desenho aprovado no vídeo 3: fundo quase preto com três planos de pontos de luz
# desfocados, título com degradê e brilho, itens em cartões de vidro com sombra) ----------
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
SELOS = {'x': ((255, 110, 100), (202, 40, 68), (255, 64, 78), (110, 8, 28)), 'ok': ((120, 240, 170), (24, 150, 92), (61, 220, 132), (6, 70, 40)),
         '?': ((255, 208, 110), (214, 138, 30), (255, 180, 60), (110, 60, 4)), 'n': ((112, 232, 164), (22, 128, 82), (61, 220, 132), (6, 62, 36))}
_sl = {}
def selo(tipo, s=104, m=54):
    """Selo quadrado de canto redondo com degradê, brilho em volta e reflexo em cima. tipo: 'x' (vermelho), 'ok' (verde, visto),
    '?' (âmbar) ou um número ('1', '2', …: verde)."""
    if tipo in _sl: return _sl[tipo]
    topo, baixo, brilho, sombra = SELOS.get(tipo, SELOS['n'])
    n = s + 2 * m; tam = (n, n); mk = no_quadro(tam, ret_arred(s, s, 30), m, m)
    gy = np.clip((np.arange(n, dtype=np.float32) - m) / s, 0, 1)[:, None, None]
    cor = (np.array(topo, np.float32) * (1 - gy) + np.array(baixo, np.float32) * gy) * np.ones((1, n, 1), np.float32)
    corpo = Image.fromarray(np.dstack([cor.astype(np.uint8), np.array(mk)]), 'RGBA')
    luz = ImageChops.multiply(no_quadro(tam, ret_arred(s - 10, s // 2, 24), m + 5, m + 5), mk).filter(ImageFilter.GaussianBlur(2))
    S = 3; x = Image.new('L', (n * S, n * S), 0); d = ImageDraw.Draw(x); c0, k, e = n * S / 2, 20 * S, 11 * S
    def traco(pts):
        d.line(pts, fill=255, width=e, joint='curve')
        for px, py in pts: d.ellipse((px - e / 2, py - e / 2, px + e / 2, py + e / 2), fill=255)
    if tipo == 'x': traco([(c0 - k, c0 - k), (c0 + k, c0 + k)]); traco([(c0 + k, c0 - k), (c0 - k, c0 + k)])
    elif tipo == 'ok': traco([(c0 - 1.15 * k, c0 + 0.05 * k), (c0 - 0.30 * k, c0 + 0.85 * k), (c0 + 1.20 * k, c0 - 0.80 * k)])
    else:
        f = fonte('InterDisplay-Black', 64 * S); bb = d.textbbox((0, 0), tipo, font=f); d.text((c0 - (bb[0] + bb[2]) / 2, c0 - (bb[1] + bb[3]) / 2), tipo, font=f, fill=255)
    x = x.resize(tam, Image.LANCZOS)
    _sl[tipo] = np.array(sobre(tam, camada(mk.filter(ImageFilter.GaussianBlur(24)), brilho, 0.60), corpo, camada(luz, (255, 255, 255), 0.17),
                               camada(ImageChops.offset(x, 0, 3).filter(ImageFilter.GaussianBlur(3)), sombra, 0.65), camada(x, (255, 255, 255))))
    return _sl[tipo]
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
        base_ = np.array([5, 7, 3], np.float32) + np.array([20, 35, 5], np.float32) * luz[..., None] + np.array([13, 12, 1], np.float32) * luz2[..., None]   # BGR
        grade = (((xx % 120) < 1.5) | ((yy % 120) < 1.5)).astype(np.float32) * np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 900) / 900) ** 2))
        _fv['base'] = base_ + grade[..., None] * np.array([13, 19, 8], np.float32)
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
    l0, l1, rotulo, titulo, itens = c; k = f - Qf(l0)
    if l0 not in _lp:
        p = {'pil': pilula(rotulo), 'tit': titulo_pro(titulo, fonte_que_cabe('InterDisplay-Black', titulo, 870, 2, 200), 2)}
        fio = np.zeros((4, 640, 4), np.uint8); fio[..., :3] = VERDE; fio[..., 3] = (np.sin(np.pi * np.linspace(0, 1, 640)) ** 0.7 * 230)[None, :]; p['fio'] = fio
        cards = []
        for t, w, cont, sl in itens:
            if cont: cards[-1]['linhas'].append((t, w))
            else: cards.append({'linhas': [(t, w)], 'selo': selo(sl)})
        y = 752
        for i, cd in enumerate(cards):
            cd['h'] = 176 + 76 * (len(cd['linhas']) - 1); cd['cy'] = y + cd['h'] / 2; y += cd['h'] + 30
            cd['vidro'] = cartao_vidro(900, cd['h']); cd['aro'] = aro(900, cd['h']); cd['num'] = texto_pro(f'{i + 1:02d}', fonte('Inter-SemiBold', 30), (150, 236, 190), 4, 0, 20, 0.6)
            cd['tx'] = [texto_pro(t, fonte('Inter-SemiBold', 65), (245, 249, 247) if j == 0 else (206, 228, 216)) for j, (t, w) in enumerate(cd['linhas'])]
        p['cards'] = cards; _lp[l0] = p
    p = _lp[l0]; out = fundo_vivo(k); cards = p['cards']; ent = [Q(cd['linhas'][0][1], -42) for cd in cards]
    x = ease((k + 1) / 7); cola(out, p['pil'], W / 2, 362 + 24 * (1 - x), x)
    x = ease(k / 8); cola(out, p['tit'], W / 2, 510 + 34 * (1 - x), x, 1 + 0.06 * (1 - x))
    x = ease((k - 4) / 14)
    if x > 0.02: cola(out, cv2.resize(p['fio'], (max(8, int(640 * x)), 4), interpolation=cv2.INTER_LINEAR), W / 2, 640, 1.0)
    for i, cd in enumerate(cards):
        fa = ent[i]
        if f < fa: continue
        x = ease((f - fa + 1) / 7); cy = cd['cy'] + 46 * (1 - x); esc = 0.965 + 0.035 * x
        passou = ease((f - ent[i + 1]) / 10) if i + 1 < len(cards) and f >= ent[i + 1] else 0.0      # o item seguinte entrou: este recua um pouco
        cola(out, cd['vidro'], W / 2, cy, x * (1 - 0.25 * passou), esc); cola(out, cd['aro'], W / 2, cy, x * (1 - passou) * 0.85, esc)
        xs = float(np.clip((f - fa) / 5.0, 0, 1)); cola(out, cd['selo'], 90 + 98, cy, xs * (1 - 0.30 * passou), 1 + 0.30 * (1 - xs) ** 2)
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

def quadro(f, src):
    tipo, c = cena(f)
    if tipo == 'obj':
        a0, a1, nome, ss, linhas = c; f0, f1 = Qf(a0), Qf(a1); p = (f - f0) / max(1, f1 - f0 - 1)
        if tem_clipe(c):
            q = clipe_obj(c); x = float(np.clip((f - f0 + 1) / 5.0, 0, 1))
            out = zoom_centro(q[min(len(q) - 1, f - f0)], 1.0 + 0.07 * (1 - x) ** 2 + 0.03 * p).astype(np.float32) * ESC_TOPO   # entra com um pequeno salto e segue aproximando
        else: out = rosto_tratado(src, f).astype(np.float32) * VINH * ESC_TOPO                                                 # sem clipe: rosto com os títulos
        if any(l[3] > 1200 for l in linhas): out = out * ESC_BASE
        out = out.astype(np.uint8)
        for l in linhas:
            t, tam, corT, y, w = l[:5]
            if f >= Q(w, -42) and (len(l) < 6 or f < Q(l[5], -42)):
                a, e = pop(f, Q(w, -42), 4); tx = texto(t, tam, corT, 12 if tam > 100 else 8, 2 if tam > 100 else 0); cola(out, tx, W / 2, y, a, e * cabe(tx))
        return out
    if tipo == 'mural':
        out = MUR.quadro(f); legenda(out, f, 1560); return out
    if tipo == 'lista': return cena_lista(f, c)
    if tipo == 'cartao': return cena_cartao(f, c)
    out = (rosto_tratado(src, f) * VINH).astype(np.uint8)
    for w, v in CHAVE.items():
        peq, gra, ate = v[:3]; corG = v[3] if len(v) > 3 else VERDE
        if Qf(w) <= f < Qf(ate) and cena(Qf(w))[0] == 'rosto':
            a, e = pop(f, Qf(w), 4)
            if peq: tp = texto(peq, 56 if len(peq) > 20 else 64, BRANCO, 7, 2); cola(out, tp, W / 2, 1215, a, cabe(tp, 900))
            tam = 210 if len(gra) <= 6 else 170 if len(gra) <= 9 else 130
            tx = texto(gra, tam, corG, 12, 4); cola(out, tx, W / 2, 1365 if peq else 1300, a, e * cabe(tx)); return out
    legenda(out, f); return out

# ---------- som: voz limpa + efeitos gerados aqui + trilha original gerada no Higgsfield (os clipes de apoio entram sem áudio) ----------
def som(saida):
    sr = 48000; voz = saida + '.voz.wav'; tri = saida + '.tri.wav'; dur = NQ * QMS / 1000
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(E, '02-corte', 'audio-corte.wav'), '-af',
                    'highpass=f=80,afftdn=nr=12:nf=-34:tn=1,loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', str(sr), '-ac', '2', voz], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-stream_loop', '-1', '-i', os.path.join(E, '07-som', 'trilha-original.mp3'), '-af',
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
    trocas = sorted({Qf(o[0]) for o in OBJ if tem_clipe(o)} | {Qf(o[1]) for o in OBJ if tem_clipe(o)} | {Qf(l[0]) for l in LISTA} | {Qf(l[1]) for l in LISTA} | {Qf(c[0]) for c in CARTAO} | {Qf(c[1]) for c in CARTAO}
                    | {Qf(a) for a, b in MURAL} | {Qf(b) for a, b in MURAL})
    for f in trocas:
        if 0 < f < NQ: poe(passagem(), f - 2, 0.05)
    # sons do mural: alfinete que prende a foto, bilhete colado, carimbo, barbante esticado, marcador riscando e a câmera voando
    def toque(): k = np.arange(int(sr * 0.07)) / sr; return np.sin(2 * np.pi * (260 - 900 * k) * k) * np.exp(-k * 70) + 0.5 * rng.normal(0, 1, len(k)) * np.exp(-k * 260)
    def tapa(): k = np.arange(int(sr * 0.06)) / sr; r = np.convolve(rng.normal(0, 1, len(k)), np.ones(10) / 10, mode='same'); return r / np.abs(r).max() * np.exp(-k * 75)
    def batida(): k = np.arange(int(sr * 0.22)) / sr; return np.sin(2 * np.pi * (95 - 120 * k) * k) * np.exp(-k * 22) + 0.35 * np.convolve(rng.normal(0, 1, len(k)), np.ones(30) / 30, mode='same') * 5 * np.exp(-k * 90)
    def zip_(d): k = np.arange(int(sr * d)) / sr; r = rng.normal(0, 1, len(k)); y = r - np.convolve(r, np.ones(14) / 14, mode='same'); return y / np.abs(y).max() * np.sin(np.pi * k / d) ** 2 * (0.5 + 0.5 * k / d)
    def rabisco(d): k = np.arange(int(sr * d)) / sr; r = rng.normal(0, 1, len(k)); y = np.convolve(r - np.convolve(r, np.ones(8) / 8, mode='same'), np.ones(3) / 3, mode='same'); return y / np.abs(y).max() * (0.55 + 0.45 * np.sin(2 * np.pi * 17 * k)) * np.sin(np.pi * k / d) ** 0.6
    for f, tipo, d in MUR.sons:
        if not (0 <= f < NQ): continue
        if tipo == 'pino': poe(toque(), f + 3, 0.13)
        elif tipo == 'nota': poe(tapa(), f + 2, 0.09)
        elif tipo == 'carimbo': poe(batida(), f, 0.30)
        elif tipo == 'fio': poe(zip_(max(0.18, d * QMS / 1000)), f, 0.035)
        elif tipo == 'risco': poe(rabisco(max(0.16, d * QMS / 1000)), f, 0.035)
        elif tipo == 'voo': poe(passagem(0.34), f, 0.075)
    for w in CHAVE:
        if cena(Qf(w))[0] == 'rosto': poe(estalo(), Qf(w), 0.14)
    for l in LISTA:
        for it in l[4]:
            if not it[2]: poe(estalo(), Q(it[1], -42), 0.12)
    for o in OBJ:
        for l in o[4]:
            if l[1] > 100: poe(estalo(), Q(l[4], -42), 0.12)
    ab = np.abs(x); x = np.where(ab > 0.7, np.sign(x) * (0.7 + 0.15 * np.tanh((ab - 0.7) / 0.3)), x)   # limitador suave: nenhum pico passa de -1,4 dBFS
    o = wave.open(saida, 'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes((x * 32767).astype(np.int16).tobytes()); o.close()
    os.remove(voz); os.remove(tri); return len(trocas)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--folha'); ap.add_argument('--quadros', default=''); ap.add_argument('--saida', default=os.path.join(E, '06-render', 'corte-01.mp4')); a = ap.parse_args()
    alvo = None
    if a.folha:
        if a.quadros: marcos = [int(x) for x in a.quadros.split(',')]
        else:
            marcos = [Qf(o[0]) + int(0.8 * (Qf(o[1]) - Qf(o[0]))) for o in OBJ] + [Qf(w) + 8 for w in CHAVE] + [Qf(c[0]) + 14 for c in CARTAO] + [Qf(l[1]) - 12 for l in LISTA] + [Qf(l[0]) + 12 for l in LISTA]
            marcos += [x for a, b in MURAL for x in (Qf(a) + 4, (Qf(a) + Qf(b)) // 2, Qf(b) - 3)] + [t['ch'][k][0] - 4 for t in MUR.tomadas for k in range(1, len(t['ch']))]
            marcos += [0, 30, NQ - 1] + [t + d for t in TROCAS for d in (-1, 0)] + [Q(i) + 6 for i in (86, 116, 153, 171, 226, 238, 246)]
        alvo = sorted(set(min(NQ - 1, max(0, m)) for m in marcos))
    vf = ['-vf', "select='" + '+'.join(f'eq(n,{m})' for m in alvo) + "'", '-vsync', '0'] if alvo else []
    ent = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', FONTE, '-an'] + vf + ['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=SW * SH * 3 * 2)
    os.makedirs(os.path.dirname(a.saida), exist_ok=True)
    sai = None if a.folha else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', f'{FPS_N}/{FPS_D}', '-i', '-',
                                                 '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-pix_fmt', 'yuv420p', a.saida + '.v.mp4'], stdin=subprocess.PIPE)
    tiras = []; feitos = 0
    for f in (alvo if alvo else range(NQ)):
        buf = ent.stdout.read(SW * SH * 3)
        if len(buf) < SW * SH * 3: break
        out = quadro(f, np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)); feitos += 1
        if sai:
            sai.stdin.write(out.tobytes())
            if f % 480 == 0: print('quadro', f, '/', NQ, flush=True)
        else: t = cv2.resize(out, (216, 384), interpolation=cv2.INTER_AREA); cv2.putText(t, f'{f} {f * QMS / 1000:.1f}s', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2); tiras.append(t)
    ent.kill()
    if sai:
        sai.stdin.close(); sai.wait(); nt = som(a.saida + '.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.saida + '.v.mp4', '-i', a.saida + '.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', a.saida], check=True)
        os.remove(a.saida + '.v.mp4'); os.remove(a.saida + '.wav'); print('render ok', a.saida, feitos, 'quadros ·', len(PUNCH), 'aproximações ·', nt, 'trocas de cena')
    else:
        cols = 12; linhas = [np.hstack(tiras[i:i + cols] + [np.zeros_like(tiras[0])] * (cols - len(tiras[i:i + cols]))) for i in range(0, len(tiras), cols)]
        cv2.imwrite(a.folha, np.vstack(linhas)); print('folha ok', len(tiras), '·', len(PUNCH), 'aproximações')
if __name__ == '__main__': main()
