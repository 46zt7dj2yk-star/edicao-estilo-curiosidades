#!/usr/bin/env python3
"""Painel rodada 2: as opções de cada trecho vêm das 6 referências que o usuário mandou (Pinterest), não da biblioteca da skill.
Lê os tempos de beats.json (rodada 1) e o molde de plano-de-edicao.html; grava beats-r2.json e painel-publicado.html.
Uso: python3 painel_refs.py   (de dentro de 03-plano/)"""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
B1 = json.load(open(os.path.join(AQUI, 'beats.json'), encoding='utf-8'))
PIN = {'R1': 'https://pin.it/6oTwUYKax', 'R2': 'https://pin.it/7IcGlVBl4', 'R3': 'https://pin.it/6DNIFoSBD',
       'R4': 'https://pin.it/1DKDxf7bm', 'R5': 'https://pin.it/1dQfAODvK', 'R6': 'https://pin.it/3niVT00pV'}
F = {  # forma: (nome, tipo no painel)
 'R1-a': ('Texto grande sobre o rosto, com palavra de destaque', 'overlay'),
 'R1-b': ('Cena clara em papel quadriculado: objeto no centro e título palavra a palavra', 'cena'),
 'R2-a': ('Rosto + legenda branca pequena', 'rosto'),
 'R2-b': ('Imagem de arquivo em preto e branco com detalhe em cor', 'cena'),
 'R2-c': ('Frase grande sobre o rosto escurecido', 'overlay'),
 'R3-a': ('Tela dividida: imagem em cima, rosto embaixo', 'overlay'),
 'R3-b': ('Ilustração ou foto em tela cheia', 'cena'),
 'R3-c': ('Título serifado sobre fundo texturizado', 'cena'),
 'R3-d': ('Rosto em preto e branco com palavra escrita por cima', 'overlay'),
 'R4-a': ('Contador de passos + número grande ao lado do rosto', 'overlay'),
 'R4-b': ('Print em moldura de tela, em tela cheia', 'cena'),
 'R5-a': ('Palavra única + print sobre fundo branco', 'cena'),
 'R5-b': ('Palavra única sozinha sobre fundo branco', 'cena'),
 'R6-a': ('Disco colorido com recorte em cima, rosto em cartão embaixo', 'overlay'),
 'R6-b': ('Palavra grande passando por trás da pessoa', 'overlay'),
 'R6-d': ('Etiqueta colorida sobre o rosto', 'overlay'),
}
def m(f): return {'id': f, 'still': f'thumbs/{f}.jpg', 'clip': '', 'nota': PIN[f[:2]]}
def o(f, desc, sug=False):
    nome, tipo = F[f]
    return {'sug': sug, 'tipo': tipo, 'entrada': 'corte', 'nome': nome, 'cat': f'forma {f} · ' + {'rosto': 'rosto', 'overlay': 'sobre o rosto', 'cena': 'cena de tela cheia'}[tipo],
            'refs': [f], 'desc': desc, 'camera': '', 'midia': [m(f)]}
R = lambda sug=False: o('R2-a', 'Fica no rosto, só com a legenda.', sug)
OP = {
 1: [R(True), o('R1-a', '“RAMO DE MÁQUINAS” em texto grande sobre o rosto, com “MÁQUINAS” em destaque.'), o('R6-b', '“MÁQUINAS” grande passando por trás de você.')],
 2: [o('R2-b', 'Foto aérea real da feira em preto e branco, com as máquinas pintadas de amarelo.', True), o('R3-a', 'Foto da feira em cima, você embaixo.'), o('R3-b', 'Foto real da feira em tela cheia, em cor.')],
 3: [o('R3-c', '“BAUMA” como título sobre fundo texturizado.', True), o('R1-a', '“BAUMA” em texto grande sobre o rosto.'), R()],
 4: [o('R3-a', 'Em cima, a foto da edição China e depois a da Alemanha, trocando na palavra de cada país; você embaixo.', True), o('R2-b', 'Mapa em preto e branco com China e Alemanha em cor.'), o('R6-a', 'Dois discos com as bandeiras em cima, você em cartão embaixo.')],
 5: [o('R2-b', 'Foto da entrada da Bauma China em preto e branco, com a placa da feira em cor.', True), o('R6-d', 'Etiqueta “EDIÇÃO CHINA” sobre o rosto.'), R()],
 6: [o('R3-a', 'Fotos SUAS de brasileiros na feira em cima, você embaixo. Depende de você me passar as fotos.', True), o('R2-c', 'Frase grande “TANTA PRESENÇA DE BRASILEIROS” sobre o rosto escurecido.'), o('R6-a', 'Disco com a bandeira do Brasil em cima, você em cartão embaixo.')],
 7: [R(True), o('R2-c', 'Frase grande “MUITO IMPORTANTE PARA NÓS” sobre o rosto escurecido.'), o('R6-b', '“IMPORTANTE” grande por trás de você.')],
 8: [R(True), o('R3-a', 'Foto real da reunião em cima (se você tiver e puder mostrar), você embaixo.'), o('R5-a', 'Palavra “reuniões” + print de agenda sobre fundo branco. Depende de você me passar o print.')],
 9: [o('R6-a', 'Disco com o logo oficial da XCMG em cima, você em cartão embaixo. Não mostra a pessoa citada.', True), o('R1-b', 'Cena clara com o logo da XCMG no centro e o título “XCMG no Brasil” palavra a palavra.'), o('R3-a', 'Foto da fábrica da XCMG em Pouso Alegre em cima, você embaixo.')],
 10: [o('R2-b', 'Mapa em preto e branco com o Brasil em cor, em “fora da China”.', True), R(), o('R3-d', 'Rosto em preto e branco com “FORA DA CHINA” escrito por cima.')],
 11: [o('R3-a', 'Foto real de máquinas XCMG em obra no Brasil em cima, você embaixo.', True), o('R2-c', 'Frase grande “MERCADO BRASILEIRO” sobre o rosto escurecido.'), R()],
 12: [o('R4-a', 'Contador “6 · 5 · 4 · 3” no topo e “6ª” grande ao lado do rosto.', True), o('R5-a', 'Palavra “sexta” + print do ranking real de fabricantes. Se o documento não confirmar o 6º lugar, eu aviso antes.'), o('R2-b', 'Foto da sede da XCMG na China em preto e branco, com o logo em cor.')],
 13: [o('R3-c', '“2014” como título sobre fundo texturizado, seguido de “exportação”.', True), o('R2-b', 'Foto de porto em preto e branco com as máquinas no navio em cor.'), o('R6-d', 'Etiqueta “2014” sobre o rosto.')],
 14: [o('R4-a', 'O contador anda do 6 para o 3 e “3ª” fica grande ao lado do rosto.', True), o('R5-a', 'Palavra “terceira” + print do ranking mais recente. Mesmo aviso sobre a fonte.'), o('R1-a', '“3ª MAIOR DO MUNDO” em texto grande sobre o rosto.')],
 15: [o('R2-c', 'A pergunta inteira em frase grande sobre o rosto escurecido: é a virada do vídeo.', True), R(), o('R5-b', '“Sabe?” sozinho sobre fundo branco.')],
 16: [o('R6-b', '“51%” grande passando por trás de você, com “exportação” embaixo.', True), o('R1-b', 'Cena clara com uma barra de gráfico e o título “51% exportação” palavra a palavra.'), o('R5-b', '“51%” sozinho sobre fundo branco.')],
 17: [o('R1-b', 'Cena clara com duas barras (“exportação” maior que “mercado interno”) e o título palavra a palavra.', True), o('R3-a', 'Navio carregado de máquinas em cima, você embaixo.'), R()],
 18: [R(True), o('R2-c', 'Frase grande “NÃO É SÓ DA XCMG” sobre o rosto escurecido.'), o('R3-d', 'Rosto em preto e branco com “NÃO É SÓ” por cima.')],
 19: [o('R6-a', 'Discos com os logos de outros fabricantes chineses em cima (você confirma quais), você em cartão embaixo.', True), o('R1-b', 'Cena clara com os logos no centro e o título palavra a palavra.'), o('R3-a', 'Fotos de máquinas de outras marcas em cima, você embaixo.')],
 20: [o('R2-b', 'Foto de grande obra brasileira em preto e branco, com as máquinas em cor.', True), o('R3-b', 'Foto de obra brasileira em tela cheia, em cor.'), o('R3-a', 'Obras brasileiras em cima, você embaixo.')],
 21: [o('R3-a', 'Mapa do Brasil ou fotos de obras em cima, você embaixo.', True), R(), o('R6-b', '“MERCADO” grande por trás de você.')],
 22: [R(True), o('R2-c', 'A frase final em texto grande sobre o rosto escurecido.'), o('R3-c', 'Título de fecho sobre fundo texturizado: “positivo para você. E para eles?”')],
}
beats = []
for b in B1['beats']:
    ops = OP[b['n']]
    for k, x in zip('ABC', ops): x['k'] = k
    beats.append({'n': b['n'], 'ini': b['ini'], 'fim': b['fim'], 'tipo': b['tipo'], 'fala': b['fala'],
                  'visto': 'Opções tiradas dos vídeos que você mandou. O código (ex.: R3-a) diz de qual vídeo e de qual forma dele a opção vem.', 'opcoes': ops})
perfis = [
 {'k': 'R2', 'nome': 'R2 · estúdio + arquivo em preto e branco com cor', 'resumo': '',
  'pontos': ['Legenda branca pequena, sem tarja.', 'Imagem de arquivo em preto e branco com UM detalhe em cor (no seu vídeo: amarelo, a cor das máquinas).', 'Frase grande sobre o rosto escurecido nas viradas.', 'Troca de plano com transição curta, não só corte seco.'], 'midia': [m('R2-a'), m('R2-b')]},
 {'k': 'R3', 'nome': 'R3 · documentário serifado', 'resumo': '',
  'pontos': ['Legenda serifada pequena, branca.', 'Tela dividida: imagem em cima, rosto embaixo.', 'Títulos serifados sobre fundo texturizado.', 'Troca de plano com clarão de luz.'], 'midia': [m('R3-a'), m('R3-c')]},
 {'k': 'R1', 'nome': 'R1 · texto grande + cenas claras', 'resumo': '',
  'pontos': ['Sem legenda corrida: texto grande sobre o rosto, 1 a 3 palavras, uma em destaque.', 'Cenas em fundo cinza-claro quadriculado com um objeto no centro.', 'Título da cena aparece palavra a palavra.', 'Rosto em fundo escuro (o seu bruto tem fundo claro: fica diferente).'], 'midia': [m('R1-a'), m('R1-b')]},
]
D = {'titulo': B1['titulo'], 'clipe': 'clipe-painel.mp4', 'fonte': B1['fonte'], 'estilo': 'Estilo próprio, a partir das suas 6 referências do Pinterest',
     'duracao_ms': B1['duracao_ms'], 'referencia': B1['referencia'], 'perfil_padrao': 'R2', 'rodada': 2, 'beats': beats, 'perfis': perfis}
json.dump(D, open(os.path.join(AQUI, 'beats-r2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

h = open(os.path.join(AQUI, 'plano-de-edicao.html'), encoding='utf-8').read()
i0 = h.index('const D=') + len('const D='); i1 = h.index(', CH="', i0)
h = h[:i0] + json.dumps(D, ensure_ascii=False) + h[i1:]
rep = [
 ('CH="e3-plano-2026-11-27-img-6995-r1"', 'CH="e3-plano-2026-11-27-img-6995-r2"'),
 ('<h2>1 · Perfil de acabamento ', '<h2>1 · Vídeo-modelo do acabamento '),
 ('Luz da mesa, grão do papel, sombra, borda, cadência e a tarja da legenda vêm do mesmo reel de referência. O padrão vem marcado; você troca aqui, por vídeo. Dentro de um vídeo o perfil é um só. As miniaturas mostram a cara de cada perfil na referência (clique para abrir a medida do reel).',
  'Escolha qual das suas referências dá a cara geral do vídeo: tipo de legenda, cor de destaque e jeito de trocar de plano. Vale para o vídeo inteiro. As formas dos trechos podem vir de qualquer um dos seis vídeos, mas eu ajusto fonte e cor delas para combinar com o modelo escolhido.'),
 ('Minha sugestão · padrão do estilo', 'Minha sugestão'), ("'Marcado (padrão)'", "'Marcado (sugestão)'"), ("' (padrão, ainda não confirmado)'", "' (sugestão, ainda não confirmada)'"),
 ('<small>do tempo no rosto · referência: 14 a 21 %</small>', '<small>do tempo só no rosto, sem imagem por cima</small>'),
 ('<small>cortes secos por 10 s · referência: 2,1 a 2,6</small>', '<small>trocas de plano por 10 s</small>'),
 ('<small>cortes por 100 palavras · referência: 6,3 a 7,9 (você fala mais rápido)</small>', '<small>trocas de plano por 100 palavras</small>'),
 ("'num '+(v>=a&&v<=b?'dentro':'fora')", "'num'"),
 ('<p class="aviso">Neste estilo a maior parte do vídeo é cena de tela cheia, e o rosto volta só nas viradas. As contas acima mudam conforme as suas escolhas. A legenda amarela em tarja (P01) fica no vídeo inteiro, menos nos planos de texto grande sobre o rosto.</p>',
  '<p class="aviso">As contas acima mudam conforme as suas escolhas. Nas opções de texto grande sobre o rosto, a legenda some naquele plano.</p>'),
 ('<li>A miniatura é um quadro do reel de referência: mostra a <b>forma</b> (composição, tratamento, movimento). Clique para abrir a medida dessa referência. Nenhuma imagem da referência entra no seu vídeo.</li>',
  '<li>A miniatura é um quadro de um dos vídeos que você mandou: mostra a <b>forma</b> (composição e tipo de texto). O link “Ref” abre o vídeo original no Pinterest. Nenhuma imagem, fonte ou marca da referência entra no seu vídeo.</li>'),
 ('prints reais do Claude, logos oficiais, documentos reais', 'fotos reais da feira e das máquinas, logos oficiais, documentos reais'),
 ('<li>"[1 vídeo]" marca o que só existe em um dos 5 reels: é opção, não o padrão do estilo.</li>', ''),
 ('<li>A linha <b>Câmera</b> de cada opção diz em que palavra cai o pico da aproximação e onde a câmera para. Na referência a câmera de cada cena tem fases amarradas à fala; não existe zoom igual do começo ao fim.</li>', '<li>Movimento, duração de cada entrada e transições ainda não foram medidos: eu meço no vídeo-modelo depois da sua escolha, antes de construir.</li>'),
 ('<li>A legenda é uma tarja preta translúcida: some sobre a mesa escura, vira caixa escura sobre o rosto e retângulo cinza sobre papel claro. Nas opções de texto grande sobre o rosto, a legenda some naquele plano.</li>', ''),
 ("<h4>Visto nos reels</h4>", "<h4>De onde vem</h4>"),
 ("' (a miniatura mostra só a forma)'", "' (abre o vídeo original no Pinterest)'"),
 ('title="Ver a medida da referência ${m.id}"', 'title="Abrir o vídeo original da referência ${m.id}"'), ('title="Ver a medida desta referência"', 'title="Abrir o vídeo original"'),
 ('.perfis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))', '.pf .thumbs button{height:230px}.perfis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))'),
]
for a, b in rep:
    assert a in h, a[:60]
    h = h.replace(a, b)
open(os.path.join(AQUI, 'painel-publicado.html'), 'w', encoding='utf-8').write(h)
print('ok', len(h), len(beats))

# As miniaturas vão EMBUTIDAS na página (data URI) e sem carregamento preguiçoso: no artefato publicado os arquivos soltos não apareciam.
import base64, re
p = os.path.join(AQUI, 'painel-publicado.html')
h = open(p, encoding='utf-8').read()
def emb(mo):
    b = base64.b64encode(open(os.path.join(AQUI, 'thumbs', mo.group(1) + '.jpg'), 'rb').read()).decode()
    return '"still": "data:image/jpeg;base64,' + b + '"'
h, n = re.subn(r'"still": "thumbs/([A-Za-z0-9-]+)\.jpg"', emb, h)
h = h.replace('<img loading="lazy" ', '<img ')
open(p, 'w', encoding='utf-8').write(h)
print('miniaturas embutidas:', n, '· tamanho', len(h))
