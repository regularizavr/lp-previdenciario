#!/usr/bin/env python3
"""Gera as 17 LPs previdenciárias em public/<host>/ e o wrangler.jsonc com os domínios."""
import html, json, re, shutil, urllib.parse
from datetime import date
from pathlib import Path
from conteudo import CIDADES, SERVICOS, LPS, BIO
import gram

RAIZ = Path(__file__).parent
PUB = RAIZ / 'public'
MODELO = RAIZ / 'modelo'
HOJE = date.today().isoformat()
DOMINIO = 'ricardosilvaadvocacia.com.br'

WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.2 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.2-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.8 0-1.4.7-2 1-2.3.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.3.5-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.1.1.6-.1 1.1Z"/></svg>'

CSS = (MODELO / 'estilo.css').read_text(encoding='utf-8')
MEDICAO = "<script>(()=>{const s=t=>{try{navigator.webdriver||navigator.sendBeacon('https://medicao.ricardosilvaadvocacia.com.br/c',JSON.stringify({t,r:document.referrer}))}catch(e){}},n=performance.getEntriesByType('navigation')[0];if(!n||n.type==='navigate')s('v');document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href*=\"wa.me\"]');if(a)s('w')},true)})()</script>"
CALC_HTML = (MODELO / 'calculadora.html').read_text(encoding='utf-8')


def esc(s):
    return html.escape(s, quote=True)


def fmt(s, c):
    return s.format(**c)


def render(serv_id, cid_id):
    s, c0 = SERVICOS[serv_id], CIDADES[cid_id]
    c = dict(c0)
    host = f"{s['prefixo']}{c['sufixo']}.{DOMINIO}"
    url = f'https://{host}/'
    f = lambda t: fmt(t, c)
    titulo, desc = f(s['titulo']), f(s['desc'])
    msg = f(s['msg'])
    wa = f"https://wa.me/{c['whats']}?text={urllib.parse.quote(msg)}"
    btn = lambda txt, cls='btn': f'<a class="{cls}" href="{wa}" rel="noopener">{txt}</a>'
    faq = [(f(q), f(a)) for q, a in s['faq']]

    ld_servico = {
        '@context': 'https://schema.org', '@type': 'LegalService', 'name': 'Ricardo Silva Advocacia',
        'url': url, 'image': url + 'og.png', 'areaServed': c['area_served'], 'telephone': c['tel'],
        'address': {'@type': 'PostalAddress', **c['regiao_endereco'], 'addressCountry': 'BR'},
        'priceRange': 'Honorários combinados em contrato', 'knowsAbout': ['Direito Previdenciário', 'INSS'],
        'description': f(s['ld_desc']),
    }
    ld_faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}

    sit = ''.join(f'<div class="card"><h3>{esc(f(t))}</h3><p>{esc(f(p))}</p></div>' for t, p in s['situacoes'])
    agi = ''.join(f'<div class="card warn"><h3>{esc(f(t))}</h3><p>{esc(f(p))}</p></div>' for t, p in s['agitacao'])
    req = ''.join('<div class="card"><h3>' + esc(t) + '</h3><ul>' + ''.join(f'<li>{esc(i)}</li>' for i in itens) + '</ul></div>' for t, itens in s['req'])
    passos = ''.join(f'<div class="step"><h3>{esc(f(t))}</h3><p>{esc(f(p))}</p></div>' for t, p in s['passos'])
    docs = ''.join('<div class="card"><h3>' + esc(t) + '</h3><ul>' + ''.join(f'<li>{esc(i)}</li>' for i in itens) + '</ul></div>' for t, itens in s['docs'])
    faqh = ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)
    calc = CALC_HTML.replace('__WHATS__', c['whats']).replace('__CIDADE__', esc(c['cidade'])) if s['calc'] else ''

    pagina = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(f(s['keywords']))}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0D1B2A">
<meta name="geo.region" content="BR-{c['uf']}">
<meta name="geo.placename" content="{esc(c['cidade'])}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="author" content="Ricardo José de Souza e Silva">
<meta name="publisher" content="Ricardo Silva Advocacia">
<meta property="og:site_name" content="Ricardo Silva Advocacia">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="pt_BR">
<meta property="og:type" content="website">
<meta property="og:image" content="{url}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld_servico, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld_faq, ensure_ascii=False)}</script>
</head>
<body>
<header><div class="wrap">
  <div class="brand">Ricardo Silva Advocacia<small>Direito Previdenciário · {esc(c['regiao'])}</small></div>
  {btn('Falar no WhatsApp', 'btn sm')}
</div></header>

<main>
<div class="hero"><div class="wrap">
  <h1>{f(s['h1'])}</h1>
  <p>{esc(f(s['hero']))}</p>
  {btn(WA_SVG + ' Falar com o advogado no WhatsApp')}
  <p class="note">Atendimento {esc(c['atendimento'])}. Conteúdo informativo, sem promessa de resultado.</p>
  <p class="proof">★★★★★ Avaliação 5 estrelas no Google · Mais de 25 anos de advocacia</p>
</div></div>

<section><div class="wrap">
  <h2>Você se reconhece em alguma destas situações?</h2>
  <div class="grid g3">{sit}</div>
</div></section>

<section class="alt"><div class="wrap">
  <h2>{esc(f(s['agitacao_titulo']))}</h2>
  <div class="grid g3">{agi}</div>
  <p class="mid">{btn('Quero que analisem o meu caso', 'btn')}</p>
</div></section>

<section><div class="wrap">
  <h2>{esc(f(s['req_titulo']))}</h2>
  <p class="sub">{esc(f(s['req_sub']))}</p>
  <div class="grid">{req}</div>
</div></section>
{calc}
<section class="alt"><div class="wrap">
  <h2>Como o seu caso é conduzido</h2>
  <div class="steps">{passos}</div>
</div></section>

<section><div class="wrap">
  <h2>Com quem você vai conversar</h2>
  <div class="bio">
    <div class="card"><h3>Dr. Ricardo José de Souza e Silva</h3><p>{esc(BIO)}</p></div>
    <div class="card"><h3>Por que isso faz diferença</h3><ul><li>Seu caso é analisado pelo advogado, não por um robô ou atendente</li><li>Você recebe a resposta em português claro, inclusive quando a resposta é não</li><li>Honorários por escrito, em contrato, antes de qualquer passo</li><li>Notícias a cada movimentação do pedido ou do processo</li></ul></div>
    <div class="card"><h3>Atendimento {esc(c['local']) if c['local'].startswith('no ') else 'em ' + esc(c['cidade'])}</h3><p>O atendimento é {esc(c['atendimento'])}. Você não precisa ter todos os documentos em mãos para a primeira conversa.</p></div>
  </div>
</div></section>

<section class="alt"><div class="wrap">
  <h2>Documentos que ajudam na análise</h2>
  <p class="sub">A lista exata depende do seu caso. Comece com o que tiver.</p>
  <div class="grid">{docs}</div>
</div></section>

<section><div class="wrap">
  <h2>Dúvidas frequentes</h2>
  {faqh}
</div></section>

<section class="cta"><div class="wrap">
  <h2>{esc(f(s['cta_titulo']))}</h2>
  <p>{esc(f(s['cta_texto']))}</p>
  {btn(WA_SVG + ' Falar com o advogado no WhatsApp')}
</div></section>
</main>

<footer><div class="wrap">
  <p><strong>Ricardo Silva Advocacia</strong> · Dr. Ricardo José de Souza e Silva · OAB/MG 87.506</p>
  <p>{esc(c['rodape'])}</p>
  <p>Este conteúdo tem caráter informativo e não constitui promessa de resultado nem substitui a análise individual do caso.</p>
</div></footer>

<a class="btn float" href="{wa}" rel="noopener">{WA_SVG} WhatsApp</a>
{MEDICAO}
</body>
</html>
'''
    llms = f'''# {titulo}

> {desc}

Página informativa de um escritório de advocacia brasileiro, em português do Brasil. Conteúdo jurídico informativo, sem promessa de resultado, conforme o Provimento 205/2021 da OAB.

## Responsável

- Advogado: Dr. Ricardo José de Souza e Silva — OAB/MG 87.506
- Escritório: Ricardo Silva Advocacia
- Atendimento: {', '.join(c['area_served'])}; {c['atendimento']}
- Contato: {c['tel']}

## Página

- [{titulo}]({url}): {f(s['ld_desc'])}

## Perguntas respondidas nesta página

''' + '\n'.join(f'- {q}' for q, _ in faq) + '''

## Observação

As respostas descrevem regras gerais da legislação brasileira na data da publicação. Cada caso depende de análise individual e nenhuma informação aqui substitui a orientação de um advogado.
'''
    pasta = PUB / host
    pasta.mkdir(parents=True, exist_ok=True)
    for arq in ['favicon.svg', 'favicon.ico', 'apple-touch-icon.png', 'og.png', 'BingSiteAuth.xml', '7b7f60cc8f242820dd54fb89885f7eba.txt']:
        shutil.copy(MODELO / arq, pasta / arq)
    pagina = ajustar(pagina, c)
    (pasta / 'index.html').write_text(pagina, encoding='utf-8')
    (pasta / 'llms.txt').write_text(ajustar(llms, c), encoding='utf-8')
    (pasta / 'robots.txt').write_text((MODELO / 'robots-base.txt').read_text() + f'Sitemap: {url}sitemap.xml\n', encoding='utf-8')
    (pasta / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url>\n    <loc>{url}</loc>\n    <lastmod>{HOJE}</lastmod>\n  </url>\n</urlset>\n', encoding='utf-8')
    texto = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', pagina, flags=re.S)
    texto = re.sub(r'<[^>]+>', ' ', texto)
    return host, len(texto.split())


def ajustar(texto, c):
    if c['cidade'] == 'Rio de Janeiro':
        texto = texto.replace('em Rio de Janeiro', 'no Rio de Janeiro').replace('atende Rio de Janeiro', 'atende o Rio de Janeiro')
    return texto


def main():
    if PUB.exists():
        shutil.rmtree(PUB)
    PUB.mkdir()
    hosts = []
    for serv, cid in LPS:
        host, palavras = render(serv, cid)
        hosts.append(host)
        print(f'{palavras:5d} palavras  {host}')
    for slug in gram.C:
        host, palavras = gram.render(slug, PUB, HOJE, MEDICAO, WA_SVG)
        hosts.append(host)
        print(f'{palavras:5d} palavras  {host}')
    (PUB / '_headers').write_text((MODELO / '_headers').read_text().replace('/llms.txt', '/*/llms.txt').replace('/robots.txt', '/*/robots.txt'), encoding='utf-8')
    wr = {
        'name': 'lp-previdenciario',
        'main': 'src/index.js',
        'compatibility_date': '2026-12-01',
        'assets': {'directory': './public', 'binding': 'ASSETS', 'run_worker_first': True},
        'routes': [{'pattern': h, 'custom_domain': True} for h in hosts],
    }
    (RAIZ / 'wrangler.jsonc').write_text(json.dumps(wr, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (RAIZ / 'hosts.txt').write_text('\n'.join(hosts) + '\n', encoding='utf-8')
    print(len(hosts), 'LPs')


if __name__ == '__main__':
    main()
