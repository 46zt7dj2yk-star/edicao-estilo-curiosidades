#!/usr/bin/env python3
"""Monta 03-plano/beats.json a partir dos índices de palavra (tempos lidos de 02-corte/palavras-ataque.json ou palavras-corte.json).
Uso: python3 monta_beats.py   (rodar de dentro de 03-plano/)"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(AQUI, '..', '02-corte')
arq = os.path.join(C, 'palavras-ataque.json')
if not os.path.exists(arq): arq = os.path.join(C, 'palavras-corte.json')
ws = json.load(open(arq, encoding='utf-8'))['palavras']
cortes = json.load(open(os.path.join(C, 'cortes.json'), encoding='utf-8'))
DUR = cortes['duracao_corte_ms']
def t(i): return int(ws[i].get('ataque_ms', ws[i]['ini_ms']))

ROSTO = lambda k, sug=False, desc='Fica no rosto, só com a legenda amarela.': dict(
    k=k, sug=sug, tipo='rosto', entrada='corte', nome='Rosto + legenda', cat='P25 + P01 · rosto',
    refs=['V03-C00'], desc=desc, camera='Nenhuma (enquadramento fixo, sem zoom).')
def op(k, nome, cat, refs, desc, camera, sug=False, tipo='cena', entrada='corte'):
    return dict(k=k, sug=sug, tipo=tipo, entrada=entrada, nome=nome, cat=cat, refs=refs, desc=desc, camera=camera)

B = []  # (1ª palavra, tipo de fala, visto, [opções], nota)
def beat(i0, tipo, visto, opcoes, nota=None): B.append((i0, tipo, visto, opcoes, nota))

beat(0, 'GO · gancho', 'R16: os 4 reels abrem no rosto por 0,7 a 1,3 s e cortam para o objeto na palavra do objeto. Aqui a frase dura ≈ 1,4 s e o objeto (a feira) só é dito no trecho seguinte.', [
    ROSTO('A', True, 'Abre no rosto com “Quem é do ramo de máquinas sabe,” e corta seco para a feira no trecho 2.'),
    op('B', 'Rosto e corte para o recorte de uma máquina no disco', 'P14 · cena de corte', ['V01-A01'],
       'Rosto em “Quem é do ramo”; em “máquinas” corta para um disco creme com o recorte de uma escavadeira (foto real, recortada com contorno de adesivo).',
       'Estalo de entrada e aproximação lenta até o corte.'),
    op('C', 'Foto de canteiro com máquinas em cartão', 'P06 · cena de corte', ['V01-A26'],
       'Rosto em “Quem é do ramo”; em “máquinas” corta para uma foto real de máquinas em operação, em cartão de borda clara.',
       'Estalo curto na entrada e aproximação constante com leve deriva para cima à direita.'),
])
beat(7, 'CT · contexto / CO · superlativo', 'R6: fato que pede mais de uma prova vira pilha (P08), um cartão por meia-frase. R3/R6: panorama rico em tela cheia (P07) é a alternativa.', [
    op('A', 'Pilha de 3 fotos da feira', 'P08 · cena de corte', ['V01-A12'],
       'Três fotos reais da Bauma China caem uma sobre a outra: pavilhão cheio em “essa semana”, pátio de máquinas em “maior feira”, vista aérea em “do mundo”.',
       'Cada foto cai com estalo em giro alternado; a pilha deriva devagar.', sug=True),
    op('B', 'Vista aérea da feira em tela cheia', 'P07 · cena de corte', ['V03-A05'],
       'Uma foto aérea real da feira em tela cheia; a câmera passeia pelo pátio de máquinas durante a frase.',
       'Aproximação que freia, deriva para cima à esquerda e volta a acelerar de leve no fim.'),
    op('C', 'Afastamento que revela o tamanho da feira', 'P13 · cena de corte', ['V04-A45'],
       'Começa fechado num estande e recua até mostrar a parede de fotos de pavilhões e máquinas (a quantidade).',
       'Recuo que acelera até o pico em “maior” (≈ −34 %/s) e freia sem parar; corta em movimento.'),
])
beat(18, 'DO · batismo (nome)', 'R5/R4: nome dito pela 1ª vez é escrito em etiqueta de papel (P05), sobre a imagem do que é nomeado.', [
    op('A', 'Etiqueta de papel “BAUMA” sobre a foto da feira', 'P05 · segue a cena', ['V04-A09'],
       'Sobre a última foto do trecho 2, uma etiqueta creme com “BAUMA” desliza da direita e cola na borda de baixo do cartão, em “Bauma”.',
       'Zoom um pouco mais rápido (≈ +13 %/s caindo a +11,5 %/s); a etiqueta chega em 4 quadros.', sug=True, tipo='segue', entrada='movimento'),
    op('B', 'Logo da Bauma recortado no disco creme', 'P14 · cena de corte', ['V01-A11'],
       'Disco creme com o logotipo oficial da Bauma recortado (imagem real do logo), entrando em “Bauma”.',
       'Estalo desencontrado e aproximação lenta que acelera de leve até o corte.'),
    ROSTO('C'),
])
beat(23, 'LU · lugar', 'R11: lugar dito como origem ou destino puxa mapa sem rótulos com o ponto pintado (P22); quando algo “atravessa” para outro lugar, chicote lateral (P11).', [
    op('A', 'Mapa com China e Alemanha pintadas de amarelo', 'P22 · cena de corte', ['V02-A08'],
       'Mapa-múndi sem rótulos em papel: a China é pintada de amarelo em “China” e a Alemanha em “Alemanha”.',
       'Zoom em dois saltos com ataque e freio, um em cada país; não para no fim.', sug=True),
    op('B', 'Duas fotos com chicote lateral: Xangai e Munique', 'P11 + P05 · cena de corte', ['V03-A13'],
       'Foto real da Bauma China (Xangai) em cartão; em “e uma vez na Alemanha” a câmera chicoteia para o lado até a foto da Bauma de Munique. Etiquetas “CHINA” e “ALEMANHA”.',
       'Chicote lateral simétrico de ≈ 34 quadros, pico no meio da frase, com leve recuo.'),
    op('C', 'Pilha de dois cartões, um por país', 'P08 · cena de corte', ['V01-A12'],
       'Foto da edição China cai em “China”; foto da edição Alemanha cai por cima em “Alemanha”.',
       'Estalo em giro alternado; a pilha deriva devagar.'),
])
beat(34, 'DA · fato com data (este ano)', 'R11: o mapa mergulha no ponto citado (P22, V05). R4: data puxa o ano escrito em etiqueta.', [
    op('A', 'Mergulho do mapa na China + etiqueta “2026”', 'P22 + P05 · segue a cena', ['V05-A28', 'V04-A09'],
       'Segue o mapa do trecho 4: círculo amarelo à mão em Xangai, uma foto pequena da feira abre no ponto e a câmera mergulha nela; etiqueta “2026 · EDIÇÃO CHINA”.',
       'Aproximação que acelera o tempo todo até virar portal; sem pausa no marcador.', sug=True, tipo='segue', entrada='movimento'),
    op('B', 'Foto da entrada da feira em Xangai, em cartão', 'P06 + P05 · cena de corte', ['V04-A47'],
       'Foto real da entrada da Bauma China deste ano em cartão, com etiqueta “XANGAI 2026”.',
       'Aproximação que começa forte (+16 %/s) e freia (+6 %/s), andando para cima à direita.'),
    op('C', 'Cartão da feira sobe por cima do mapa', 'P09 · segue a cena', ['V05-A11'],
       'Um cartão de foto da edição China sobe do canto inferior por cima do mapa, em “edição China”.',
       'Sobe crescendo, lento-rápido-lento; depois flutua para cima devagar.', tipo='segue', entrada='movimento'),
])
beat(42, 'EX · prova (presença de brasileiros)', 'R6: fato que pede mais de uma prova vira pilha, um cartão por meia-frase. R7c: grupo citado pode entrar como recortes de pessoas.', [
    op('A', 'Pilha de fotos SUAS de brasileiros na feira', 'P08 · cena de corte', ['V03-A11'],
       'Três a cinco fotos reais (suas ou de quem autorizou) de brasileiros na Bauma caem em pilha; etiqueta “BRASILEIROS” em “brasileiros”. Depende de você me passar as fotos.',
       'Recuo lento no começo, estalo na palavra de cada cartão, aproximação forte no último em “brasileiros”.', sug=True),
    op('B', 'Bandeira do Brasil recortada sobre a foto da feira', 'P16 · cena de corte', ['V04-A21'],
       'Foto da feira em cartão; um recorte da bandeira do Brasil entra grande e assenta sobre ela em “brasileiros”. Não precisa de foto de pessoas.',
       'O recorte assenta em ≈ 40 quadros; zoom de +7 a +8 %/s.'),
    ROSTO('C'),
])
beat(53, 'OP · comentário', 'R2/OP: comentário sem dado novo fica no rosto (5 de 6 na referência).', [
    ROSTO('A', True),
    op('B', 'Segue a cena anterior', 'segue · sem corte', ['V03-A24'],
       'Continua a imagem do trecho 6 com a legenda por cima.', 'Aproximação constante de ≈ +9,5 %/s.', tipo='segue', entrada='movimento'),
    op('C', 'Texto grande “MUITO IMPORTANTE” sobre o rosto', 'P03 · overlay [1 vídeo]', ['V05-A50'],
       'Rosto com as palavras “muito importante” em texto grande, palavra a palavra. A legenda some neste plano.',
       'Nenhuma (o texto entra por palavra).', tipo='overlay'),
])
beat(59, 'AN · anúncio', 'R2: quem anuncia sem dar o dado fica no rosto (13 de 20). Alternativa: documento que será lido (P20).', [
    ROSTO('A', True),
    op('B', 'Folha de anotações da reunião com marca-texto', 'P20 · cena de corte', ['V02-A12'],
       'Uma folha real das SUAS anotações da reunião (ou um print de agenda), em papel, com marca-texto em “reuniões”. Depende de você me passar o material.',
       'Página quase parada; o marca-texto corre na velocidade da fala.'),
    op('C', 'Foto sua na reunião, em cartão', 'P06 · cena de corte', ['V01-A26'],
       'Foto real da reunião (se você tiver e puder mostrar), em cartão de borda clara.',
       'Estalo curto e aproximação constante com leve deriva.'),
])
beat(70, 'PS · pessoa', 'R5: pessoa citada puxa retrato, com o nome escrito só na 1ª vez. Aqui o nome NÃO é dito e a pessoa é um terceiro: sem autorização, a skill não mostra dado de terceiro.', [
    op('A', 'Logo da XCMG no disco + etiqueta “BRASIL”', 'P14 + P05 · cena de corte', ['V01-A11', 'V04-A09'],
       'Disco creme com o logotipo oficial da XCMG recortado em “XCMG”; etiqueta “BRASIL” cola em “aqui no Brasil”. Não mostra a pessoa.',
       'Estalo e aproximação lenta que acelera de leve até o corte.', sug=True),
    op('B', 'Retrato do executivo em cartão + etiqueta com nome e cargo', 'P06 + P05 · cena de corte', ['V04-A10'],
       'Retrato real do head da XCMG com etiquetas de nome e cargo. Só se você me passar a foto e confirmar que ele autoriza aparecer.',
       'Empurrão rápido (+20 %/s) quando o nome começa; cada etiqueta chega com um passo além e volta.'),
    op('C', 'Fábrica da XCMG no Brasil em cartão', 'P06 · cena de corte', ['V04-A47'],
       'Foto real da fábrica da XCMG em Pouso Alegre (MG) em cartão, com etiqueta “XCMG BRASIL”.',
       'Aproximação que começa forte (+16 %/s) e freia (+6 %/s).'),
])
beat(79, 'PS · pessoa (aposto) / LU', 'R13: mesmo assunto, imagem nova entra por movimento (empurrão, P10). R11: “fora da China” puxa mapa.', [
    op('A', 'Mapa: China pintada e o Brasil circulado à mão', 'P22 + P19 · cena de corte', ['V05-A13'],
       'Mapa sem rótulos: a China em amarelo e, em “fora da China”, um círculo à mão em volta do Brasil com o logo da XCMG pequeno ao lado.',
       'Aproxima devagar desde o corte; o círculo se desenha e a câmera mergulha nele acelerando.', sug=True),
    op('B', 'Segue o disco da XCMG do trecho 9', 'segue · sem corte', ['V01-A11'],
       'Continua o disco com o logo e a etiqueta, sem imagem nova.', 'Aproximação lenta até o corte.', tipo='segue', entrada='movimento'),
    ROSTO('C'),
])
beat(91, 'AN · anúncio do conteúdo', 'R12: cada substantivo concreto vira um recorte que entra na palavra (P16). R13: troca por empurrão quando o assunto continua.', [
    op('A', 'Colagem: bandeira da China, logo XCMG e mapa do Brasil', 'P16 · cena de corte', ['V01-A28'],
       'Três recortes entram um a um: bandeira da China em “chineses”, logo da XCMG em “XCMG”, contorno do Brasil em “mercado brasileiro”.',
       'Cada recorte entra com pop na sua meia-frase; no fim saem em cascata.', sug=True),
    op('B', 'Foto de máquinas XCMG em obra no Brasil, em cartão', 'P06 · cena de corte', ['V04-A36'],
       'Uma foto real de máquinas XCMG trabalhando no Brasil, em cartão.',
       'Só aproximação lenta e linear (+3,5 %/s), porque a frase é de transição.'),
    ROSTO('C'),
])
beat(111, 'NU · número (ranking)', 'R10: dado com fonte puxa o documento real com a linha marcada (P20). R11: número que muda puxa gráfico de papel (P21).', [
    op('A', 'Ranking real de fabricantes com marca-texto na XCMG', 'P20 · cena de corte', ['V04-A35'],
       'Tabela real do ranking mundial de fabricantes (ex.: Yellow Table da KHL) do ano em que a XCMG era a 6ª, em papel; marca-texto amarelo na linha da XCMG em “sexta maior”. Preciso achar a edição certa; se o documento não confirmar o 6º lugar, eu aviso antes.',
       'Página quase parada (+2,7 %/s); o marca-texto corre na velocidade da fala.', sug=True),
    op('B', 'Etiqueta “6º” sobre foto da fábrica na China', 'P06 + P05 · cena de corte', ['V04-A09'],
       'Foto real da sede da XCMG em Xuzhou em cartão; etiqueta “6ª DO MUNDO” cola em “sexta”.',
       'Zoom de ≈ +13 %/s caindo a +11,5 %/s; etiqueta em 4 quadros.'),
    op('C', 'Mapa da China pintado (mercado interno)', 'P22 · cena de corte', ['V02-A08'],
       'Mapa com a China pintada de amarelo em “mercado interno”, etiqueta “6ª DO MUNDO”.',
       'Zoom em saltos com ataque e freio.'),
])
beat(127, 'DA · fato com data', 'R4: ano explícito nunca fica no rosto; 16 de 21 mostram o ano escrito em etiqueta sobre a imagem da época.', [
    op('A', 'Foto de embarque de máquinas + etiqueta “2014”', 'P06 + P05 · cena de corte', ['V04-A09'],
       'Foto real de máquinas XCMG num porto ou navio (exportação) em cartão; etiqueta creme “2014” desliza da direita em “2014”.',
       'Zoom de ≈ +13 %/s caindo a +11,5 %/s; a etiqueta chega em 4 quadros.', sug=True),
    op('B', 'Régua de anos de 2014 até hoje', 'P21 · cena de corte', ['V01-A25'],
       'Régua de papel de 2014 a 2026; o ponto anda de 2014 para a direita durante “investir cada vez mais”.',
       'A régua não se mexe; só o ponto corre, em ease-in-out.'),
    op('C', 'Foto de exportação empurra a anterior', 'P10 + P05 · sem corte', ['V04-A14'],
       'A foto do porto entra empurrando o documento do trecho 12 para fora; etiqueta “2014”.',
       'Empurrão lateral rápido (≈ 60 px/quadro no pico), freando em ≈ 13 quadros; depois zoom constante.', entrada='movimento'),
])
beat(144, 'NU · número (ranking hoje)', 'R10: documento real com a linha marcada. R14: uma imagem nova por frase.', [
    op('A', 'Ranking atual cai por cima, XCMG marcada em 3º', 'P20 + P09 · cena de corte', ['V02-A07'],
       'O ranking mais recente cai sobre a mesa e o marca-texto passa na linha da XCMG em “terceira maior”. Mesmo aviso: se a fonte não mostrar o 3º lugar, eu trago o que ela mostra para você decidir.',
       'O documento cai do alto e freia (12 a 17 quadros); a câmera recua devagar; o marca-texto vem logo depois do pouso.', sug=True),
    op('B', 'Etiqueta “3º” troca a “6º” na foto', 'P05 · cena de corte', ['V04-A09'],
       'Foto de linha de montagem da XCMG em cartão; etiqueta “3ª DO MUNDO” cola em “terceira”.',
       'Zoom de ≈ +13 %/s; etiqueta em 4 quadros.'),
    op('C', 'Régua: ponto anda do 6º ao 3º', 'P21 · cena de corte', ['V02-A11'],
       'Tira de papel com as posições 6, 5, 4, 3; o marcador desce em saltos e para em “3” na palavra “terceira”.',
       'O cartão entra grande e recua devagar; os saltos encolhem até parar na palavra.'),
])
beat(157, 'PE · pergunta curta do meio', 'R3: pergunta curta no meio fica no rosto (3 de 3 no V03). É a virada do vídeo.', [
    ROSTO('A', True),
    op('B', 'Texto grande sobre o rosto', 'P03 · overlay [1 vídeo]', ['V05-A18'],
       'Rosto com “SABE O QUE EU FIQUEI SABENDO?” em texto grande. A legenda some neste plano.', 'Nenhuma.', tipo='overlay'),
    op('C', 'Segue o ranking do trecho 14', 'segue · sem corte', ['V04-A36'],
       'Continua o documento na tela.', 'Aproximação lenta e linear (+3,5 %/s).', tipo='segue', entrada='movimento'),
])
beat(164, 'NU · número (51 %)', 'R11: número com comparação puxa gráfico ou contador em papel (P21) ou rótulo com o número. É o dado central do vídeo.', [
    op('A', 'Gráfico de papel com contador até 51 %', 'P21 · cena de corte', ['V02-A01'],
       'Barra de papel rasgado que cresce, com contador subindo até “51 %” e parando em “51%”; rótulo “EXPORTAÇÃO”.',
       'A câmera segue a ponta do rasgo e se afasta ao mesmo tempo; pico na palavra do número.', sug=True),
    op('B', 'Relatório da XCMG com o número marcado', 'P20 · cena de corte', ['V04-A35'],
       'Página real de relatório ou notícia com a fatia de exportação da XCMG, marca-texto no número. Só se existir fonte pública com esse dado; a sua fonte foi uma reunião.',
       'Página quase parada (+2,7 %/s); marca-texto na velocidade da fala.'),
    op('C', 'Máquina recortada + rótulo “51 %”', 'P16 + P04 · cena de corte [1 vídeo]', ['V05-A33'],
       'Recorte de uma máquina XCMG; o rótulo “51 % EXPORTAÇÃO” é digitado ao lado em “51%”.',
       'O objeto chega com o deslize da câmera; o texto é digitado por caractere.'),
])
beat(180, 'CQ · consequência / CO · comparação', 'R11/CO: número com comparação puxa lado a lado com a diferença visível (P18, 1 vídeo) ou recortes de antes × depois (P16).', [
    op('A', 'Segue o gráfico: exportação passa o mercado interno', 'P21 · segue a cena', ['V02-A09'],
       'No mesmo gráfico entra a 2ª barra, “MERCADO INTERNO 49 %”, menor que a de exportação; em “mais importante” um círculo à mão fecha na barra de exportação.',
       'A câmera acompanha a ação (desce e sobe com a barra); cena longa, respira devagar.', sug=True, tipo='segue', entrada='movimento'),
    op('B', 'Lado a lado: navio de exportação × mapa da China', 'P16 · cena de corte', ['V05-A52'],
       'Recortes entram em sequência: mapa da China (“mercado interno”) e navio carregado (“exportação”), que cresce e toma a tela.',
       'Uma entrada por segundo, cada uma antes da palavra; aproximação forte no fim.'),
    ROSTO('C'),
])
beat(204, 'VI · virada', 'R1: frase de “não é só” fica no rosto (25 de 34 viradas).', [
    ROSTO('A', True),
    op('B', 'Segue o gráfico', 'segue · sem corte', ['V04-A36'], 'Continua o gráfico do trecho 17.', 'Aproximação lenta e linear.', tipo='segue', entrada='movimento'),
    op('C', 'Logo da XCMG encolhe para dar lugar aos outros', 'P14 · cena de corte', ['V01-A11'],
       'Disco com o logo da XCMG que será cercado pelos outros no trecho 19.', 'Estalo e aproximação lenta.'),
])
beat(212, 'LI · lista (outros fabricantes)', 'R6: lista nunca fica no rosto; vira pilha, um cartão por item (P08) ou um recorte por item (P16). A fala não cita nomes: preciso que você diga quais marcas mostrar.', [
    op('A', 'Três discos com logos de outros fabricantes chineses', 'P14 · cena de corte', ['V01-A28'],
       'Três discos creme entram um a um com o logo de cada fabricante (ex.: SANY, Zoomlion, LiuGong; você confirma quais).',
       'Cada um entra com pop na sua meia-frase; no fim saem em cascata.', sug=True),
    op('B', 'Pilha de fotos de máquinas de outras marcas', 'P08 · cena de corte', ['V03-A22'],
       'Fotos reais de máquinas de outras marcas chinesas pipocam em pilha, uma por meia-frase.',
       'Câmera quase parada durante os estalos; aproximação lenta no último.'),
    ROSTO('C'),
])
beat(221, 'CQ · consequência / LU', 'R11: lugar puxa mapa com o ponto pintado e mergulho (P22). É o “nosso país”.', [
    op('A', 'Mapa: Brasil pintado de amarelo com mergulho', 'P22 · cena de corte', ['V05-A28'],
       'Mapa da América do Sul sem rótulos; o Brasil é pintado de amarelo em “oportunidade” e a câmera mergulha nele até “nosso país”.',
       'Aproximação que acelera o tempo todo; sem pausa.', sug=True),
    op('B', 'Pilha de obras brasileiras', 'P08 · cena de corte', ['V01-A12'],
       'Três fotos reais de obras e mineração no Brasil caem em pilha.', 'Estalo em giro alternado; deriva lenta.'),
    op('C', 'Foto aérea de obra brasileira em tela cheia', 'P07 · cena de corte', ['V03-A24'],
       'Uma foto real de uma grande obra no Brasil em tela cheia.', 'Aproximação constante de ≈ +9,5 %/s.'),
])
beat(237, 'OP · comentário', 'OP: comentário fica no rosto (5 de 6) ou segue a cena anterior (ocorrência).', [
    op('A', 'Segue o mapa: recua e mostra o Brasil inteiro', 'P13 · segue a cena', ['V04-A26'],
       'A câmera recua do mergulho e mostra o Brasil inteiro pintado, com recortes pequenos de máquinas espalhados (“o quanto de mercado”).',
       'Afastamento acelera-cruzeiro-freia (≈ −28 a −35 %/s no pico); depois volta a aproximar devagar.', sug=True, tipo='segue', entrada='movimento'),
    ROSTO('B'),
    op('C', 'Recortes de máquinas entram sobre o mapa', 'P16 · cena de corte', ['V05-A52'],
       'Recortes de máquinas entram um por segundo sobre o mapa do Brasil.', 'Aproximação forte no fim.'),
])
beat(252, 'CL · conclusão', 'CL: a última frase fica no rosto em V01 e V03; alternativa é o callback da imagem do gancho. Sem CTA e sem cartela.', [
    ROSTO('A', True, 'Fecha no rosto com a frase-tese, sem CTA e sem cartela.'),
    op('B', 'Callback: a foto da feira volta', 'P06 · cena de corte', ['V03-A30'],
       'A 1ª foto da Bauma (trecho 2) volta em cartão, agora sozinha, durante a frase final.',
       'Corte seco sem estalo; aproximação lento-rápido-lento e parada curta no fim.'),
    op('C', 'Dois recortes lado a lado: você × eles', 'P16 · cena de corte', ['V05-A52'],
       'Bandeira do Brasil em “para você” e bandeira da China em “para eles”, como recortes sobre a mesa.',
       'Uma entrada antes de cada palavra; aproximação forte no fim.'),
])

B.sort(key=lambda b: b[0])
beats = []
for n, (i0, tipo, visto, ops, nota) in enumerate(B, 1):
    i1 = B[n][0] if n < len(B) else len(ws)
    ini = 0 if n == 1 else max(0, t(i0) - 42)
    fim = DUR if n == len(B) else max(0, t(i1) - 42)
    d = {'n': n, 'ini': ini, 'fim': fim, 'tipo': tipo, 'fala': ' '.join(w['palavra'] for w in ws[i0:i1]), 'visto': visto, 'opcoes': ops}
    if nota: d['nota_sug'] = nota
    beats.append(d)

out = {
    'titulo': 'Bauma China e a XCMG de olho no Brasil',
    'clipe': '../02-corte/clipe-limpo.mp4',
    'fonte': 'IMG_6995.MOV (2160x3840, 60 fps, HDR, 127,3 s) → corte limpo 1080x1920, ' + f'{DUR/1000:.1f}'.replace('.', ',') + ' s, 23,976 fps',
    'estilo': 'Estilo Curiosidades (referência @fineasjackson)',
    'duracao_ms': DUR,
    'referencia': {'rosto_pct': [14, 21], 'cortes_10s': [2.1, 2.6]},
    'perfil_padrao': 'V03', 'rodada': 1, 'beats': beats,
}
json.dump(out, open(os.path.join(AQUI, 'beats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
rosto = sum(b['fim'] - b['ini'] for b in beats if next(o for o in b['opcoes'] if o['sug'])['tipo'] == 'rosto')
print(len(beats), 'beats ·', DUR, 'ms · rosto nas sugestões:', round(100 * rosto / DUR, 1), '%')
for b in beats: print(b['n'], b['ini'], b['fim'], round((b['fim'] - b['ini']) / 1000, 2), 's ·', b['fala'][:60])
