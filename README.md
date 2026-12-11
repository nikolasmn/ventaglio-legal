# ventaglio-legal
Legal pages for Ventaglio app (privacy policy, support)

## Site ventaglio.app

- `index.html` é a página em português e a **fonte** das duas versões. Os textos em inglês ficam no dicionário `T.en`, no script do próprio `index.html`.
- `en/index.html` é **gerado**. Depois de qualquer mudança no `index.html`, rode na raiz do repositório:

      python3 _tools/build-en.py

  e faça commit dos dois arquivos juntos.
- Páginas legais (`privacy*.md`, `support*.md`) usam `_layouts/default.html`, que já traz canonical, hreflang e Open Graph. Cada página precisa de `description` no front matter.
- `sitemap.xml` é escrito à mão: ao criar uma página nova, acrescente-a lá.
- Guias: Markdown em `guias/` (PT) e `en/guides/` (EN), com `layout: default`, `lang`, `type: guide`, `permalink`, `alt` (endereço da outra versão), `date` e `cta: true` no front matter. O layout cuida de hreflang, dados estruturados (Article) e da caixa da App Store no fim (`_includes/cta.html`). Ao publicar um guia novo, acrescente as duas versões no `sitemap.xml` e um link no site.
