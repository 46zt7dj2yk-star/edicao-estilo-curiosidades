#!/usr/bin/env python3
"""Gera painel-publicado.html a partir de plano-de-edicao.html: troca o caminho do clipe pela cópia leve e, como a versão
pública da skill não traz miniaturas dos reels, desenha um ESQUEMA da forma de cada opção (desenho próprio, por princípio).
Uso: python3 publica.py   (de dentro de 03-plano/)"""
import re, os
AQUI = os.path.dirname(os.path.abspath(__file__))
h = open(os.path.join(AQUI, 'plano-de-edicao.html'), encoding='utf-8').read()
h = h.replace('"clipe": "../02-corte/clipe-limpo.mp4"', '"clipe": "clipe-painel.mp4"')
h = h.replace('prints reais do Claude, logos oficiais, documentos reais', 'fotos reais da feira e das máquinas, logos oficiais, documentos reais')
h = h.replace('A miniatura é um quadro do reel de referência: mostra a <b>forma</b> (composição, tratamento, movimento). Clique para abrir a medida dessa referência.',
              'O desenho de cada opção é um <b>esquema da forma</b> (composição e movimento), feito por mim a partir da medida da referência; não é um quadro do reel. O link “Ref” abre a medida completa.')
h = h.replace('(a miniatura mostra só a forma)', '(abre a medida da referência)')

CSS = ('.thumbs img[src=""]{display:none}.pf .thumbs button{height:40px!important;aspect-ratio:auto!important;width:100%;background:#181816!important;border:1px dashed var(--line)!important}'
       '.pf .thumbs span{position:static!important;background:none!important;color:var(--mut)!important;font-size:12px!important}'
       '.esq{display:flex;flex-direction:column;align-items:center;gap:6px;background:#101010;border-radius:8px;padding:10px 8px 6px}'
       '.esq svg{height:270px;aspect-ratio:9/16;border-radius:6px;display:block}.esq small{color:var(--mut);font-size:11px;text-align:center}')
h = h.replace('</style>', CSS + '</style>')

JS = r"""
function esq(o){
  const P=(o.cat.match(/P\d\d/g)||[]), tem=p=>P.includes(p), rosto=o.tipo==='rosto'||o.tipo==='overlay';
  const mesa='<defs><radialGradient id="g" cx="50%" cy="38%" r="75%"><stop offset="0" stop-color="#2a2623"/><stop offset="1" stop-color="#0f0d0c"/></radialGradient></defs><rect width="180" height="320" fill="url(#g)"/>';
  const foto=(x,y,w,h,r,c)=>`<g transform="rotate(${r} ${x+w/2} ${y+h/2})"><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#efe9dc"/><rect x="${x+3}" y="${y+3}" width="${w-6}" height="${h-6}" fill="${c||'#7d8791'}"/><path d="M${x+3} ${y+h-3} l${w*.3} ${-h*.35} l${w*.2} ${h*.18} l${w*.18} ${-h*.25} L${x+w-3} ${y+h-3}z" fill="#59636d"/></g>`;
  const etq=(x,y,t)=>`<g transform="rotate(-2 ${x} ${y})"><rect x="${x}" y="${y}" width="${t.length*6.2+12}" height="15" fill="#d9c4ad"/><text x="${x+6}" y="${y+11}" font-size="9" font-weight="700" fill="#1b1612" font-family="Arial">${t}</text></g>`;
  const seta=(x1,y1,x2,y2)=>`<path d="M${x1} ${y1} L${x2} ${y2}" stroke="#9cc7e6" stroke-width="2" fill="none" marker-end="url(#s)"/>`;
  const mk='<defs><marker id="s" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#9cc7e6"/></marker></defs>';
  const disco=(cx,cy,r)=>`<circle cx="${cx}" cy="${cy}" r="${r}" fill="#e9dfc8"/><path d="M${cx-r*.5} ${cy+r*.45} q${r*.1} ${-r} ${r*.5} ${-r*.9} q${r*.5} ${r*.1} ${r*.5} ${r*.9}z" fill="#4a5560" stroke="#fff" stroke-width="2.5"/>`;
  const rec=(x,y,s,c,r)=>`<path transform="translate(${x} ${y}) rotate(${r||0}) scale(${s})" d="M0 10 L14 0 L34 4 L40 22 L26 36 L6 32z" fill="${c}" stroke="#fff" stroke-width="${3/s}" stroke-linejoin="round"/>`;
  const elipse=(cx,cy,rx,ry)=>`<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="none" stroke="#f3e12a" stroke-width="2.5" transform="rotate(-6 ${cx} ${cy})"/>`;
  const mapa=p=>`<rect x="14" y="52" width="152" height="140" fill="#d8cfbd" transform="rotate(-1.5 90 120)"/><path d="M30 95 q18 -22 40 -8 q10 14 -4 26 q-22 10 -36 -18z M82 82 q30 -20 62 -2 q12 22 -10 36 q-30 8 -52 -34z M52 136 q16 -6 22 12 q-2 26 -16 34 q-14 -18 -6 -46z" fill="#b9ae98"/>${p}`;
  let c='';
  if(rosto){
    c='<rect width="180" height="320" fill="#b9b4a8"/><circle cx="90" cy="118" r="34" fill="#8a857b"/><path d="M28 260 q4 -86 62 -86 q58 0 62 86 v60 h-124z" fill="#3b4254"/>';
    if(tem('P03')) c+='<text x="90" y="62" text-anchor="middle" font-size="22" font-weight="800" fill="#fff" font-family="Arial">TEXTO</text><text x="90" y="86" text-anchor="middle" font-size="22" font-weight="800" fill="#fff" font-family="Arial">GRANDE</text>';
  } else {
    c=mesa+mk;
    const p=P[0]||'segue';
    if(p==='P08') c+=foto(26,52,112,84,-4)+foto(40,74,112,84,3,'#8a8f7d')+foto(30,100,116,88,-1.5,'#7d8791')+seta(160,40,138,70);
    else if(p==='P07') c='<rect width="180" height="320" fill="#6f7882"/><path d="M0 230 l50 -70 l34 36 l40 -64 l56 98 v90 h-180z" fill="#55606a"/>'+mk+seta(120,120,80,90);
    else if(p==='P13') {for(let i=0;i<12;i++)c+=foto(18+(i%3)*50,40+Math.floor(i/3)*42,44,36,(i%2?2:-2));c+=seta(70,110,30,70)+seta(110,110,150,70);}
    else if(p==='P14') { if(/[Tt]rês/.test(o.nome)) c+=disco(58,84,34)+disco(124,128,30)+disco(66,176,28); else c+=disco(90,120,58); }
    else if(p==='P16') c+=rec(34,60,1.5,'#3f8a4f',-8)+rec(92,96,1.3,'#b3402e',6)+rec(42,138,1.4,'#4a5560',3);
    else if(p==='P20') {c+='<g transform="rotate(-1.5 90 120)"><rect x="24" y="38" width="132" height="168" fill="#ece5d6"/>';for(let i=0;i<9;i++)c+=`<rect x="36" y="${54+i*16}" width="${i%3==2?70:108}" height="5" fill="#9a9384"/>`;c+='<rect x="34" y="98" width="112" height="11" fill="#f3e12a" opacity=".75"/></g>';}
    else if(p==='P21') c+='<g transform="rotate(-1 90 120)"><rect x="22" y="44" width="136" height="160" fill="#e6dccb"/><rect x="42" y="92" width="38" height="98" fill="#f3e12a"/><rect x="100" y="112" width="38" height="78" fill="#8f8776"/><text x="61" y="84" text-anchor="middle" font-size="15" font-weight="800" fill="#1b1612" font-family="Arial">51%</text><path d="M34 190 h112" stroke="#1b1612" stroke-width="2"/></g>';
    else if(p==='P22') c+=mapa('<path d="M82 82 q30 -20 62 -2 q12 22 -10 36 q-30 8 -52 -34z" fill="#f3e12a"/>')+seta(150,60,128,84);
    else if(p==='P11') c+=foto(-40,70,120,96,-2)+foto(100,70,120,96,2,'#8a8f7d')+seta(60,190,120,190);
    else if(p==='P10') c+=foto(-50,72,110,92,-3)+foto(52,66,118,98,2,'#8a8f7d')+seta(170,200,120,200);
    else if(p==='P09') c+=foto(24,48,132,100,-1.5)+foto(70,120,96,76,5,'#8a8f7d')+seta(150,215,132,190);
    else if(p==='P05') c+=foto(22,56,136,108,-1);
    else if(p==='P06') c+=foto(22,50,136,124,-2)+seta(150,36,128,58);
    else c+=foto(22,56,136,112,-1.5)+'<text x="90" y="200" text-anchor="middle" font-size="10" fill="#a09d94" font-family="Arial">a cena anterior continua</text>';
    if(tem('P05')) c+=etq(88,(p==='P14'?178:158),'ETIQUETA');
    if(tem('P19')&&p!=='P19') c+=elipse(58,160,26,30);
    if(tem('P04')) c+='<text x="96" y="70" font-size="13" font-weight="700" fill="#fff" font-family="Courier New">51 %_</text>';
    if(p!=='P09'&&tem('P09')) c+=seta(90,20,90,44);
  }
  if(!tem('P03')) c+='<rect x="42" y="'+(rosto?226:214)+'" width="96" height="14" rx="2" fill="#000" opacity=".72"/><rect x="52" y="'+(rosto?230:218)+'" width="76" height="6" fill="#f3e12a"/>';
  return '<svg viewBox="0 0 180 320" xmlns="http://www.w3.org/2000/svg">'+c+'</svg><small>esquema da forma · '+(o.refs.join(' + '))+'</small>';
}
"""
h = h.replace('function contas(){', JS + 'function contas(){', 1)
ini = h.index('${o.midia.length?`<div class="thumbs">${o.midia.map(m=>`<button type="button" data-clip="${m.clip}" data-nota="${m.nota}" title="Ver a medida da referência')
fim = h.index('a cena anterior continua</div>`}', ini) + len('a cena anterior continua</div>`}')
h = h[:ini] + '<div class="esq">${esq(o)}</div>' + h[fim:]
open(os.path.join(AQUI, 'painel-publicado.html'), 'w', encoding='utf-8').write(h)
print('ok', len(h))
