#!/usr/bin/env python3
"""Escolha das tomadas do GX010970 e lista de cortes (manuais.json) para o corte.py.

O bruto (6 min 23 s) é uma gravação contínua: ele lê a frase no roteiro de cabeça baixa, levanta o rosto e fala; quando erra,
repete. Aqui o corte não parte das palavras da transcrição (os tempos dela esticam por cima das pausas de leitura), e sim das
ilhas de fala medidas no envelope (ilhas.py, limiar −30 dBFS, junta buracos < 350 ms), conferidas uma a uma por retranscrição.

MANTER = trechos de fala que ficam, em ms do bruto: (início da fala, fim da fala, o que é dito).
Tudo o que está fora deles sai. Em volta de cada trecho sobram PRE ms antes e POS ms depois; dois trechos seguidos cuja sobra
se encosta (menos de 2 quadros de distância) ficam contínuos.
FORA = o que foi dito e saiu, para a lista de cortes: (de_ms, até_ms, tipo, descrição).

Uso: python3 02-corte/escolhe.py   → grava 02-corte/manuais.json e 02-corte/escolha.md"""
import os, json
AQUI = os.path.dirname(os.path.abspath(__file__)); FD = 1001 / 24.0; NQ = 9194
PRE, POS = 120, 100
CAUDA = 450          # sobra depois da última palavra: ele fica parado olhando para a câmera até ≈ 381,9 s e só então estende o braço
MANTER = [
    (1410, 3490, 'Vê se isso já aconteceu com você.'),
    (15310, 18640, 'Quando um banco dizia não pra você ou não para o seu cliente,'),
    (36430, 37460, 'a gente começava'), (37880, 39600, 'tudo de novo em outro banco.'),
    (50500, 55320, 'Quem compra trator, máquina, caminhão, na maioria das vezes é financiado.'),
    (125190, 125940, 'E cada banco tem'), (126310, 126920, 'suas regras,'), (127330, 129250, 'seus documentos e seus sistemas.'),      # 5ª tomada
    (146780, 147160, 'E'), (148150, 153960, 'você pegava todo o documento, enviava pro banco, esperava uma resposta e aí depois disso,'),
    (154490, 156030, 'caso viesse um não,'), (156910, 159130, 'você repetia tudo isso novamente'), (160000, 162010, 'pra outra instituição financeira.'),
    (177830, 178510, 'E o cliente'), (178930, 179470, 'esperando.'),
    (191510, 194830, 'E agora, nesse momento, nós estamos montando uma inteligência'), (195230, 195560, 'artificial'),
    (196090, 198420, 'junto com uma programação de multibancos.'),
    (209070, 211840, 'O pedido é organizado uma só vez'), (212240, 214240, 'e vai pra todos os bancos'), (214780, 215180, 'que têm'),
    (215630, 218280, 'sinergia com a solicitação do cliente.'),
    (226730, 228820, 'E tudo isso ao mesmo tempo.'),
    (253630, 256670, 'E cada resposta é acompanhada até o fim.'),
    (267000, 269780, 'Primeiro, antes de tudo, a IA criou um passo a passo'),
    (270320, 278330, 'com vídeos e cartilhas ensinando como o vendedor tem que se comportar e o que ele tem que buscar de informações e documentos'),
    (278930, 280600, 'para evoluir na etapa comercial.'),                 # a ilha segue até 282,69 s, mas depois de “comercial” ele já baixa o rosto e murmura a leitura
    (287220, 287760, 'Durante,'), (288120, 292150, 'a IA confere todos os documentos antes mesmo de enviar a proposta.'),
    (323220, 330570, 'E toda sexta-feira ela vai mostrar pra equipe o que que evoluiu e o que que atrasou, o motivo pelo qual atrasou.'),   # 3ª tomada; a ilha começa em 319,42 s com leitura murmurada
    (343030, 345130, 'Quem aprova continua sendo o banco.'), (345500, 348100, 'Nós cuidamos do cliente e a IA cuida do processo.'),    # 348,31 s: estalo forte (−6 dBFS) logo depois de “processo”
    (360940, 362370, 'Nós ainda estamos num piloto'), (362990, 363770, 'desse modelo.'), (364430, 364820, 'Mas e aí,'),
    (365340, 368170, 'faz sentido para você cliente ou para você distribuidor?'),
    (377930, 381260, 'E me responde aí: quanto tempo você já esperou para uma resposta de um banco?'),
]
FORA = [
    (19310, 19890, 'frase interrompida', '“depois…” solto no fim de “…para o seu cliente,” (ele para e vai ler a continuação)'),
    (62010, 67840, 'tomada repetida', '1ª tomada: “E cada banco tem sua regra, sua lista de documento, suas exigências…”'),
    (70290, 78460, 'tomada repetida', '2ª tomada: “E cada banco tem sua regra, sua lista de documento, suas exigências” (termina olhando para o roteiro)'),
    (92020, 111060, 'tomada repetida', '3ª tomada, picada: “E cada banco… tem suas regras, seus… documentos e suas exigências”'),
    (113530, 118010, 'tomada repetida', '4ª tomada: “E cada banco tem suas regras, seus documentos e suas exigências”'),
    (219150, 219940, 'frase interrompida', '“E…” solto antes de “E tudo isso ao mesmo tempo”'),
    (229940, 241190, 'pedido de corte', '“E o acompanhamento é lógico, é contínuo. A gente consegue analisar banco a banco como que estão essas respostas através de um… agenciamento”'),
    (244130, 244770, 'pedido de corte', '“Corta essa parte” (o pedido dele para tirar o trecho acima)'),
    (301030, 302160, 'tomada repetida', '1ª tomada: “E toda sexta-feira…” (parou)'),
    (311670, 315950, 'tomada repetida', '2ª tomada: “E toda sexta-feira ela monta um projeto com a equipe. Não.”'),
    (348310, 348450, 'ruído', 'estalo forte logo depois de “processo”'),
    (349500, 351330, 'fora do roteiro', '“Vamos parar?” (olhando para fora da câmera)'),
    (382650, 383460, 'fim da gravação', 'ruído da ida até a câmera para parar de gravar'),
]
# trechos mantidos em quadros
seg = []
for a, b, _ in MANTER:
    pos = CAUDA if (a, b) == MANTER[-1][:2] else POS
    f0, f1 = max(0, int((a - PRE) // FD)), min(NQ, int(-(-(b + pos) // FD)))
    if seg and f0 - seg[-1][1] < 2: seg[-1][1] = f1
    else: seg.append([f0, f1])
cortes, p = [], 0
def rotulo(t0, t1):
    dentro = [x for x in FORA if x[0] < t1 and x[1] > t0]
    antes = next((m[2] for m in reversed(MANTER) if m[1] <= t0 + PRE + POS), 'início'); depois = next((m[2] for m in MANTER if m[0] >= t1 - PRE - POS), 'fim')
    entre = f"{antes.split()[-1]} | {depois.split()[0]}"
    if not dentro:
        dur = t1 - t0
        return ('leitura do roteiro' if dur >= 2500 else 'pausa'), entre
    tipos = []
    for x in dentro:
        if x[2] not in tipos: tipos.append(x[2])
    return ' + '.join(tipos), entre + ' · ' + ' / '.join(x[3] for x in dentro)
for f0, f1 in seg + [[NQ, NQ]]:
    if f0 > p:
        t0, t1 = p * FD, f0 * FD; tipo, entre = rotulo(t0, t1)
        if p == 0: tipo = 'cabeça (antes da 1ª fala)'
        cortes.append({'f0': p, 'n': f0 - p, 'de_ms': round(t0), 'ate_ms': round(t1), 'tirou_ms': round((f0 - p) * FD), 'silencio_ms': [round(t0), round(t1)],
                       'sobrou_ms': PRE + POS, 'tipo': tipo, 'entre': entre})
    p = f1
json.dump(cortes, open(os.path.join(AQUI, 'manuais.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
fica = sum(b - a for a, b in seg)
with open(os.path.join(AQUI, 'escolha.md'), 'w', encoding='utf-8') as f:
    f.write(f'# Escolha das tomadas · GX010970\n\nBruto: {NQ} quadros ({NQ * FD / 1000:.1f} s). Fica: {fica} quadros ({fica * FD / 1000:.1f} s) em {len(seg)} trechos. '
            f'Sai: {sum(c["tirou_ms"] for c in cortes) / 1000:.1f} s em {len(cortes)} cortes.\n\n## O que fica (na ordem)\n\n')
    for a, b, t in MANTER: f.write(f'- {a / 1000:.2f}–{b / 1000:.2f} s · {t}\n')
    f.write('\n## O que foi dito e saiu\n\n| no bruto (s) | tipo | o que era |\n|---|---|---|\n')
    for a, b, tp, d in FORA: f.write(f'| {a / 1000:.2f}–{b / 1000:.2f} | {tp} | {d} |\n')
    por = {}
    for c in cortes: por.setdefault(c['tipo'], [0, 0]); por[c['tipo']][0] += 1; por[c['tipo']][1] += c['tirou_ms']
    f.write('\n## Cortes por tipo\n\n| tipo | cortes | tempo tirado (s) |\n|---|---|---|\n')
    for k, (n, ms) in sorted(por.items(), key=lambda kv: -kv[1][1]): f.write(f'| {k} | {n} | {ms / 1000:.1f} |\n')
print(open(os.path.join(AQUI, 'escolha.md'), encoding='utf-8').read().split('## O que fica')[0].strip())
for c in cortes: print(f"  {c['de_ms'] / 1000:7.2f}–{c['ate_ms'] / 1000:7.2f}  {c['tirou_ms'] / 1000:6.2f} s  {c['tipo']:32s} {c['entre'][:110]}")
