from pathlib import Path
import json
import re
import shutil
from urllib.parse import urlsplit

from add_sitemap import add_sitemap
from shop import add_shop, add_shop_index
from product import show_product
from website_copy import ROOT, SOURCE, LANGS, TAGS, attributes, english_home, fragment, page, phrases, privacy_nodes

BASE = 'https://pgautohealth.com'
SITE = ROOT/'site'
LANGUAGE_FLAGS = {
    'vi': 'vn', 'en': 'us', 'es': 'es', 'pt': 'br', 'hi': 'in', 'id': 'id', 'th': 'th',
    'km': 'kh', 'ar': 'sa', 'fr': 'fr', 'de': 'de', 'ja': 'jp', 'ko': 'kr', 'zh': 'tw',
}
GEO_COPY=json.loads((ROOT/'geo-copy.json').read_text())
UI=json.loads((ROOT/'locale-ui.json').read_text())
HOME_COPY=json.loads((ROOT/'homepage-copy.json').read_text())
POLISHED=json.loads((ROOT/'polished-copy.json').read_text())
CRITICAL=json.loads((ROOT/'critical-copy.json').read_text())
FEATURES_COPY=json.loads((ROOT/'features-copy.json').read_text())  # pricing card features + hero (15/12/2026)
TERMS = (
    'Free for the first 30 days after you start using the app, then 49,000 VND a month. Cancel any time in Google Play.',
    'One-, three-, six- and twelve-month plans are charged in full each period by the App Store or Google Play. '
    'Local store price and full billing period appear before purchase. Paid plans start immediately and do not stack '
    'with the independent 30-day free trial; that trial never enrolls you automatically. Paid plans renew unless '
    'canceled in the store (cancel at least 24 hours before expiry). Cancellation retains access through the paid '
    'period. Deleting a PG account does not cancel store subscriptions; manage them in the original store. '
    'Previously purchased lifetime PRO stays valid.',
)


def url(lang, policy=False):
    return f'/{lang}/' + ('privacy.html' if policy else '')


def language_flag(lang):
    return (f'<img class="language-flag" src="/assets/flags/{LANGUAGE_FLAGS[lang]}.svg" '
            'width="24" height="18" alt="">')


def markup(lang, policy):
    options = []
    for code, (name, *_) in LANGS.items():
        current = ' aria-current="page"' if code == lang else ''
        options.append(
            f'<li><a href="{url(code, policy)}" lang="{TAGS.get(code, code)}" dir="ltr" '
            f'data-select-lang="{code}"{current}>{language_flag(code)}<span dir="auto">{name}</span></a></li>'
        )
    label=LANGS[lang][1]
    name=LANGS[lang][0]
    return fragment(f'''<details class="language-picker" data-language-picker>
      <summary dir="ltr" aria-label="{label} — {name}" title="{label}">{language_flag(lang)}
        <span class="language-current" dir="auto">{name}</span><span class="language-short" aria-hidden="true">{lang.upper()}</span>
      </summary><ul class="language-menu" aria-label="{label}">{''.join(options)}</ul></details>''').details


def translate(lang, doc):
    table=json.loads((ROOT/'translations'/f'{lang}.json').read_text())
    table.update(dict(zip(UI['keys'],UI[lang],strict=True)))
    table.update(dict(zip(TERMS,CRITICAL[lang][:2],strict=True)))
    table.update(dict(zip(HOME_COPY['keys'],HOME_COPY[lang],strict=True)))
    table.update(dict(zip(POLISHED['keys'],POLISHED[lang],strict=True)))
    table.update(POLISHED['fixes'].get(lang,{}))
    table.update(dict(zip(FEATURES_COPY['keys'],FEATURES_COPY[lang],strict=True)))
    for node,raw in list(phrases(doc)):
        value=table.get(raw)
        if value is None:
            raise ValueError(f'Missing {lang} translation for {raw!r}')
        node.replace_with(str(node).replace(raw,value,1))
    for el,key,value in attributes(doc):
        translated=table.get(value)
        if translated is None:
            raise ValueError(f'Missing {lang} translation for {value!r}')
        el[key]=translated
    for meta in doc.select('meta[name="description"]'):
        text=meta['content'];meta['content']=table.get(text,text)


def standardize(doc, lang, policy=False):
    label=TAGS.get(lang,lang)
    doc.html['lang']=label
    doc.html['dir']='rtl' if lang=='ar' else 'ltr'
    doc.html['data-locale']=lang
    doc.html['data-page']='privacy' if policy else 'home'
    for el in doc.find_all(True):
        for key in list(el.attrs):
            if key=='data-en' or key.startswith('data-en-') or key in {'data-title-en','data-desc-en'}:
                del el[key]
    for el in doc.select('[href], [src]'):
        for prop in ('href','src'):
            value=el.get(prop,'')
            if value.startswith('assets/') or value in {'share.jpg','share-brand-v5.png'}:
                el[prop]='/'+value
            if prop=='href' and el.name=='a' and not el.has_attr('data-original-policy'):
                parsed=urlsplit(value)
                if (not parsed.scheme and not parsed.netloc) or parsed.netloc=='pgautohealth.com':
                    path=parsed.path
                    if path in ('/','index.html','/index.html','privacy.html','/privacy.html'):
                        el[prop]=url(lang,path.endswith('privacy.html')) + (('#'+parsed.fragment) if parsed.fragment else '')
    canonical=doc.find('link',rel='canonical')
    if not canonical:
        canonical=doc.new_tag('link',rel='canonical');doc.head.append(canonical)
    canonical['href']=BASE+url(lang,policy)
    for code in LANGS:
        doc.head.append(doc.new_tag('link',rel='alternate',hreflang=TAGS.get(code,code),href=BASE+url(code,policy)))
    doc.head.append(doc.new_tag('link',rel='alternate',hreflang='x-default',href=BASE+('/privacy.html' if policy else '/')))
    doc.head.append(doc.new_tag('link',rel='stylesheet',href='/assets/languages.css?v=3'))
    doc.head.append(doc.new_tag('script',src='/lang.js?v=3',defer=True))
    for meta in doc.select('meta[property="og:title"],meta[name="twitter:title"]'):
        meta['content']=doc.title.get_text()
    description=doc.select_one('meta[name="description"]')
    if description:
        for meta in doc.select('meta[property="og:description"],meta[name="twitter:description"]'):
            meta['content']=description['content']
    for meta in doc.select('meta[property="og:url"]'):
        meta['content']=canonical['href']
    for meta in doc.select('meta[property="og:locale"]'):
        meta['content']={'vi':'vi_VN','en':'en_US','es':'es_ES','pt':'pt_BR','hi':'hi_IN','id':'id_ID','th':'th_TH',
                         'km':'km_KH','ar':'ar_AR','fr':'fr_FR','de':'de_DE','ja':'ja_JP','ko':'ko_KR','zh':'zh_TW'}[lang]


def home(lang):
    doc=page('index.html') if lang=='vi' else english_home()
    if lang not in ('vi','en'):
        translate(lang,doc)
    if lang in ('vi','en'):
        wording=HOME_COPY[lang]
        doc.select_one('.note').string=wording[3]
        policy_link=doc.select_one('a.link[href="privacy.html"]')
        policy_link.previous_sibling.replace_with(wording[4]+' ')
        policy_link.string=wording[5]
    for script in doc.select('script[src="lang.js"]'):
        script.decompose()
    doc.select_one('[data-lang-toggle]').replace_with(markup(lang,False))
    show_product(doc,lang)
    credit=doc.new_tag('a',href='https://db-ip.com/')
    credit.string=GEO_COPY[lang][2]
    doc.select_one('footer .legal').append(credit)
    standardize(doc,lang)
    return doc


def privacy(lang):
    doc=fragment('''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title></title><link rel="icon" href="/assets/img/pg-auto-health-favicon-v5.png" type="image/png"></head>
    <body class="privacy-page"><header class="privacy-header"><nav aria-label="PG Auto Health"><a class="privacy-home" href="/">PG Auto Health</a></nav></header>
    <main class="privacy-content" id="privacy-content"></main></body></html>''')
    main=doc.main
    nodes=privacy_nodes(lang)
    for node in nodes:
        main.append(node)
    if lang not in ('vi','en'):
        translate(lang,main)
    doc.title.string=main.h1.get_text()
    main.h1.attrs.pop('lang',None)
    main.h1['id']='privacy-title'
    main['aria-labelledby']='privacy-title'
    if lang!='vi':
        original=doc.new_tag('a',href='/vi/privacy.html',lang='vi',attrs={'data-original-policy':''})
        original.string=LANGS[lang][3]
        note=doc.new_tag('p',attrs={'class':'privacy-original'})
        if lang in CRITICAL:
            note.append(CRITICAL[lang][2]+' ')
        note.append(original)
        main.h1.insert_after(note)
    section=doc.new_tag('h2')
    section.string=GEO_COPY[lang][0]
    notice=doc.new_tag('p')
    notice.string=GEO_COPY[lang][1]+' '
    credit=doc.new_tag('a',href='https://db-ip.com/')
    credit.string=GEO_COPY[lang][2]
    notice.append(credit)
    main.h1.insert_after(notice)
    main.h1.insert_after(section)
    doc.header.a.string=LANGS[lang][2]
    doc.header.append(markup(lang,True))
    standardize(doc,lang,True)
    return doc


if __name__=='__main__':
    shutil.copytree(SOURCE/'assets',SITE/'assets',dirs_exist_ok=True)
    for filename in ('share.jpg','share-brand-v5.png'):
        shutil.copy2(SOURCE/filename,SITE/filename)
    shutil.copytree(ROOT/'flags',SITE/'assets/flags',dirs_exist_ok=True)
    shutil.copy2(ROOT/'languages.css',SITE/'assets/languages.css')
    shutil.copy2(ROOT/'lang.js',SITE/'lang.js')
    fx=SITE/'assets/fx.js'; old=fx.read_text();fx.write_text(old.replace("root.lang === 'en' ? 'en-US' : 'vi-VN'","root.lang || 'vi'"))
    for name in ('index.html', 'privacy.html'):
        (SITE/name).unlink(missing_ok=True)
    for language in LANGS:
        folder=SITE/language
        folder.mkdir(exist_ok=True)
        (folder/'index.html').write_text(str(home(language)))
        (folder/'privacy.html').write_text(str(privacy(language)))
    add_shop(SITE)
    add_sitemap(SITE)
    add_shop_index(SITE)
    print(f'Built {3*len(LANGS)} static localized pages and sitemap.xml')
