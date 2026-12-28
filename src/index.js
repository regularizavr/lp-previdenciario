// Serve as LPs previdenciárias: cada subdomínio tem a sua pasta em public/<host>/.
// Páginas isoladas, sem link para o site principal (só WhatsApp).
const SEG = {
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'X-Frame-Options': 'SAMEORIGIN',
};

// As LPs da GRAM viraram uma página só no site.
const GRAM = 'https://www.ricardosilvaadvocacia.com.br/direito-tributario/isencao-imposto-de-renda-gram-policial-bombeiro-militar-rj';

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const host = url.hostname.toLowerCase();
    if (!/^[a-z0-9-]+\.ricardosilvaadvocacia\.com\.br$/.test(host) || url.pathname.includes('..')) {
      return new Response('Not found', { status: 404 });
    }
    if (host.startsWith('impostoderendagram')) return Response.redirect(GRAM, 301);
    const interno = new URL(`/${host}${url.pathname}`, url.origin);
    const resp = await env.ASSETS.fetch(new Request(interno, req));
    if (resp.status === 404) return new Response('Página não encontrada', { status: 404, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
    const r = new Response(resp.body, resp);
    for (const [k, v] of Object.entries(SEG)) r.headers.set(k, v);
    // Redirecionamentos internos do Workers Assets apontam para /<host>/...; devolve o caminho público.
    const loc = r.headers.get('Location');
    if (loc) r.headers.set('Location', loc.replace(`/${host}`, '') || '/');
    return r;
  },
};
