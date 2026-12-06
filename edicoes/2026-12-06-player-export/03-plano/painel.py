#!/usr/bin/env python3
"""Painel do GX010952 no estilo próprio aprovado no IMG_6995. As opções vêm das 9 formas do motor `05-cenas-r2/render.py`;
a miniatura de cada opção é um quadro do corte-01 do IMG_6995 (vídeo do próprio usuário), embutida na página.
Uso: python3 painel.py   (de dentro de 03-plano/) → beats.json e painel-publicado.html"""
import json, os, base64
AQUI = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(AQUI, '..', '02-corte')
MOLDE = os.path.join(AQUI, '..', '..', '2026-11-27-img-6995', '03-plano', 'plano-de-edicao.html')
ws = json.load(open(os.path.join(C, 'palavras-ataque.json'), encoding='utf-8'))['palavras']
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
            'refs': [f], 'desc': desc, 'camera': '', 'midia': [{'id': 'exemplo de vídeo anterior', 'still': IMG[f], 'clip': '', 'nota': ''}]}
R = lambda sug=False: o('rosto', 'Fica no rosto, só com a legenda.', sug)
B = [  # (1ª palavra, tipo de fala, [A, B, C])
 (0, 'gancho', [o('texto', '“VEIO UMA GALERA” em branco e “ME PERGUNTANDO” em destaque, embaixo do rosto.', True), R(), o('titulo', 'Título “a pergunta que mais recebi” em tela cheia.')]),
 (11, 'pergunta', [o('frase', 'A pergunta em frase grande: “QUAL INTELIGÊNCIA ARTIFICIAL VOCÊS ESTÃO USANDO?”.', True), o('texto', 'A pergunta em texto grande embaixo do rosto.'), o('atras', '“QUAL IA?” gigante por trás de você.')]),
 (17, 'lista de 3 nomes', [o('claro', 'Cena clara com os três nomes entrando um a um, na palavra de cada um: “ChatGPT”, “Grok”, “Claude”, cada um com uma interrogação. Só os nomes escritos, sem logotipo.', True), o('titulo', 'Os três nomes como título em fundo escuro, um por vez.'), R()]),
 (20, 'anúncio', [R(True), o('texto', '“O CONCEITO” em branco e “E O PORQUÊ” em destaque, embaixo do rosto.'), o('frase', 'Frase grande: “VOU EXPLICAR O MODELO”.')]),
 (34, 'decisão (termo novo)', [o('atras', '“OPEN SOURCE” gigante por trás de você, em duas linhas.', True), o('titulo', '“a nossa decisão:” pequeno e “OPEN SOURCE” grande.'), o('texto', '“OPEN SOURCE” em texto grande embaixo do rosto.')]),
 (42, 'pergunta curta', [o('texto', '“O QUE É ISSO?” em texto grande embaixo do rosto.', True), R(), o('frase', 'A pergunta em frase grande sobre o rosto escurecido.')]),
 (46, 'explicação', [R(True), o('claro', 'Cena clara com o desenho de um servidor e a etiqueta “SERVIÇO DE TERCEIROS”.'), o('dividida', 'Em cima, corredor de data center; você embaixo.')]),
 (56, 'exemplos de donos', [o('claro', 'Cena clara com dois cartões entrando na palavra de cada um: “Anthropic · dona do Claude” e “Meta”, sob o título “a estrutura é deles”. Só nomes escritos, sem logotipo.', True), o('dividida', 'Em cima, um data center enorme visto de fora (vídeo gerado); você embaixo.'), R()]),
 (74, 'a nossa escolha', [o('dividida', 'Em cima, o corredor de servidores (reaproveito o clipe do vídeo anterior, sem custo); você embaixo.', True), o('titulo', '“estrutura interna” pequeno e “VPS” grande.'), o('claro', 'Cena clara com um servidor e a etiqueta “NOSSO”.')]),
 (86, 'pergunta', [o('frase', 'Frase grande: “O QUE A GENTE GANHA COM ISSO?”.', True), R(), o('texto', '“O QUE A GENTE GANHA?” em texto grande embaixo do rosto.')]),
 (100, 'ideia central', [o('atras', '“CONTEXTO” gigante por trás de você, entrando na palavra.', True), o('titulo', '“o que importa mesmo:” pequeno e “CONTEXTO” grande.'), R()]),
 (115, 'mecanismo', [o('claro', 'Cena clara: um bloco “INTERNET” em cima e três caixas iguais de IA embaixo, com as linhas se ligando uma a uma. Título “todas aprendem da mesma base”.', True), o('dividida', 'Em cima, vídeo gerado de uma rede de luzes ligando pontos; você embaixo.'), R()]),
 (138, 'virada', [o('frase', 'Frase grande: “O CONTEXTO DA SUA EMPRESA SÓ VOCÊ TEM”.', True), o('texto', '“SÓ VOCÊ TEM” em texto grande embaixo do rosto.'), R()]),
 (147, 'risco', [o('claro', 'Cena clara: uma pasta “DADOS DA EMPRESA” com setas saindo para duas caixas, “OpenAI” e “Meta”, e o título “informações importantes”.', True), o('pb', 'Vídeo gerado de arquivos e pastas de escritório em preto e branco, com um detalhe em cor.'), R()]),
 (167, 'decisão reafirmada', [o('titulo', '“por isso:” pequeno e “OPEN SOURCE” grande.', True), R(), o('atras', '“OPEN SOURCE” gigante por trás de você.')]),
 (180, 'ponte', [R(True), o('texto', '“UMA OBRIGAÇÃO” em branco e “DIFERENTE” em destaque.'), o('frase', 'Frase grande: “UMA OBRIGAÇÃO DIFERENTE”.')]),
 (189, 'lista de 2 itens', [o('claro', 'Cena clara com o título “CONFIGURAR” e dois itens entrando na palavra de cada um: “a forma de agir” e “a forma de pensar”.', True), o('titulo', '“configurar” como título em fundo escuro, com os dois itens embaixo.'), o('dividida', 'Em cima, gravação da tela com a configuração do agente (se você me mandar); você embaixo.')]),
 (210, 'comentário', [R(True), o('texto', '“A PARTE MAIS” em branco e “TRABALHOSA” em destaque.'), o('frase', 'Frase grande: “UMA DAS COISAS MAIS TRABALHOSAS”.')]),
 (219, 'fecho', [o('claro', 'Cena clara com uma curva que sobe ao longo da frase e o título “cada vez mais próxima do meu negócio”.', True), R(), o('titulo', 'Título “mais sinergia com o meu negócio”.')]),
]
beats = []
for n, (i0, tipo, ops) in enumerate(B, 1):
    i1 = B[n][0] if n < len(B) else len(ws)
    for k, x in zip('ABC', ops): x['k'] = k
    beats.append({'n': n, 'ini': 0 if n == 1 else t(i0) - 42, 'fim': DUR if n == len(B) else t(i1) - 42, 'tipo': tipo,
                  'fala': ' '.join(w['palavra'] for w in ws[i0:i1]),
                  'visto': 'A miniatura é um quadro de um vídeo seu anterior feito com esta mesma forma; aqui ela recebe o conteúdo descrito.', 'opcoes': ops})
perfis = [
 {'k': 'verde', 'nome': 'Grafite + verde', 'resumo': '', 'pontos': ['Igual ao seu último vídeo (o do funcionário de IA).', 'Mantém a identidade da série sobre o projeto.'], 'midia': [{'id': 'vídeo anterior', 'still': IMG['atras'], 'clip': '', 'nota': ''}, {'id': 'vídeo anterior', 'still': IMG['claro'], 'clip': '', 'nota': ''}]},
 {'k': 'amarelo', 'nome': 'Grafite + amarelo', 'resumo': '', 'pontos': ['Igual ao vídeo da Bauma.', 'Destaque em amarelo, texto creme.'], 'midia': [{'id': 'vídeo da Bauma', 'still': IMG['numero'], 'clip': '', 'nota': ''}, {'id': 'vídeo da Bauma', 'still': IMG['frase'], 'clip': '', 'nota': ''}]},
 {'k': 'azul', 'nome': 'Grafite + azul', 'resumo': '', 'pontos': ['Mesmas formas, com o destaque em azul.', 'Sem exemplo pronto: eu mostro um quadro de prova antes do render.'], 'midia': []},
]
D = {'titulo': 'Por que a nossa IA é open source', 'clipe': 'clipe-painel.mp4',
     'fonte': 'player_export.MP4 (1080x1920, 60 fps, 157,7 s) → corte limpo 1080x1920, ' + f'{DUR/1000:.1f}'.replace('.', ',') + ' s, 23,976 fps',
     'estilo': 'Estilo próprio, o mesmo dos dois últimos vídeos', 'duracao_ms': DUR, 'referencia': {'rosto_pct': [0, 100], 'cortes_10s': [0, 99]},
     'perfil_padrao': 'verde', 'rodada': 1, 'beats': beats, 'perfis': perfis}
salvo = json.loads(json.dumps(D))
for b in salvo['beats']:
    for x in b['opcoes']: x['midia'] = []
for p in salvo['perfis']: p['midia'] = []
json.dump(salvo, open(os.path.join(AQUI, 'beats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

h = open(MOLDE, encoding='utf-8').read()
i0 = h.index('const D=') + len('const D='); i1 = h.index(', CH="', i0)
h = h[:i0] + json.dumps(D, ensure_ascii=False) + h[i1:]
import re
h = re.sub(r'<title>.*?</title>', '<title>Plano de edição · player_export</title>', h, count=1)
h = re.sub(r'<h1>.*?</h1>', '<h1>' + D['titulo'] + ' <span>· plano de edição</span></h1>', h, count=1)
h = re.sub(r'<p class="meta"><b>Clipe:</b>.*?</p>', '<p class="meta"><b>Clipe:</b> ' + D['fonte'] + '</p>', h, count=1)
h = re.sub(r'<p class="meta"><b>Duração:</b>.*?</p>', f'<p class="meta"><b>Duração:</b> {DUR/1000:.2f} s · {len(beats)} trechos &nbsp; <b>Estilo:</b> {D["estilo"]}</p>'.replace('.', ',', 1), h, count=1)
regua = ''.join(f'<span>{s} s</span>' for s in range(0, int(DUR / 1000) + 1, 5))
h = re.sub(r'<div class="regua">.*?</div>', '<div class="regua">' + regua + '</div>', h, count=1)
rep = [
 ('CH="e3-plano-2026-11-27-img-6995-r1"', 'CH="plano-2026-12-06-player-export-r1"'),
 ('<h2>1 · Perfil de acabamento ', '<h2>1 · Cor de destaque '),
 ('Luz da mesa, grão do papel, sombra, borda, cadência e a tarja da legenda vêm do mesmo reel de referência. O padrão vem marcado; você troca aqui, por vídeo. Dentro de um vídeo o perfil é um só. As miniaturas mostram a cara de cada perfil na referência (clique para abrir a medida do reel).',
  'As formas são as mesmas dos seus dois últimos vídeos. Aqui você escolhe só a cor de destaque, que vale para o vídeo inteiro.'),
 ('Minha sugestão · padrão do estilo', 'Minha sugestão'), ("'Marcado (padrão)'", "'Marcado (sugestão)'"), ("' (padrão, ainda não confirmado)'", "' (sugestão, ainda não confirmada)'"),
 ('<small>do tempo no rosto · referência: 14 a 21 %</small>', '<small>do tempo só no rosto, sem imagem por cima</small>'),
 ('<small>cortes secos por 10 s · referência: 2,1 a 2,6</small>', '<small>trocas de plano por 10 s</small>'),
 ('<small>cortes por 100 palavras · referência: 6,3 a 7,9 (você fala mais rápido)</small>', '<small>trocas de plano por 100 palavras</small>'),
 ("'num '+(v>=a&&v<=b?'dentro':'fora')", "'num'"),
 ('<p class="aviso">Neste estilo a maior parte do vídeo é cena de tela cheia, e o rosto volta só nas viradas. As contas acima mudam conforme as suas escolhas. A legenda amarela em tarja (P01) fica no vídeo inteiro, menos nos planos de texto grande sobre o rosto.</p>',
  '<p class="aviso">As contas acima mudam conforme as suas escolhas. Nas opções de texto grande e de frase grande, a legenda some naquele plano.</p>'),
 ('<h4>Visto nos reels</h4>', '<h4>Sobre a miniatura</h4>'),
 ("${o.midia.length?'Ref '+o.midia.map(m=>`<a href=\"${m.nota}\" target=\"_blank\">${m.id}</a>`).join(' + ')+' (a miniatura mostra só a forma)':'Sem referência de imagem'}", "exemplo: quadro de um vídeo seu anterior com esta forma"),
 ('<img loading="lazy" ', '<img '),
 ('.perfis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))', '.pf .thumbs button{height:210px}.perfis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))'),
]
falt = [a[:50] for a, b in rep if a not in h]
for a, b in rep: h = h.replace(a, b)
h = re.sub(r'<details><summary>Como ler as opções</summary>.*?</details>',
           '<details><summary>Como ler as opções</summary><ul><li>A miniatura é um quadro do seu vídeo anterior com a mesma forma. O texto ao lado diz o que entra nela neste vídeo.</li>'
           '<li>Opções com imagem (tela dividida e preto e branco) dependem de material: seu, de banco livre ou ilustração. Eu peço o seu “sim” antes de baixar ou gerar qualquer coisa.</li>'
           '<li>Quer algo diferente das três? Escreva na caixa do trecho.</li></ul></details>', h, count=1, flags=re.S)
open(os.path.join(AQUI, 'painel-publicado.html'), 'w', encoding='utf-8').write(h)
print('ok', len(h), len(beats), 'trechos · não achados no molde:', falt)
for b in beats: print(b['n'], b['ini'], b['fim'], round((b['fim'] - b['ini']) / 1000, 2), b['fala'][:50])
