#!/usr/bin/env python3
"""Piloto do estilo novo (movimento, legenda e som) num trecho do player_export.
Medido nas 3 referências novas (00-referencias/mede.py): plano mediano de 1,0 a 2,0 s; aproximação no rosto em degrau
(5 a 7 % por salto, em 1 a 3 quadros), sem zoom contínuo; bloco de legenda mediano de 520 a 670 ms; palavra-chave grande em cor.
Tudo aqui é desenho próprio: fonte Inter Bold (OFL), cores e sons gerados neste arquivo.
Uso: python3 piloto.py [--folha saida.jpg]"""
import os, sys, json, subprocess, argparse, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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
W0, W1 = 34, 86                                   # palavras do trecho-piloto
F0, F1 = Q(W0, -90), Q(W1, -42)
ROSTO_C = (640, 620)                              # centro do rosto no quadro (para a aproximação)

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

# ---------- roteiro do piloto ----------
PUNCH = [(34, 1.10), (42, 1.28), (46, 1.12), (49, 1.20), (56, 1.26), (61, 1.16), (67, 1.10), (70, 1.20), (81, 1.28)]   # (palavra, escala do rosto)
CARTAO = (40, 42, 'OPEN', 'SOURCE')                                                # palavra-chave em tela cheia
BROLL = (74, 81)                                                                   # corredor de servidores em tela cheia
CHAVE = {42: ('O QUE É', 'ISSO?', 46), 85: ('POR ISSO A', 'VPS', 86)}              # palavra-chave grande sobre o rosto: (linha pequena, grande, até a palavra)
def escala_rosto(f):
    alvo, ant, f_ini = 1.10, 1.10, F0
    for i, s in PUNCH:
        if f >= Q(i, -42): ant, alvo, f_ini = alvo, s, Q(i, -42)
    k = float(np.clip((f - f_ini + 1) / 3.0, 0, 1)); k = 1 - (1 - k) ** 2          # degrau em 3 quadros, freando
    return ant + (alvo - ant) * k
RASTRO = np.array(json.load(open(os.path.join(E, '02-corte', 'rastro.json')))['alvo'], np.float32)   # ponto entre o rosto e as mãos, por quadro
def aproxima(im, s, f):
    """Aproxima seguindo o alvo rastreado: a janela de corte acompanha o rosto e desce para as mãos quando elas se mexem."""
    cx, cy = RASTRO[min(f, len(RASTRO) - 1)]; cy -= 60                       # deixa o rosto um pouco acima do centro da tela
    cx = float(np.clip(cx, W / (2 * s), W - W / (2 * s))); cy = float(np.clip(cy, H / (2 * s), H - H / (2 * s)))
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
def blocos():
    out, cur = [], []
    for i in range(W0, W1):
        cur.append(i); t = ' '.join(ws[j]['palavra'] for j in cur)
        fim = ws[i]['palavra'][-1] in ',.?!' or i == W1 - 1
        pausa = i + 1 < len(ws) and ws[i + 1]['ini_ms'] - ws[i]['fim_ms'] > 250
        prox = len(t) + 1 + len(ws[i + 1]['palavra']) if i + 1 < W1 else 99
        if fim or pausa or len(cur) == 2 or prox > 14: out.append((cur[0], cur[-1], t)); cur = []
    return out
BL = blocos()
def legenda(dst, f, cy=1250):
    t = f * QMS
    for k, (i0, i1, txt) in enumerate(BL):
        if any(a <= i0 < b for a, b in ((CARTAO[0], CARTAO[1]),) + tuple((w, v[2]) for w, v in CHAVE.items())): continue
        ini = wt(i0) - 20; fim = min(wt(BL[k + 1][0]) - 20 if k + 1 < len(BL) else 1e9, ws[i1]['fim_ms'] + 450)
        if ini <= t < fim:
            a, e = pop(f, int(round(ini / QMS)), 3)
            cola(dst, texto(txt.strip(',.'), 70, BRANCO, 7), W / 2, cy, a, 1.0 + (e - 1) * 0.5); return
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
FUNDO = np.clip(np.array([10, 16, 10], np.float32) + np.array([40, 105, 30], np.float32) * np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 900) / 760) ** 2))[..., None], 0, 255).astype(np.uint8)
VINH = np.clip(1.08 - 0.5 * (((xx - 540) / 900) ** 2 + ((yy - 960) / 1500) ** 2), 0.55, 1.0)[..., None]

_br = {}
def broll(f):
    if 'q' not in _br:
        n = Q(BROLL[1], -42) - Q(BROLL[0], -42); cam = os.path.join(E, '..', '2026-12-06-gx010952', '05-imagens', 'originais', 'hf-datacenter.mp4')
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', cam], capture_output=True, text=True).stdout)
        k = min(1.0, (n * QMS / 1000.0) / dur); vf = f"setpts={k:.5f}*(PTS-STARTPTS),fps={FPS_N}/{FPS_D},scale={W}:{H}:flags=bicubic"
        p = subprocess.run(['ffmpeg', '-v', 'error', '-i', cam, '-an', '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
        a = np.frombuffer(p.stdout, np.uint8); m = len(a) // (W * H * 3); _br['q'] = a[:m * W * H * 3].reshape(m, H, W, 3)
    q = _br['q']; return q[min(len(q) - 1, f - Q(BROLL[0], -42))]

def quadro(f, rosto):
    if Q(CARTAO[0], -42) <= f < Q(CARTAO[1], -42):                                  # palavra-chave em tela cheia
        out = FUNDO.copy(); a, e = pop(f, Q(CARTAO[0], -42), 4)
        cola(out, texto(CARTAO[2], 250, VERDE, 14, 4), W / 2, 850, a, e)
        a2, e2 = pop(f, Q(CARTAO[0] + 1), 4)
        cola(out, texto(CARTAO[3], 250, VERDE, 14, 4), W / 2, 1090, a2, e2)
        return out
    if Q(BROLL[0], -42) <= f < Q(BROLL[1], -42):                                    # imagem de apoio em tela cheia
        out = (broll(f) * VINH).astype(np.uint8); legenda(out, f, 1250); return out
    out = (aproxima(rosto, escala_rosto(f), f) * VINH).astype(np.uint8)
    for w, (peq, gra, ate) in CHAVE.items():
        if Q(w, -42) <= f < Q(ate, -42):
            a, e = pop(f, Q(w, -42), 4); cola(out, texto(peq, 64, BRANCO, 7, 2), W / 2, 1180, a)
            cola(out, texto(gra, 210, VERDE, 12, 4), W / 2, 1330, a, e); return out
    legenda(out, f); return out

# ---------- som: voz limpa + efeitos gerados aqui ----------
def som(saida):
    sr = 48000; t0, t1 = F0 * QMS / 1000, F1 * QMS / 1000; voz = saida + '.voz.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(E, '02-corte', 'audio-corte.wav'), '-af',
                    f'highpass=f=80,afftdn=nr=10:nf=-38:tn=1,loudnorm=I=-14:TP=-1.5:LRA=7,atrim={t0:.4f}:{t1:.4f},asetpts=PTS-STARTPTS', '-ar', str(sr), '-ac', '2', voz], check=True)
    w = wave.open(voz); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768; w.close()
    rng = np.random.default_rng(1)
    def passagem(d=0.22):                                   # sopro curto: ruído filtrado que sobe e some
        n = int(sr * d); r = rng.normal(0, 1, n); k = np.linspace(0, 1, n)
        y = np.convolve(r, np.ones(24) / 24, mode='same') * np.sin(np.pi * k) ** 2; return y / np.abs(y).max()
    def estalo(d=0.09):                                     # batida grave curta
        n = int(sr * d); k = np.arange(n) / sr; return np.sin(2 * np.pi * (150 - 600 * k) * k) * np.exp(-k * 45)
    def poe(y, f, ganho):
        i = int((f * QMS / 1000 - t0) * sr); j = min(len(x), i + len(y))
        if 0 <= i < len(x): x[i:j] += (y[:j - i] * ganho)[:, None]
    trocas = [Q(i, -42) for i, _ in PUNCH[1:]] + [Q(CARTAO[0], -42), Q(CARTAO[1], -42), Q(BROLL[0], -42), Q(BROLL[1], -42)]
    for f in trocas: poe(passagem(), f - 2, 0.05)           # ≈ −26 dB: baixo, por baixo da voz
    for f in [Q(CARTAO[0], -42), Q(CARTAO[0] + 1)] + [Q(w, -42) for w in CHAVE]: poe(estalo(), f, 0.16)
    x = np.clip(x, -0.98, 0.98); o = wave.open(saida, 'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes((x * 32767).astype(np.int16).tobytes()); o.close(); os.remove(voz)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--folha'); a = ap.parse_args()
    ent = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(E, '02-corte', 'clipe-limpo.mp4'), '-an', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    dest = os.path.join(E, '06-render', 'piloto-02.mp4'); os.makedirs(os.path.dirname(dest), exist_ok=True)
    sai = None if a.folha else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', f'{FPS_N}/{FPS_D}', '-i', '-',
                                                 '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', dest + '.v.mp4'], stdin=subprocess.PIPE)
    tiras = []
    for f in range(F1):
        buf = ent.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if f < F0: continue
        if a.folha and (f - F0) % 20: continue
        out = quadro(f, np.frombuffer(buf, np.uint8).reshape(H, W, 3))
        if sai: sai.stdin.write(out.tobytes())
        else: t = cv2.resize(out, (216, 384)); cv2.putText(t, f'{(f - F0) * QMS / 1000:.1f}s', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2); tiras.append(t)
    ent.kill()
    if sai:
        sai.stdin.close(); sai.wait(); som(dest + '.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dest + '.v.mp4', '-i', dest + '.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', dest], check=True)
        os.remove(dest + '.v.mp4'); os.remove(dest + '.wav'); print('piloto ok', dest, F1 - F0, 'quadros')
    else:
        cols = 12; linhas = [np.hstack(tiras[i:i + cols] + [np.zeros_like(tiras[0])] * (cols - len(tiras[i:i + cols]))) for i in range(0, len(tiras), cols)]
        cv2.imwrite(a.folha, np.vstack(linhas)); print('folha ok', len(tiras))
if __name__ == '__main__': main()
