"""LPs da GRAM (isenção de IR para PMs e bombeiros do RJ), uma por município. Chamado por gerar.py."""
import html, json, re, shutil, urllib.parse
from pathlib import Path
R = Path(__file__).parent; M = R/'modelo'; DOM = 'ricardosilvaadvocacia.com.br'
ESC = 'Rua 18-B, 45, Vila Santa Cecília, Volta Redonda'
ONL = 'Atendimento online, por WhatsApp e videochamada. O contracheque e os documentos vão por foto ou PDF, e o processo é eletrônico.'
C = {
 'voltaredonda': ('Volta Redonda','em','28º BPM','O 28º BPM tem sede em Volta Redonda e cobre também Barra Mansa e Pinheiral. Quem serve aqui pode tratar do assunto pessoalmente, sem viajar até a capital.', f'Atendimento no escritório ({ESC}) ou por WhatsApp e videochamada.', ['Volta Redonda','Barra Mansa','Pinheiral']),
 'barramansa': ('Barra Mansa','em','28º BPM','Barra Mansa faz parte da área do 28º BPM, que tem sede em Volta Redonda. O escritório fica na cidade vizinha, e a escala de serviço não atrapalha: a conversa começa pelo WhatsApp.', f'Atendimento por WhatsApp e videochamada, ou no escritório em Volta Redonda ({ESC}).', ['Barra Mansa','Volta Redonda','Rio Claro']),
 'resende': ('Resende','em','37º BPM','O 37º BPM cobre Resende, Itatiaia, Porto Real e Quatis. Se você serve ou mora em qualquer uma dessas cidades, a orientação é a mesma e não exige deslocamento.', ONL, ['Resende','Itatiaia','Porto Real','Quatis']),
 'niteroi': ('Niterói','em','12º BPM','O 12º BPM atende Niterói e Maricá. A cidade reúne militares que moram de um lado da Baía e servem do outro: o que importa para a análise é o contracheque, não o batalhão de lotação.', ONL, ['Niterói','Maricá']),
 'saogoncalo': ('São Gonçalo','em','7º BPM','O 7º BPM é dedicado ao município de São Gonçalo. Para quem vive em escala e serviço extra, o caso pode ser conduzido inteiramente à distância, no horário em que você puder responder.', ONL, ['São Gonçalo','Itaboraí']),
 'duquedecaxias': ('Duque de Caxias','em','15º BPM','O 15º BPM cobre Duque de Caxias, incluindo Campos Elíseos, Imbariê, Santa Cruz da Serra e Xerém. Também são atendidos militares que moram em Caxias e servem na capital ou em outro ponto da Baixada.', ONL, ['Duque de Caxias','São João de Meriti','Magé']),
 'novaiguacu': ('Nova Iguaçu','em','20º BPM','O 20º BPM cobre Nova Iguaçu, Mesquita e Nilópolis. Militares dessas três cidades têm a mesma gratificação no contracheque e a mesma discussão sobre o desconto.', ONL, ['Nova Iguaçu','Mesquita','Nilópolis']),
 'riodejaneiro': ('Rio de Janeiro','no','batalhões da capital','A capital concentra os batalhões de área, as unidades especiais e os órgãos de comando. Não importa se você está na rua, no expediente ou em unidade especial: a GRAM é da carreira, e a análise parte do contracheque.', ONL, ['Rio de Janeiro','Região Metropolitana do Rio']),
}
W='5524998678919'
def e(s): return html.escape(s,quote=True)

def faq(cid,prep,at):
    return [
 ('A isenção é automática?','Não. O Estado desconta o imposto e, em regra, só para de descontar por ordem judicial. É preciso entrar com ação individual e demonstrar o desconto com os contracheques.'),
 ('A Justiça do Rio decide a favor dos militares?','Há muitas decisões favoráveis no TJRJ, e um enunciado do próprio tribunal afirma que a GRAM não gera imposto de renda. Mas houve decisões em sentido contrário em turmas recursais, e o enunciado orienta, sem obrigar todos os juízes. Por isso nenhum advogado sério promete o resultado.'),
 ('Quanto posso receber de volta?','Depende da sua remuneração, do valor da GRAM, do período e das suas declarações de imposto de renda. O que já voltou para você na restituição anual é descontado da conta. A calculadora desta página dá apenas uma ordem de grandeza.'),
 ('O desconto pode parar antes do fim do processo?','É possível pedir uma liminar para suspender o desconto logo no início. O juiz decide caso a caso. Se a liminar for revertida depois, o imposto que deixou de ser descontado pode ser cobrado.'),
 ('Estou na reserva ou sou pensionista. Tenho direito?','Depende de quando e como a gratificação entrou nos proventos. O entendimento divulgado pelo TJRJ é que a GRAM não é devida a quem já estava na reserva quando ela foi criada, nem aos pensionistas desses militares. Quem recebe a verba e sofre o desconto deve ter a situação analisada.'),
 ('Policial civil e policial penal entram?','Não nesta tese. A GRAM é da carreira militar estadual: Polícia Militar e Corpo de Bombeiros Militar.'),
 ('Entrar com a ação pode me prejudicar na corporação?','Ir à Justiça é um direito garantido pela Constituição, e a discussão é contra o Estado, sobre um tributo. Se tiver receio por alguma situação específica, conte na primeira conversa.'),
 ('Quanto custa?','Os honorários são combinados por escrito, em contrato, antes de qualquer passo, conforme as regras da OAB. Custas e riscos também são explicados antes de você decidir.'),
 (f'Preciso ir ao escritório? Moro {prep} {cid}.', at),
    ]

def render(slug,pub,hoje,medicao,svg):
    cid,prep,bpm,local,at,areas=C[slug]; host=f'impostoderendagram{slug}.{DOM}'; url=f'https://{host}/'; em=f'{prep} {cid}'
    titulo=f'IR sobre a GRAM {em}: Restituição para PM e Bombeiro'
    desc=f'PM ou bombeiro militar {em}? Entenda a isenção de imposto de renda sobre a GRAM, simule a restituição dos últimos 5 anos e fale com o advogado no WhatsApp.'
    kw=f'GRAM imposto de renda {cid}, isenção imposto de renda GRAM, restituição GRAM PMERJ, GRAM CBMERJ, isenção imposto de renda policial militar RJ, advogado policial militar {cid}, imposto de renda bombeiro militar RJ, gratificação de risco da atividade militar'
    wa='https://wa.me/'+W+'?text='+urllib.parse.quote(f'Olá, Dr. Ricardo. Sou militar estadual, moro {em}, e quero entender o desconto de imposto de renda sobre a minha GRAM.')
    b=lambda t,c='btn': f'<a class="{c}" href="{wa}" rel="noopener">{t}</a>'
    F=faq(cid,prep,at)
    cards=lambda L,c='card': ''.join(f'<div class="{c}"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t,p in L)
    ul=lambda t,L: f'<div class="card"><h3>{e(t)}</h3><ul>'+''.join(f'<li>{e(i)}</li>' for i in L)+'</ul></div>'
    ld=[{'@context':'https://schema.org','@type':'LegalService','name':'Ricardo Silva Advocacia','url':url,'image':url+'og.png','telephone':'+55 24 99867-8919','areaServed':areas,'address':{'@type':'PostalAddress','streetAddress':'Rua 18-B, 45, Vila Santa Cecília','addressLocality':'Volta Redonda','addressRegion':'RJ','addressCountry':'BR'},'knowsAbout':['Direito Tributário','Gratificação de Risco da Atividade Militar (GRAM)','Restituição de imposto de renda'],'description':desc},
        {'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in F]}]
    calc=(M/'gram-calc.js').read_text(encoding='utf-8')
    pg=f'''<!DOCTYPE html>
<html lang="pt-BR"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}"><meta name="keywords" content="{e(kw)}">
<meta name="robots" content="index, follow, max-image-preview:large"><link rel="canonical" href="{url}">
<meta name="theme-color" content="#0D1B2A"><meta name="geo.region" content="BR-RJ"><meta name="geo.placename" content="{e(cid)}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="author" content="Ricardo José de Souza e Silva"><meta name="publisher" content="Ricardo Silva Advocacia">
<meta property="og:site_name" content="Ricardo Silva Advocacia"><meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:locale" content="pt_BR"><meta property="og:type" content="website"><meta property="og:image" content="{url}og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<style>{(M/'estilo.css').read_text(encoding='utf-8')}{(M/'gram.css').read_text(encoding='utf-8')}</style>
<script type="application/ld+json">{json.dumps(ld[0],ensure_ascii=False)}</script><script type="application/ld+json">{json.dumps(ld[1],ensure_ascii=False)}</script>
</head><body>
<header><div class="wrap"><div class="brand">Ricardo Silva Advocacia<small>Direito Tributário · {e(cid)}</small></div>{b('WhatsApp','btn sm')}</div></header>
<main>
<div class="hero"><div class="wrap duo">
 <div>
  <p class="kick">Policiais e bombeiros militares do RJ</p>
  <h1>Isenção de Imposto de Renda sobre a GRAM <span>{e(em)}</span></h1>
  <p>A GRAM compensa o risco da sua vida. Mesmo assim, o Estado desconta imposto de renda sobre ela todos os meses. Muitas decisões do Tribunal de Justiça do Rio reconhecem que esse desconto é indevido e mandam devolver o que foi retido.</p>
  <ul class="tick"><li>Pedido para <b>parar o desconto</b> no contracheque</li><li>Cobrança do que foi retido nos <b>últimos 5 anos</b>, com correção</li><li>Processo eletrônico, sem precisar sair da escala</li></ul>
  {b(svg+' Falar com o advogado')}
  <p class="proof">Avaliação 5 estrelas no Google · Mais de 25 anos de advocacia</p>
 </div>
 <form id="g" class="sim" novalidate>
  <h2>Quanto de imposto sai da sua GRAM?</h2>
  <p>Pegue o contracheque. Leva menos de um minuto.</p>
  <label for="g-sit">Sua situação<select id="g-sit"><option value="ativa">Na ativa</option><option value="reserva22">Reserva ou reforma a partir de 2022</option><option value="reserva21">Reserva ou reforma até 2021</option><option value="pens">Pensionista</option></select></label>
  <label for="g-br">Total bruto tributável (R$)<input id="g-br" inputmode="decimal" placeholder="Ex.: 9.500,00" autocomplete="off"></label>
  <label for="g-gr">Valor da GRAM (R$)<input id="g-gr" inputmode="decimal" placeholder="Ex.: 3.200,00" autocomplete="off"></label>
  <label for="g-de">Recebe a GRAM desde<select id="g-de"><option value="202201">2022</option><option value="202301">2023</option><option value="202401">2024</option><option value="202501">2025</option><option value="202601">2026</option></select></label>
  <button class="btn" type="submit">Ver a estimativa</button>
  <p class="erro" id="g-er" role="alert" hidden></p>
  <div id="g-res" aria-live="polite" hidden>
   <dl><div><dt>Imposto por mês sobre a GRAM</dt><dd id="g-mes"></dd></div><div class="big"><dt id="g-lbl">Estimativa do período</dt><dd id="g-tot"></dd></div></dl>
   <p class="obs" id="g-obs"></p>
   <a class="btn" id="g-wa" href="{wa}" rel="noopener">{svg} Enviar para o advogado conferir</a>
  </div>
  <p class="obs">Os números ficam no seu aparelho e só são enviados se você tocar no botão do WhatsApp.</p>
 </form>
</div></div>

<section><div class="wrap">
 <h2>Abra o contracheque e confira duas linhas</h2>
 <div class="duo">
  <div>
   <p class="lead">Se a sua GRAM está somada à base do imposto de renda, você paga imposto sobre a compensação pelo risco. A gratificação é de 62,5% sobre a soma do soldo, da habilitação profissional e do regime especial de trabalho. É uma das maiores verbas do contracheque, e por isso o desconto pesa.</p>
   <p class="lead">Como o imposto é progressivo, a GRAM ainda pode empurrar a sua renda para uma faixa mais alta.</p>
   {b('Mandar meu contracheque')}
  </div>
  <div class="cc" role="img" aria-label="Exemplo ilustrativo de contracheque com a GRAM e o imposto de renda destacados"><p class="cct">Contracheque <span>exemplo ilustrativo</span></p>
   <p><span>Soldo e demais verbas</span><i>R$ 6.300,00</i></p><p class="hi"><span>GRAM</span><i>R$ 3.200,00</i></p><p class="hi neg"><span>Imposto de renda</span><i>incide também sobre a GRAM</i></p></div>
 </div>
</div></section>

<section class="alt"><div class="wrap">
 <h2>Por que o desconto é questionado</h2>
 <div class="grid g3">{cards([('Imposto de renda é sobre ganho','A lei tributa acréscimo de patrimônio. Indenização repõe ou compensa uma perda, e por isso fica fora.'),('A GRAM compensa o risco','A lei estadual de 2021 liga a gratificação às peculiaridades da carreira e ao sacrifício da própria vida.'),('O TJRJ já se posicionou','Um enunciado do centro de estudos do tribunal afirma que a GRAM tem natureza indenizatória e não gera imposto de renda.')])}</div>
 <p class="nota"><b>O outro lado, com franqueza:</b> o Estado defende que a verba é salário, e houve decisões nesse sentido. A tese é forte, mas cada processo é decidido individualmente.</p>
</div></section>

<section><div class="wrap"><h2>O tempo conta contra quem espera</h2>
 <p class="lead">Em regra, só é possível cobrar os 5 anos anteriores à ação. A GRAM começou a ser paga em 2022. A partir de 2027, os primeiros meses começam a sair do alcance, um por um.</p>
 {b('Conferir o meu período')}
</div></section>

<section class="alt"><div class="wrap"><h2>Militares {e(em)}: como funciona o atendimento</h2>
 <div class="duo"><div><p class="lead"><b>{e(bpm[0].upper()+bpm[1:])}.</b> {e(local)}</p><p class="lead">Os bombeiros militares recebem a mesma gratificação e podem discutir o mesmo desconto.</p><p class="lead">{e(at)}</p></div>
 <div class="steps">{cards([('Você manda o contracheque','Uma foto do mais recente já permite a primeira conversa.'),('O advogado confere','Situação funcional, valor da GRAM, período e declarações de imposto de renda.'),('Você decide com tudo na mesa','Chances, riscos, custas e honorários por escrito, antes de assinar.'),('Ação contra o Estado','Pedido de liminar para parar o desconto e cobrança do que foi retido.')],'step')}</div></div>
</div></section>

<section><div class="wrap"><h2>O que separar</h2><div class="grid g3">{ul('Para começar',['Contracheque mais recente'])}{ul('Para calcular',['Contracheques ou fichas financeiras desde 2022','Declarações de imposto de renda do período'])}{ul('Para a ação',['Identidade funcional e CPF','Comprovante de residência','Ato de transferência para a reserva, se for o caso'])}</div></div></section>

<section class="alt"><div class="wrap"><h2>Quem cuida do seu caso</h2><div class="duo"><div class="card"><h3>Dr. Ricardo José de Souza e Silva</h3><p>Advogado há mais de 25 anos, com atuação em Direito Tributário, Empresarial, Imobiliário e de Família. Especialista em Direito Empresarial e Econômico pela UFJF. Foi vice-presidente da Comissão de Direito Empresarial da OAB Juiz de Fora. OAB/MG 87.506.</p></div><div class="card"><h3>O que você pode esperar</h3><ul><li>Resposta em português claro, inclusive quando a resposta é não</li><li>Conta explicada mês a mês, a partir dos seus documentos</li><li>Sigilo sobre o seu contracheque e a sua lotação</li><li>Aviso a cada movimentação do processo</li></ul></div></div></div></section>

<section><div class="wrap"><h2>Perguntas de quem está na farda</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in F)}</div></section>

<section class="cta"><div class="wrap"><h2>Um contracheque basta para começar</h2><p>Mande uma foto pelo WhatsApp e saiba se o imposto está saindo da sua GRAM e o que pode ser feito.</p>{b(svg+' Falar com o advogado')}</div></section>
</main>
<footer><div class="wrap"><p><strong>Ricardo Silva Advocacia</strong> · Dr. Ricardo José de Souza e Silva · OAB/MG 87.506</p><p>{ESC}, RJ</p><p>Conteúdo informativo, sem promessa de resultado. Não substitui a análise individual do caso. Página sem vínculo com a PMERJ, o CBMERJ ou o Governo do Estado.</p></div></footer>
<a class="btn float" href="{wa}" rel="noopener">{svg} WhatsApp</a>
<script>(()=>{{{calc}
const fl=document.querySelector('.float');new IntersectionObserver(x=>{{fl.style.visibility=x[0].isIntersecting?'hidden':'visible'}}).observe(document.getElementById('g'));
const $=i=>document.getElementById(i),n=v=>{{v=v.trim().replace(/[^\\d.,]/g,'');if(v.includes(','))v=v.replace(/\\./g,'').replace(',','.');else if(/^\\d{{1,3}}(\\.\\d{{3}})+$/.test(v))v=v.replace(/\\./g,'');return parseFloat(v)||0}},r=v=>v.toLocaleString('pt-BR',{{style:'currency',currency:'BRL',maximumFractionDigits:0}});
$('g').addEventListener('submit',ev=>{{ev.preventDefault();const br=n($('g-br').value),gr=n($('g-gr').value),s=$('g-sit').value,er=$('g-er'),q=$('g-res');er.hidden=true;q.hidden=true;
if(!br||!gr||gr>=br){{er.textContent=!br||!gr?'Preencha o total bruto e o valor da GRAM.':'A GRAM precisa ser menor que o total bruto. Confira os valores.';er.hidden=false;return}}
const x=estimar(br,gr,+$('g-de').value,new Date()),ok=s==='ativa'||s==='reserva22';
$('g-mes').textContent=r(x.mes);$('g-lbl').textContent='Imposto retido em '+x.meses+' meses, sem correção';$('g-tot').textContent=r(x.total);
$('g-obs').textContent=(ok?'':'Atenção: para quem foi para a reserva até 2021 e para pensionistas, a própria GRAM costuma ser discutida, e o entendimento do TJRJ é mais restritivo. ')+'Estimativa que supõe o mesmo contracheque em todo o período e contribuição de 10,5%. Não inclui 13º nem desconta o que já voltou na restituição anual. Não é promessa de recebimento.';
$('g-wa').href='https://wa.me/{W}?text='+encodeURIComponent('Olá, Dr. Ricardo. Simulei a minha GRAM ({cid}). Situação: '+$('g-sit').selectedOptions[0].text+'. Bruto: '+r(br)+'. GRAM: '+r(gr)+'. Estimativa: '+r(x.mes)+' por mês. Quero que confira o meu caso.');
q.hidden=false;q.scrollIntoView({{behavior:'smooth',block:'nearest'}})}})}})()</script>
{medicao}
</body></html>
'''
    d=pub/host; d.mkdir(parents=True)
    for a in ['favicon.svg','favicon.ico','apple-touch-icon.png','BingSiteAuth.xml','7b7f60cc8f242820dd54fb89885f7eba.txt']: shutil.copy(M/a,d/a)
    shutil.copy(M/'og-gram.png',d/'og.png')
    (d/'index.html').write_text(pg,encoding='utf-8')
    (d/'llms.txt').write_text(f'# {titulo}\n\n> {desc}\n\nAdvogado: Dr. Ricardo José de Souza e Silva, OAB/MG 87.506. Atendimento: {", ".join(areas)}. Contato: +55 24 99867-8919\nConteúdo informativo, sem promessa de resultado.\n\n'+'\n\n'.join(f'## {q}\n\n{a}' for q,a in F)+'\n',encoding='utf-8')
    (d/'robots.txt').write_text((M/'robots-base.txt').read_text()+f'Sitemap: {url}sitemap.xml\n')
    (d/'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>{url}</loc><lastmod>{hoje}</lastmod></url>\n</urlset>\n')
    t=re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',pg,flags=re.S)
    return host,len(re.sub(r'<[^>]+>',' ',t).split())
