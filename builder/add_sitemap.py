from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit
import sys
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup

BASE = 'https://pgautohealth.com'
LANGS = 'vi en es pt hi id th km ar fr de ja ko zh'.split()
TAGS = {'pt': 'pt-BR', 'zh': 'zh-Hant'}
LABELS = dict(zip(LANGS, [
    ('Sơ đồ trang web', 'Trang chủ', 'Các ngôn ngữ'),
    ('Sitemap', 'Home', 'Languages'),
    ('Mapa del sitio', 'Inicio', 'Idiomas'),
    ('Mapa do site', 'Início', 'Idiomas'),
    ('साइटमैप', 'मुखपृष्ठ', 'भाषाएँ'),
    ('Peta situs', 'Beranda', 'Bahasa'),
    ('แผนผังเว็บไซต์', 'หน้าแรก', 'ภาษา'),
    ('ផែនទីគេហទំព័រ', 'ទំព័រដើម', 'ភាសា'),
    ('خريطة الموقع', 'الرئيسية', 'اللغات'),
    ('Plan du site', 'Accueil', 'Langues'),
    ('Sitemap', 'Startseite', 'Sprachen'),
    ('サイトマップ', 'ホーム', '言語'),
    ('사이트맵', '홈', '언어'),
    ('網站地圖', '首頁', '語言'),
]))
NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'
XHTML = 'http://www.w3.org/1999/xhtml'
ET.register_namespace('', NS)
ET.register_namespace('xhtml', XHTML)


def add_sitemap(site):
    site = Path(site)
    for lang in LANGS:
        home_path = site / lang / 'index.html'
        home = BeautifulSoup(home_path.read_text(), 'html.parser')
        title, home_title, languages_title = LABELS[lang]
        doc = BeautifulSoup('<!DOCTYPE html><html><head></head><body></body></html>', 'html.parser')
        doc.html.attrs = dict(home.html.attrs)
        doc.html['data-page'] = 'sitemap'
        for element in home.head.contents:
            if getattr(element, 'name', None) == 'script':
                continue
            if getattr(element, 'name', None) == 'link' and 'alternate' in element.get('rel', []):
                continue
            doc.head.append(deepcopy(element))
        doc.title.string = title + ' – PG Auto Health'
        canonical = doc.select_one('link[rel=canonical]')
        canonical['href'] = f'{BASE}/{lang}/sitemap.html'
        for prop in ('name', 'property'):
            for meta in doc.head.find_all('meta', attrs={prop: True}):
                if meta[prop] in ('description', 'og:title', 'og:description'):
                    meta['content'] = title + ' – PG Auto Health'
        for code in LANGS:
            doc.head.append(doc.new_tag('link', rel='alternate',
                hreflang=TAGS.get(code, code), href=f'{BASE}/{code}/sitemap.html'))
        doc.head.append(doc.new_tag('link', rel='alternate', hreflang='x-default',
                                  href=f'{BASE}/en/sitemap.html'))
        css = doc.new_tag('link', rel='stylesheet', href='/assets/sitemap.css')
        doc.head.append(css)
        header = deepcopy(home.header)
        for anchor in header.select('a[href^="#"]'):
            anchor['href'] = f'/{lang}/' + anchor['href']
        for anchor in header.select('[data-select-lang]'):
            anchor['href'] = f'/{anchor["data-select-lang"]}/sitemap.html'
        # The compact sitemap uses the desktop navigation at all widths.
        for button in header.select('button.menu'):
            button.decompose()
        doc.body.append(header)
        main = doc.new_tag('main', id='top', attrs={'class': 'wrap sitemap-page'})
        heading = doc.new_tag('h1')
        heading.string = title
        main.append(heading)
        nav = doc.new_tag('nav', attrs={'aria-label': title})
        listing = doc.new_tag('ul', attrs={'class': 'sitemap-links'})
        routes = [(f'/{lang}/', home_title)]
        ids = ('tinh-nang', 'bao-duong', 'thong-so-obd', 'cua-so-noi', 'bat-dau', 'gia', 'hoi-dap', 'tai-app')
        for section_id in ids:
            section = home.find(id=section_id)
            if section:
                caption = section.find(['h2', 'h3'])
                if caption:
                    routes.append((f'/{lang}/#{section_id}', caption.get_text(' ', strip=True)))
        privacy_doc = BeautifulSoup((site/lang/'privacy.html').read_text(), 'html.parser')
        routes.append((f'/{lang}/privacy.html', privacy_doc.h1.get_text(' ', strip=True)))
        for href, label in routes:
            li = doc.new_tag('li')
            anchor = doc.new_tag('a', href=href)
            anchor.string = label
            li.append(anchor)
            listing.append(li)
        nav.append(listing)
        main.append(nav)
        h2 = doc.new_tag('h2')
        h2.string = languages_title
        main.append(h2)
        language_list = doc.new_tag('ul', attrs={'class': 'sitemap-languages'})
        for entry in home.select('[data-language-picker] li'):
            li = deepcopy(entry)
            anchor = li.a
            anchor['href'] = f'/{anchor["data-select-lang"]}/sitemap.html'
            language_list.append(li)
        main.append(language_list)
        doc.body.append(main)
        footer = doc.new_tag('footer', attrs={'class': 'wrap sitemap-footer'})
        footer.string = '© 2026 Phạm Gia · PG Auto Health'
        doc.body.append(footer)
        doc.body.append(doc.new_tag('script', src='/lang.js?v=3', defer=''))
        (site/lang/'sitemap.html').write_text(str(doc))
        for page in ('index.html', 'privacy.html'):
            path = site/lang/page
            content = path.read_text()
            if f'href="/{lang}/sitemap.html"' in content:
                continue
            if page == 'index.html':
                marker = '</div>\n<div class="legal">'
                assert marker in content, path
                content = content.replace(marker, f'<a href="/{lang}/sitemap.html">{title}</a>' + marker, 1)
            else:
                content = content.replace('</body>', f'<footer class="wrap" style="padding:24px"><a href="/{lang}/sitemap.html">{title}</a></footer></body>')
            path.write_text(content)
    (site/'sitemap.html').write_bytes((site/'vi/sitemap.html').read_bytes())
    (site/'index.html').write_bytes((site/'vi/index.html').read_bytes())
    (site/'privacy.html').write_bytes((site/'vi/privacy.html').read_bytes())
    (site/'assets/sitemap.css').write_text("""
.sitemap-page{padding-block:clamp(110px,15vw,160px) 64px;max-width:1000px}
.sitemap-page h1{font-size:clamp(36px,6vw,60px);letter-spacing:-.04em;margin:0 0 36px}
.sitemap-page h2{font-size:24px;margin:48px 0 20px}
.sitemap-links,.sitemap-languages{list-style:none;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.sitemap-links a,.sitemap-languages a{display:flex;align-items:center;gap:12px;min-height:60px;padding:16px 20px;border:1px solid var(--line-2);border-radius:14px;background:var(--panel);color:var(--ink);text-decoration:none}
.sitemap-links a:hover,.sitemap-languages a:hover{border-color:var(--teal);color:var(--teal)}
.sitemap-page a:focus-visible{outline:2px solid var(--teal);outline-offset:3px}
.sitemap-languages img{width:24px;height:18px;object-fit:contain}
.sitemap-footer{padding-block:24px;color:var(--mute);border-top:1px solid var(--line)}
@media(max-width:600px){.sitemap-links,.sitemap-languages{grid-template-columns:1fr}.sitemap-page{padding-top:110px}}
""".strip() + '\n')
    root = ET.Element(f'{{{NS}}}urlset')
    for suffix in ('', 'privacy.html', 'sitemap.html'):
        for lang in LANGS:
            url = ET.SubElement(root, f'{{{NS}}}url')
            ET.SubElement(url, f'{{{NS}}}loc').text = f'{BASE}/{lang}/{suffix}'
            for code in LANGS:
                ET.SubElement(url, f'{{{XHTML}}}link', rel='alternate',
                              hreflang=TAGS.get(code, code), href=f'{BASE}/{code}/{suffix}')
            ET.SubElement(url, f'{{{XHTML}}}link', rel='alternate',
                          hreflang='x-default', href=f'{BASE}/en/{suffix}')
    ET.indent(root)
    ET.ElementTree(root).write(site/'sitemap.xml', encoding='utf-8', xml_declaration=True)
    (site/'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: https://pgautohealth.com/sitemap.xml\n')


if __name__ == '__main__':
    add_sitemap(sys.argv[1])
