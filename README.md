# lp-previdenciario

Landing pages isoladas de Direito Previdenciário e, em `gram.py`, de isenção de IR sobre a GRAM (militares do RJ) (sem links para o site principal, só WhatsApp).
Um Worker da Cloudflare serve todas: cada subdomínio tem a sua pasta em `public/<subdomínio>/`.
Os domínios ficam em `wrangler.jsonc` (`routes` com `custom_domain`). Lista em `hosts.txt`.

Para alterar o texto: edite `conteudo.py` e rode `python3 gerar.py`.
