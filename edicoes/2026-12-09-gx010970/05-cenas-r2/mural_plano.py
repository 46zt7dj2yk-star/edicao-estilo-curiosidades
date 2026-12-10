#!/usr/bin/env python3
"""O mural de investigação do GX010970 (central multibanco com IA): o que vai em cada lugar do quadro, em que palavra entra, e por
onde a câmera passa. O quadro tem 3700 x 8000 px: em cima o problema (barbante vermelho), no meio os bancos e a central, embaixo
os três passos da solução (alfinete e marcador verdes).

Tomadas (índices de palavra da legenda; o resto do vídeo é o rosto):
  M1   7-20   "Quando um banco dizia não para você ou não para o seu cliente"        banco + dois pedidos carimbados NÃO
  M2  29-51   "Quem compra trator, máquina, caminhão ... financiado" + "cada banco"  três fotos → FINANCIADO; três bancos e bilhetes
  M3  72-85   "você repetia tudo isso ... outra instituição. E o cliente esperando"  NÃO no 1º banco, barbante até o 2º; o cliente
  M4  95-101  "junto com uma programação de multibancos"                             a central
  M5 108-122  "e vai para todos os bancos que têm sinergia ..."                      o pedido sai da central para os três bancos
  M6 140-151  "a IA criou um passo a passo com vídeos e cartilhas"                   passo 1 · antes
  M7 176-209  "a IA confere todos os documentos ..." + "toda sexta-feira ..."         passo 2 · durante → passo 3 · toda sexta
  M8 244-fim  "E me responde aí, quanto tempo você já esperou ...?"                  mural inteiro → a pergunta
Fotos (em 05-imagens/mural/, geradas no Higgsfield; sem a foto, entra um retângulo cinza com o nome): banco-a, banco-1, banco-2,
banco-3, trator, maquina, caminhao, cliente, ampulheta, ia, treino, documentos."""
import math
import numpy as np
import mural as mu

TOMADAS = [(7, 20), (29, 51), (72, 85), (95, 101), (108, 122), (140, 151), (176, 209), (244, None)]
VERDE_P, ROSA_P, AMAR_P = (160, 216, 150), (246, 170, 160), (244, 211, 94)             # papéis de bilhete

def gira(dx, dy, rot):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return dx * c - dy * s, dx * s + dy * c

def monta(Q, Qf, NW, NQ):
    """Q(i, d): quadro da palavra i (deslocado d ms). Qf(i): idem, grudado nas emendas (é onde as tomadas começam e acabam)."""
    m = mu.Mural(); q = lambda i, d=0: Q(i, -42) + d
    def peca(spr, x, y, rot, f0, anim='cai', dur=5, som=None): return m.poe(mu.Peca(spr, x, y, rot, f0, anim, dur, som=som))
    def fixo(spr, x, y, rot, f0): return peca(spr, x, y, rot, f0, 'surge', 1, '')              # já está no quadro quando a câmera chega
    def foto(nome, x, y, rot, f0, w=700, h=525, pb=True, pin=mu.P_VERM, parado=False, seed=0, foco=(0.5, 0.5)):
        spr, dy = mu.foto(nome, w, h, pb, pin=pin, seed=seed, foco=foco)
        (fixo(spr, x, y, rot, f0) if parado else peca(spr, x, y, rot, f0))
        gx, gy = gira(0, dy, rot); return (x + gx, y + gy)                                      # onde está o alfinete
    def pino(p, f0, cor=mu.P_VERM, r=16): fixo(mu.pino(cor, r), p[0], p[1], 0, f0); return p
    def fio(p0, p1, f0, dur=9, cor=mu.VERM, barriga=0.07, som=None): m.poe(mu.Traco(mu.curva_fio(p0, p1, barriga), f0, dur, 'fio', cor, 7, som=som))
    def marc(tr, f0, dur=7, cor=mu.VERM, esp=11, som=None): m.poe(mu.Traco(tr, f0, dur, 'marc', cor, esp, som=som))
    def lado(x, y, rot, dx, dy=0): gx, gy = gira(dx, dy, rot); return (x + gx, y + gy)
    campos = ['Cliente:', 'Bem financiado:', 'Valor:', 'Prazo:']

    # ===== M1 · o banco dizia NÃO =====
    a, b = Qf(7), Qf(20)
    fixo(mu.tira('O PROBLEMA', 118, sublinha=mu.VERM, seed=1), 700, 1000, -2, a)
    foto('banco-a', 760, 1560, -3, a, 780, 585, parado=True, seed=1)
    pb = pino(lado(760, 1560, -3, 0, 585 / 2 + 6), a)                                          # alfinete de baixo da foto: dele saem os barbantes
    d1, d2 = (500, 2370, -5), (1040, 2420, 4)
    for k, (x, y, r) in enumerate((d1, d2)): fixo(mu.documento('PEDIDO DE FINANCIAMENTO', campos, seed=2 + k), x, y, r, a)
    fixo(mu.fita('você', seed=1), *lado(*d1, -150, -322), -9, a); fixo(mu.fita('seu cliente', seed=2), *lado(*d2, 130, -326), 7, a)
    fio(pb, lado(*d1, 0, -298), a + 2, 9); fio(pb, lado(*d2, 0, -298), q(13), 8)
    peca(mu.carimbo('NÃO', 200, seed=1), *lado(*d1, 16, 60), -14, q(11), 'carimbo', 4)
    peca(mu.carimbo('NÃO', 200, seed=2), *lado(*d2, 10, 60), 9, q(15), 'carimbo', 4)
    m.tomada(a, b, [(a, 760, 2030, 0.73), (b - 3, 760, 2130, 0.86, b - a - 8)])

    # ===== M2 · trator, máquina, caminhão → financiado; cada banco: regras, documentos, sistemas =====
    a, b = Qf(29), Qf(51); col = [('trator', 2330, 1280, -3, 31, 'TRATOR'), ('maquina', 2400, 1890, 2.5, 32, 'MÁQUINA'), ('caminhao', 2320, 2500, -2, 33, 'CAMINHÃO')]
    fixo(mu.tira('QUEM COMPRA', 104, seed=14), 2360, 820, -2, a)
    cx, cy, cr = 3110, 1890, 3; pc = lado(cx, cy, cr, -300 + 30, -150)                         # cartão "na maioria das vezes é" e o alfinete dele
    for k, (nome, x, y, r, w, rot) in enumerate(col):
        foto(nome, x, y, r, q(w), seed=3 + k); peca(mu.tira(rot, 46, seed=10 + k), *lado(x, y, r, -236, -266), r - 4, q(w) + 3, 'pop', 4, '')
        pino(lado(x, y, r, 350, -40 + 30 * k), q(w) + 4)
    peca(mu.cartao(600, 400, [(300, 74, 'na maioria das vezes é', 38, 'm')], seed=5, pin=None), cx, cy, cr, q(34))
    pino(pc, q(34) + 4)
    for k, (nome, x, y, r, w, rot) in enumerate(col): fio(lado(x, y, r, 350, -40 + 30 * k), pc, q(35) + 3 * k, 8, som='fio' if k == 0 else '')
    peca(mu.escrito('FINANCIADO', 92, mu.VERM), cx + 6, cy + 40, cr - 3, q(39), 'revela', 7)
    marc(mu.risco(lado(cx, cy, cr, -250, 116), lado(cx, cy, cr, 256, 102), 5), q(39) + 7, 5)
    # bancos
    t0 = Qf(40); B = [(1960, 4110, -3), (2040, 4730, 2), (1960, 5350, -2)]; Bp = []
    fixo(mu.tira('CADA BANCO', 112, seed=6), 2180, 3640, -2, t0 - 8)
    fio(pino(lado(cx, cy, cr, -250, 168), t0 - 8), pino((2505, 3626), t0 - 8), t0 - 7, 10, barriga=0.04)       # o barbante leva a câmera das máquinas aos bancos
    for k, ((x, y, r), w) in enumerate(zip(B, (41, 42, 43))): Bp.append(foto(f'banco-{k + 1}', x, y, r, max(t0 + 6, q(w)) + 3 * k, seed=7 + k))
    for (x, y, r, t, w, sd) in ((1380, 4090, -4, 'regras', 45, 1), (1450, 4730, 3, 'documentos', 47, 2), (1370, 5360, -3, 'sistemas', 50, 3)):
        peca(mu.postit(t, 330, seed=sd), x, y, r, q(w), 'pop', 5)
    m.tomada(a, b, [(a, 2450, 1500, 0.86), (q(33) + 6, 2683, 2030, 0.67, q(33) + 2 - a), (t0 + 7, 1880, 4880, 0.66, 13), (q(50), 1880, 4880, 0.69, q(50) - t0 - 9)])

    # ===== M3 · NÃO → tudo de novo em outra instituição; e o cliente esperando =====
    a, b = Qf(72), Qf(85); L = [lado(x, y, r, 356, 0) for x, y, r in B]                        # alfinetes do lado direito de cada banco
    fio(pino(lado(*d2, 0, 300), a), Bp[0], a, 1, barriga=0.03, som='')                          # do pedido negado ao 1º banco (já está lá)
    peca(mu.carimbo('NÃO', 230, seed=3), B[0][0] - 20, B[0][1] + 20, -11, a + 2, 'carimbo', 4)
    pino(L[0], a + 2); pino(L[1], a + 2)
    fio(L[0], L[1], q(73), 14, barriga=0.02)
    peca(mu.postit(['tudo', 'de novo'], 310, seed=4), 2390, 4290, 4, q(74), 'pop', 5)
    marc(mu.elipse_mao(B[1][0], B[1][1], 400, 320, 2), q(78), 11, esp=13)
    peca(mu.tira('outra instituição', 46, seed=7), 1800, 4462, -4, q(79), 'pop', 4)
    t1 = Qf(81); foto('cliente', 620, 4010, -3, t1 - 6, 620, 827, parado=True, seed=11)
    peca(mu.postit('esperando…', 360, seed=5, smax=70), 900, 4490, 5, q(84), 'pop', 5)
    m.tomada(a, b, [(a, 1900, 5020, 0.74), (t1 + 8, 610, 4410, 0.90, 12)])

    # ===== M4 · a central =====
    a, b = Qf(95), Qf(101); hx, hy, hr = 3080, 4330, 2
    fixo(mu.tira('A SOLUÇÃO', 112, sublinha=mu.VERDE_M, seed=8), 3080, 3760, 2, a)
    foto('ia', hx, hy, hr, a + 2, pb=False, pin=mu.P_VERDE, seed=12)
    peca(mu.cartao(640, 250, [(320, 34, 'CENTRAL', 82, 'm'), (320, 128, 'MULTIBANCO', 82, 'm')], seed=9, pin=None), 3080, 4790, -2, q(98))
    marc(mu.risco((2820, 4896), (3340, 4878), 5), q(100), 6, mu.VERDE_M, 12)
    m.tomada(a, b, [(a, 3115, 4420, 0.98)])

    # ===== M5 · o pedido vai para todos os bancos =====
    a, b = Qf(108), Qf(122); px, py, pr = 2740, 4390, -7
    peca(mu.documento('PEDIDO', campos[:3], 300, 400, seed=6, pin=mu.P_VERDE), px, py, pr, a + 2)
    po = lado(px, py, pr, 0, -178)
    for k in range(3): pino((L[k][0] + 4, L[k][1] + 44), q(111), mu.P_VERDE)
    for k in range(3): fio(po, (L[k][0] + 4, L[k][1] + 44), q(111), 13, mu.VERDE_M, 0.05, som='fio' if k == 0 else '')
    for k, (x, y, r) in enumerate(B): marc(mu.visto(x + 150, y - 30, 96), q(116) + 5 * k, 6, mu.VERDE_M, 20)
    m.tomada(a, b, [(a, 3115, 4420, 0.98), (q(113), 2330, 4700, 0.44, q(113) - a - 6)])

    # ===== passos da solução (fileira de baixo) =====
    def cabeca(n, t, x, f0):
        fixo(mu.tira(t, 100, seed=20 + n), x + 110, 6060, -2 + n, f0); fixo(mu.escrito(str(n), 170, mu.VERDE_M), x - 300, 6050, -4, f0)
        m.poe(mu.Traco(mu.elipse_mao(x - 300, 6058, 92, 98, n), f0, 1, 'marc', mu.VERDE_M, 12, som=''))
    # M6 · passo 1 · antes
    a, b = Qf(140), Qf(151); cabeca(1, 'ANTES', 660, a)
    foto('treino', 700, 6540, -2, a + 2, pb=False, pin=mu.P_VERDE, seed=13)
    peca(mu.tira('PASSO A PASSO', 72, sublinha=mu.VERDE_M, seed=11), 760, 6905, -2, q(144))
    peca(mu.postit('vídeos', 300, seed=6), 400, 7130, -5, q(148), 'pop', 5); peca(mu.postit('cartilhas', 300, VERDE_P, seed=7), 880, 7150, 4, q(150), 'pop', 5)
    m.tomada(a, b, [(a, 700, 6860, 0.90)])
    # M7 · passo 2 · durante → passo 3 · toda sexta
    a, b = Qf(176), Qf(209); cabeca(2, 'DURANTE', 1840, a)
    foto('documentos', 1880, 6540, 2, a + 2, pb=False, pin=mu.P_VERDE, seed=14)
    for k, (dx, dy) in enumerate(((-200, -80), (0, 10), (200, -80))): marc(mu.visto(1880 + dx, 6540 + dy, 62), q(179) + 6 * k, 5, mu.VERDE_M, 17)
    peca(mu.carimbo('CONFERIDO', 100, mu.VERDE_M, seed=4), 1890, 6680, -6, q(182), 'carimbo', 4)
    peca(mu.tira('antes de enviar a proposta', 48, seed=12), 1880, 7060, 2, q(185))
    t3 = Qf(188); cabeca(3, 'TODA SEXTA', 3040, t3 - 6)
    peca(calendario(), 3040, 6400, -2, t3 + 4)
    marc(mu.elipse_mao(*lado(3040, 6400, -2, 600 * (4.5 / 7 - 0.5), 34), 66, 124, 5), q(190) + 6, 8, esp=10)
    peca(mu.tira('para a equipe', 56, seed=13), 3040, 6690, 2, q(196))
    for (x, y, r, t, cor, w, sd) in ((2700, 6975, -4, ['o que', 'evoluiu'], VERDE_P, 199, 8), (3040, 7010, 2, ['o que', 'atrasou'], ROSA_P, 203, 9), (3380, 6965, 5, ['por que', 'atrasou?'], AMAR_P, 205, 10)):
        peca(mu.postit(t, 320, cor, seed=sd, smax=76), x, y, r, q(w), 'pop', 5)
    marc(mu.visto(2780, 7120, 40), q(199) + 6, 5, mu.VERDE_M, 13); marc(mu.xis(3140, 7140, 30), q(203) + 6, 5, mu.VERM, 13)
    m.tomada(a, b, [(a, 1880, 6860, 0.90), (t3 + 8, 3040, 6860, 0.90, 13)])

    # ===== M8 · o mural inteiro → a pergunta =====
    a = Qf(244)
    foto('ampulheta', 380, 5000, -4, a, 400, 533, parado=True, seed=15)
    fixo(mu.postit(['quanto tempo', 'você já', 'esperou?'], 560, seed=11, smax=96), 840, 5120, 3, a)
    marc(mu.elipse_mao(828, 5246, 205, 62, 7), q(252) + 4, 9, esp=12)
    m.tomada(a, NQ + 1, [(a, 1850, 3765, 0.292), (q(250), 620, 4920, 0.94, q(250) - q(248) + 4)])
    m.fecha(); return m

def calendario(w=640, h=330, seed=3):
    """Folha de agenda da semana: sete colunas com o nome do dia, batidos à máquina."""
    import cv2
    rgb = mu.papel(w, h, (240, 236, 226), seed); ln = np.zeros((h, w), np.uint8); cw = (w - 40) / 7.0
    cv2.rectangle(ln, (20, 84), (w - 20, h - 24), 255, 3)
    for k in range(1, 7): cv2.line(ln, (int(20 + k * cw), 84), (int(20 + k * cw), h - 24), 255, 2)
    cv2.line(ln, (20, 140), (w - 20, 140), 255, 2)
    itens = [(w / 2, 22, 'SEMANA', mu.fnt(mu.MAQ, 44), 6, 'm')] + [(20 + (k + 0.5) * cw, 96, d, mu.fnt(mu.MAQ, 30), 0, 'm') for k, d in enumerate(('SEG', 'TER', 'QUA', 'QUI', 'SEX', 'SÁB', 'DOM'))]
    rgb = mu._tinta(rgb, ln, (70, 68, 70), 0.6); rgb = mu._tinta(rgb, mu._mk_texto((w, h), itens, 0.45, seed), mu.TINTA, 0.93)
    spr = mu.sombra(np.dstack([rgb[..., ::-1], np.full((h, w), 255, np.uint8)]), 8, 14, 12, 0.58)
    spr, _ = mu.cola_spr(spr, mu.pino(mu.P_VERDE, 16), spr.shape[1] / 2 + w / 2 - 44, spr.shape[0] / 2 - h / 2 + 30); return spr
