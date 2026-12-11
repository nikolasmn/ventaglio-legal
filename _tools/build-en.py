#!/usr/bin/env python3
"""Gera en/index.html a partir de index.html (versão PT, a fonte).

Rode na raiz do repositório depois de qualquer mudança no index.html:

    python3 _tools/build-en.py

Os textos em inglês vêm do dicionário T["en"] no script do próprio index.html.
O head de SEO em inglês está em SEO_EN, abaixo. Não edite en/index.html à mão.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'index.html'
OUT = ROOT / 'en' / 'index.html'

SEO_EN = '''<!-- SEO:BEGIN (EN; gerado por _tools/build-en.py) -->
<title>Ventaglio – Beach tennis app for Apple Watch</title>
<meta name="description" content="Track your beach tennis matches on Apple Watch: heart rate, effort zone, calories, distance and steps, with your match history on iPhone. Free.">
<link rel="canonical" href="https://ventaglio.app/en/">
<link rel="alternate" hreflang="pt-BR" href="https://ventaglio.app/">
<link rel="alternate" hreflang="en" href="https://ventaglio.app/en/">
<link rel="alternate" hreflang="x-default" href="https://ventaglio.app/en/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ventaglio">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="pt_BR">
<meta property="og:url" content="https://ventaglio.app/en/">
<meta property="og:title" content="Ventaglio – Beach tennis app for Apple Watch">
<meta property="og:description" content="Heart rate, calories, distance and steps for every match, live on your wrist, with your history on iPhone. Free on the App Store.">
<meta property="og:image" content="https://ventaglio.app/assets/og/og-en.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Your beach tennis game, in numbers: Ventaglio on iPhone and Apple Watch">
<meta name="twitter:card" content="summary_large_image">
<meta name="apple-itunes-app" content="app-id=6784667665, affiliate-data=pt=129021189&amp;ct=smart-banner&amp;mt=8">
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "MobileApplication",
  "name": "Ventaglio – Beach Tennis",
  "description": "Beach tennis app for Apple Watch and iPhone: heart rate, effort zone, calories, distance and steps for every match, with your history on iPhone.",
  "inLanguage": "en",
  "url": "https://ventaglio.app/en/",
  "image": "https://ventaglio.app/apple-touch-icon.png",
  "screenshot": ["https://ventaglio.app/assets/en/screen-home.jpg", "https://ventaglio.app/assets/en/screen-detail.jpg", "https://ventaglio.app/assets/en/screen-watch-live.jpg"],
  "operatingSystem": "iOS 17.0 or later; watchOS 10.0 or later",
  "applicationCategory": "HealthApplication",
  "applicationSubCategory": "Sports",
  "installUrl": "https://apps.apple.com/app/ventaglio-beach-tennis/id6784667665",
  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
  "author": {"@type": "Person", "name": "Nikolas Mesquita do Nascimento"}
}
</script>
<!-- SEO:END -->'''


def fail(msg):
    sys.exit('build-en: ' + msg)


def replace_inner_html(s, attr, key, new_inner):
    """Troca o conteúdo do elemento que tem attr="key", respeitando tags aninhadas."""
    m = re.search(r'<(\w+)\b[^>]*\s' + attr + r'="' + re.escape(key) + r'"[^>]*>', s)
    if not m:
        fail(f'{attr}="{key}" não encontrado')
    tag, start = m.group(1), m.end()
    depth, pos = 1, start
    pat = re.compile(r'<(/?)' + tag + r'\b[^>]*>')
    while depth:
        n = pat.search(s, pos)
        if not n:
            fail(f'fechamento de <{tag}> não encontrado para {key}')
        depth += -1 if n.group(1) else 1
        pos = n.end()
    end = n.start()
    return s[:start] + new_inner + s[end:], (start, end)


def main():
    s = SRC.read_text(encoding='utf-8')
    a = s.index('const T = ') + len('const T = ')
    b = s.index('\n};', a) + 2
    en = json.loads(s[a:b])['en']

    # língua do documento e head de SEO
    s = s.replace('<html lang="pt-BR">', '<html lang="en">', 1)
    i, j = s.index('<!-- SEO:BEGIN'), s.index('<!-- SEO:END -->') + len('<!-- SEO:END -->')
    s = s[:i] + SEO_EN + s[j:]

    head_end = s.index('</head>')
    script_start = s.index('<script>', head_end)
    body, tail = s[:script_start], s[script_start:]

    # textos simples, com HTML e alt
    for key in sorted(set(re.findall(r'\sdata-i18n="([^"]+)"', body))):
        if key not in en:
            fail(f'chave sem tradução: {key}')
        while True:
            m = re.search(r'(<(\w+)\b[^>]*\sdata-i18n="' + re.escape(key) + r'"[^>]*>)([^<]*)(</\2>)', body)
            if not m or m.group(3) == html.escape(en[key], quote=False):
                break
            body = body[:m.start(3)] + html.escape(en[key], quote=False) + body[m.end(3):]
    for key in sorted(set(re.findall(r'\sdata-i18n-html="([^"]+)"', body))):
        if key not in en:
            fail(f'chave sem tradução: {key}')
        body, _ = replace_inner_html(body, 'data-i18n-html', key, en[key])
    body = re.sub(r'(<img\b[^>]*\sdata-i18n-alt="([^"]+)"[^>]*>)',
                  lambda m: re.sub(r'\salt="[^"]*"', ' alt="' + html.escape(en[m.group(2)]) + '"', m.group(1)),
                  body)

    # imagens, selos e links do rodapé
    body = body.replace('/assets/pt/', '/assets/en/')
    body = body.replace('/assets/badges/app-store-pt.svg', '/assets/badges/app-store-en.svg')
    body = re.sub(r'(id="footer-privacy" href=")[^"]*', r'\g<1>' + en['footer.privacy_href'], body)
    body = re.sub(r'(id="footer-support" href=")[^"]*', r'\g<1>' + en['footer.support_href'], body)
    body = re.sub(r'(id="footer-guide" href=")[^"]*', r'\g<1>' + en['footer.guide_href'], body)

    # legenda inicial da galeria e rótulo da navegação
    body = re.sub(r'(<h3 id="ss-caption-title">)[^<]*', r'\g<1>' + html.escape(en['ss.cap0.title']), body)
    body = re.sub(r'(<p id="ss-caption-desc">)[^<]*', r'\g<1>' + html.escape(en['ss.cap0.desc']), body)
    body = body.replace('<nav aria-label="Seções">', '<nav aria-label="Sections">')

    # botão de idioma: EN ativo
    body = body.replace('class="lang-btn active" data-lang="pt" hreflang="pt-BR" lang="pt-BR" aria-current="page"',
                        'class="lang-btn" data-lang="pt" hreflang="pt-BR" lang="pt-BR"')
    body = body.replace('class="lang-btn" data-lang="en" hreflang="en" lang="en"',
                        'class="lang-btn active" data-lang="en" hreflang="en" lang="en" aria-current="page"')

    out = '<!-- GERADO por _tools/build-en.py a partir de index.html. Não edite à mão. -->\n' + body + tail
    out = out.replace('<!-- GERADO por _tools/build-en.py a partir de index.html. Não edite à mão. -->\n<!DOCTYPE html>',
                      '<!DOCTYPE html>\n<!-- GERADO por _tools/build-en.py a partir de index.html. Não edite à mão. -->', 1)

    leftovers = [w for w in ('Frequência', 'partida', 'Baixar', 'Privacidade', 'Seções') if w in out[:out.index('<script>', out.index('</head>'))]]
    if leftovers:
        fail('ainda há texto em português no corpo: ' + ', '.join(leftovers))

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(out, encoding='utf-8')
    print(f'ok: {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
