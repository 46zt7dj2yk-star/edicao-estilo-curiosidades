#!/usr/bin/env python3
"""Painel do GX010952 no estilo próprio aprovado no IMG_6995. As opções vêm das 9 formas do motor `05-cenas-r2/render.py`;
a miniatura de cada opção é um quadro do corte-01 do IMG_6995 (vídeo do próprio usuário), embutida na página.
Uso: python3 painel.py   (de dentro de 03-plano/) → beats.json e painel-publicado.html"""
import json, os, base64
AQUI = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(AQUI, '..', '02-corte')
MOLDE = os.path.join(AQUI, '..', '..', '2026-11-27-img-6995', '03-plano', 'plano-de-edicao.html')
ws = json.load(open(os.path.join(C, 'palavras-ataque.json'), encoding='utf-8'))['palavras'][:225]
DUR = json.load(open(os.path.join(C, 'cortes.json'), encoding='utf-8'))['duracao_corte_ms']
def t(i): return int(ws[i].get('ataque_ms', ws[i]['ini_ms']))
F = {'rosto': ('Rosto + legenda', 'rosto'), 'dividida': ('Tela dividida: imagem em cima, você embaixo', 'overlay'),
     'pb': ('Imagem em preto e branco com um detalhe em cor', 'cena'), 'titulo': ('Título em fundo escuro texturizado', 'cena'),
     'numero': ('Número grande acima da cabeça', 'overlay'), 'texto': ('Texto grande sobre o rosto', 'overlay'),
     'frase': ('Frase grande sobre o rosto escurecido', 'overlay'), 'atras': ('Palavra grande por trás de você', 'overlay'),
     'claro': ('Cena clara com desenho e título por etapas', 'cena')}
def img(f): return 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(AQUI, 'thumbs', f + '.jpg'), 'rb').read()).decode()
IMG = {f: img(f) for f in F}
def o(f, desc, sug=False):
    nome, tipo = F[f]
    return {'sug': sug, 'tipo': tipo, 'entrada': 'corte', 'nome': nome, 'cat': {'rosto': 'rosto', 'overlay': 'sobre o rosto', 'cena': 'cena de tela cheia'}[tipo],
            'refs': [f], 'desc': desc, 'camera': '', 'midia': [{'id': 'exemplo do IMG_6995', 'still': IMG[f], 'clip': '', 'nota': ''}]}
R = lambda sug=False: o('rosto', 'Fica no rosto, só com a legenda.', sug)
B = [  # (1ª palavra, tipo de fala, [A, B, C])
 (0, 'gancho', [o('texto', '“COMECEI UM” em branco e “NOVO PROJETO” em destaque, embaixo do rosto.', True), R(), o('titulo', 'Título “um novo projeto” em tela cheia.')]),
 (7, 'anúncio do tema', [o('atras', '“IA” gigante por trás de você, com “FUNCIONÁRIO DE” em cima.', True), o('frase', 'Frase grande: “UM FUNCIONÁRIO DE INTELIGÊNCIA ARTIFICIAL”.'), o('dividida', 'Em cima, uma gravação da tela do agente funcionando (se você me mandar); você embaixo.')]),
 (18, 'ponte', [R(True), o('frase', 'Frase grande: “A PRIMEIRA COISA QUE VEIO À CABEÇA”.'), o('texto', '“A PRIMEIRA COISA” em texto grande embaixo do rosto.')]),
 (28, 'número', [o('numero', '“24h” grande acima da cabeça e, ao lado, “7 dias por semana”.', True), o('titulo', 'Título “24 HORAS” e depois “7 DIAS POR SEMANA”.'), o('atras', '“24/7” gigante por trás de você.')]),
 (44, 'ponte', [R(True), o('texto', '“DE FORMA SIMPLES” em texto grande embaixo do rosto.'), o('titulo', 'Título “de forma simples”.')]),
 (51, 'ideia central', [o('frase', 'Frase grande: “ESSE FUNCIONÁRIO PRECISA MORAR EM ALGUM LUGAR”.', True), R(), o('dividida', 'Em cima, a imagem de uma casa; você embaixo.')]),
 (60, 'metáfora da casa', [o('dividida', 'Em cima, uma casa à noite com a luz acesa; você embaixo.', True), o('pb', 'Casa em preto e branco com só a janela acesa em amarelo, em tela cheia.'), o('titulo', 'Título “uma casa que nunca fecha”.')]),
 (77, 'pergunta curta', [R(True), o('frase', 'A pergunta em frase grande: “O QUE ISSO QUER DIZER?”.'), o('texto', 'A pergunta em texto grande embaixo do rosto.')]),
 (82, 'cenário alternativo', [o('dividida', 'Em cima, um computador de escritório ou servidor interno; você embaixo.', True), o('claro', 'Cena clara com o desenho de um computador e o título “dentro da empresa”.'), R()]),
 (98, 'consequência', [o('claro', 'Cena clara com uma barra “LIGADO” que cai a zero em “desligasse” e o título “a ferramenta para de trabalhar”.', True), o('pb', 'Escritório vazio em preto e branco, com a tela do computador em cor apagando.'), o('frase', 'Frase grande: “DESLIGOU O COMPUTADOR, PAROU O FUNCIONÁRIO”.')]),
 (114, 'decisão (termo novo)', [o('titulo', '“a decisão:” pequeno e “VPS” grande; a sigla entra na palavra.', True), o('atras', '“VPS” gigante por trás de você.'), R()]),
 (131, 'explicação (prédio)', [o('claro', 'Cena clara com o desenho de um prédio de várias casas; o título aparece por etapas: “um prédio” e depois “alugando várias casas”.', True), o('dividida', 'Em cima, a foto de um prédio de apartamentos; você embaixo.'), o('pb', 'Prédio em preto e branco com as janelas em amarelo, em tela cheia.')]),
 (141, 'explicação (sempre ligado)', [o('pb', 'Prédio à noite em preto e branco com as janelas acesas em amarelo.', True), o('numero', '“24h” grande acima da cabeça, com “7 dias por semana”.'), o('claro', 'O desenho do prédio continua e as janelas acendem uma a uma.')]),
 (156, 'definição técnica', [o('dividida', 'Em cima, corredor de um data center com servidores; você embaixo.', True), o('titulo', 'Título “computadores na nuvem” e depois “que não desligam”.'), R()]),
 (171, 'conclusão parcial', [R(True), o('frase', 'Frase grande: “NOSSA PRIMEIRA DECISÃO”.'), o('titulo', 'Título “a primeira decisão”.')]),
 (186, 'lista de 3 itens', [o('claro', 'Cena clara com três linhas entrando uma a uma, na palavra de cada item: “REGRAS”, “MODELOS MENTAIS”, “CONTEXTO”.', True), o('titulo', 'Os três itens como título em fundo escuro, um por vez.'), o('dividida', 'Em cima, gravação da tela com as instruções do agente (se você me mandar); você embaixo.')]),
 (204, 'fecho com chamada', [R(True), o('texto', '“NO PRÓXIMO VÍDEO” em texto grande embaixo do rosto.'), o('frase', 'Frase grande: “OS AGENTES DA TRIÂNGULO NORTE”.')]),
]
beats = []
for n, (i0, tipo, ops) in enumerate(B, 1):
    i1 = B[n][0] if n < len(B) else 225
    for k, x in zip('ABC', ops): x['k'] = k
    beats.append({'n': n, 'ini': 0 if n == 1 else t(i0) - 42, 'fim': DUR if n == len(B) else t(i1) - 42, 'tipo': tipo,
                  'fala': ' '.join(w['palavra'] for w in ws[i0:i1]),
                  'visto': 'A miniatura é um quadro do seu vídeo anterior (IMG_6995) feito com esta mesma forma; aqui ela recebe o conteúdo descrito.', 'opcoes': ops})
perfis = [
 {'k': 'amarelo', 'nome': 'Grafite + amarelo', 'resumo': '', 'pontos': ['Igual ao IMG_6995: destaque em amarelo, texto creme, fundo grafite.', 'Mantém a identidade entre os seus vídeos.'], 'midia': [{'id': 'IMG_6995', 'still': IMG['titulo'], 'clip': '', 'nota': ''}, {'id': 'IMG_6995', 'still': IMG['numero'], 'clip': '', 'nota': ''}]},
 {'k': 'verde', 'nome': 'Grafite + verde', 'resumo': '', 'pontos': ['Mesmas formas, com o destaque em verde.', 'Combina com as luzes verdes do seu cenário e com o tema de tecnologia.', 'Sem exemplo pronto: eu mostro um quadro de prova antes do render.'], 'midia': []},
 {'k': 'azul', 'nome': 'Grafite + azul', 'resumo': '', 'pontos': ['Mesmas formas, com o destaque em azul.', 'Mais frio, cara de produto de tecnologia.', 'Sem exemplo pronto: eu mostro um quadro de prova antes do render.'], 'midia': []},
]
D = {'titulo': 'O funcionário de IA que mora numa casa que nunca fecha', 'clipe': 'clipe-painel.mp4',
     'fonte': 'GX010952.MP4 (1080x1920, 60 fps, 99,5 s) → corte limpo 1080x1920, ' + f'{DUR/1000:.1f}'.replace('.', ',') + ' s, 23,976 fps',
     'estilo': 'Estilo próprio, o mesmo do IMG_6995', 'duracao_ms': DUR, 'referencia': {'rosto_pct': [0, 100], 'cortes_10s': [0, 99]},
     'perfil_padrao': 'amarelo', 'rodada': 1, 'beats': beats, 'perfis': perfis}
salvo = json.loads(json.dumps(D))
for b in salvo['beats']:
    for x in b['opcoes']: x['midia'] = []
for p in salvo['perfis']: p['midia'] = []
json.dump(salvo, open(os.path.join(AQUI, 'beats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

h = open(MOLDE, encoding='utf-8').read()
i0 = h.index('const D=') + len('const D='); i1 = h.index(', CH="', i0)
h = h[:i0] + json.dumps(D, ensure_ascii=False) + h[i1:]
import re
h = re.sub(r'<title>.*?</title>', '<title>Plano de edição · GX010952</title>', h, 1)
h = re.sub(r'<h1>.*?</h1>', '<h1>' + D['titulo'] + ' <span>· plano de edição</span></h1>', h, 1)
h = re.sub(r'<p class="meta"><b>Clipe:</b>.*?</p>', '<p class="meta"><b>Clipe:</b> ' + D['fonte'] + '</p>', h, 1)
h = re.sub(r'<p class="meta"><b>Duração:</b>.*?</p>', f'<p class="meta"><b>Duração:</b> {DUR/1000:.2f} s · {len(beats)} trechos &nbsp; <b>Estilo:</b> {D["estilo"]}</p>'.replace('.', ',', 1), h, 1)
regua = ''.join(f'<span>{s} s</span>' for s in range(0, int(DUR / 1000) + 1, 5))
h = re.sub(r'<div class="regua">.*?</div>', '<div class="regua">' + regua + '</div>', h, 1)
rep = [
 ('CH="e3-plano-2026-11-27-img-6995-r1"', 'CH="plano-2026-12-06-gx010952-r1"'),
 ('<h2>1 · Perfil de acabamento ', '<h2>1 · Cor de destaque '),
 ('Luz da mesa, grão do papel, sombra, borda, cadência e a tarja da legenda vêm do mesmo reel de referência. O padrão vem marcado; você troca aqui, por vídeo. Dentro de um vídeo o perfil é um só. As miniaturas mostram a cara de cada perfil na referência (clique para abrir a medida do reel).',
  'As formas são as mesmas do IMG_6995 (legenda serifada branca, tela dividida, títulos em fundo grafite). Aqui você escolhe só a cor de destaque, que vale para o vídeo inteiro.'),
 ('Minha sugestão · padrão do estilo', 'Minha sugestão'), ("'Marcado (padrão)'", "'Marcado (sugestão)'"), ("' (padrão, ainda não confirmado)'", "' (sugestão, ainda não confirmada)'"),
 ('<small>do tempo no rosto · referência: 14 a 21 %</small>', '<small>do tempo só no rosto, sem imagem por cima</small>'),
 ('<small>cortes secos por 10 s · referência: 2,1 a 2,6</small>', '<small>trocas de plano por 10 s</small>'),
 ('<small>cortes por 100 palavras · referência: 6,3 a 7,9 (você fala mais rápido)</small>', '<small>trocas de plano por 100 palavras</small>'),
 ("'num '+(v>=a&&v<=b?'dentro':'fora')", "'num'"),
 ('<p class="aviso">Neste estilo a maior parte do vídeo é cena de tela cheia, e o rosto volta só nas viradas. As contas acima mudam conforme as suas escolhas. A legenda amarela em tarja (P01) fica no vídeo inteiro, menos nos planos de texto grande sobre o rosto.</p>',
  '<p class="aviso">As contas acima mudam conforme as suas escolhas. Nas opções de texto grande e de frase grande, a legenda some naquele plano.</p>'),
 ('<h4>Visto nos reels</h4>', '<h4>Sobre a miniatura</h4>'),
 ("${o.midia.length?'Ref '+o.midia.map(m=>`<a href=\"${m.nota}\" target=\"_blank\">${m.id}</a>`).join(' + ')+' (a miniatura mostra só a forma)':'Sem referência de imagem'}", "exemplo: quadro do IMG_6995 com esta forma"),
 ('<img loading="lazy" ', '<img '),
 ('.perfis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))', '.pf .thumbs button{height:210px}.perfis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))'),
]
falt = [a[:50] for a, b in rep if a not in h]
for a, b in rep: h = h.replace(a, b)
h = re.sub(r'<details><summary>Como ler as opções</summary>.*?</details>',
           '<details><summary>Como ler as opções</summary><ul><li>A miniatura é um quadro do seu vídeo anterior com a mesma forma. O texto ao lado diz o que entra nela neste vídeo.</li>'
           '<li>Opções com imagem (tela dividida e preto e branco) dependem de material: seu, de banco livre ou ilustração. Eu peço o seu “sim” antes de baixar ou gerar qualquer coisa.</li>'
           '<li>Quer algo diferente das três? Escreva na caixa do trecho.</li></ul></details>', h, 1, flags=re.S)
open(os.path.join(AQUI, 'painel-publicado.html'), 'w', encoding='utf-8').write(h)
print('ok', len(h), len(beats), 'trechos · não achados no molde:', falt)
for b in beats: print(b['n'], b['ini'], b['fim'], round((b['fim'] - b['ini']) / 1000, 2), b['fala'][:50])
