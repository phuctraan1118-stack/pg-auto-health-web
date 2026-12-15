from bs4 import BeautifulSoup, Comment, NavigableString
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'source'

LANGS = {
    'vi': ('Tiếng Việt', 'Ngôn ngữ', 'Về trang giới thiệu', 'Bản gốc tiếng Việt'),
    'en': ('English', 'Language', 'Back to the app page', 'Vietnamese original'),
    'es': ('Español', 'Idioma', 'Volver a la página de la aplicación', 'Original en vietnamita'),
    'pt': ('Português (Brasil)', 'Idioma', 'Voltar à página do aplicativo', 'Original em vietnamita'),
    'hi': ('हिन्दी', 'भाषा', 'ऐप के पेज पर वापस जाएँ', 'वियतनामी मूल पाठ'),
    'id': ('Bahasa Indonesia', 'Bahasa', 'Kembali ke halaman aplikasi', 'Versi asli bahasa Vietnam'),
    'th': ('ไทย', 'ภาษา', 'กลับไปหน้าข้อมูลแอป', 'ต้นฉบับภาษาเวียดนาม'),
    'km': ('ខ្មែរ', 'ភាសា', 'ត្រឡប់ទៅទំព័រកម្មវិធី', 'ឯកសារដើមជាភាសាវៀតណាម'),
    'ar': ('العربية', 'اللغة', 'العودة إلى صفحة التطبيق', 'النص الفيتنامي الأصلي'),
    'fr': ('Français', 'Langue', 'Retour à la page de l’application', 'Original vietnamien'),
    'de': ('Deutsch', 'Sprache', 'Zurück zur App-Seite', 'Vietnamesisches Original'),
    'ja': ('日本語', '言語', 'アプリの紹介ページに戻る', 'ベトナム語の原文'),
    'ko': ('한국어', '언어', '앱 소개 페이지로 돌아가기', '베트남어 원문'),
    'zh': ('繁體中文', '語言', '返回應用程式介紹頁', '越南文原文'),
}
TAGS = {'pt': 'pt-BR', 'zh': 'zh-Hant'}


def page(name):
    return BeautifulSoup((SOURCE / name).read_text(), 'html.parser')


def fragment(value):
    return BeautifulSoup(value,'html.parser')


def set_html(element, markup):
    element.clear()
    for child in list(fragment(markup).contents):
        element.append(child)


def english_home():
    doc = page('index.html')
    doc.title.string = doc.html['data-title-en']
    doc.find('meta',attrs={'name':'description'})['content'] = doc.html['data-desc-en']
    for el in doc.select('[data-en]'):
        set_html(el, el['data-en'])
    for el in doc.select('[data-en-aria-label]'):
        el['aria-label'] = el['data-en-aria-label']
    for el in doc.find_all(string=lambda text:text and text.strip()=='0 đ'):
        el.replace_with('0 VND')
    return doc


def privacy_nodes(language):
    doc = page('privacy.html')
    nodes = doc.find_all(['h1','h2','p'])
    assert len(nodes)==83 and nodes[16].get('id')=='english'
    if language=='vi':
        indexes=[*range(16),25,26,28,29,30,31,34,35,38,39,42,43,44,48,49,50,54,55,58,
                 60,61,62,63,68,69,70,73,74,77,78,79]
        selected=[nodes[i] for i in indexes]
        nodes[28].string="Ứng dụng hướng tới người lái xe trưởng thành từ 18 tuổi, không hướng tới trẻ em."
        nodes[29].a.string='Hỗ trợ và yêu cầu xóa tài khoản'
        return selected
    nodes[16].string='Privacy policy – PG Auto Health'
    set_html(nodes[17], 'Updated December 11, 2026 · Pham Gia Media LA Joint Stock Company · '
             '<a href="mailto:phamgiamediajsc@gmail.com">phamgiamediajsc@gmail.com</a>')
    headings=['Data on your device','OSM maps and optional speed limits','Optional sign-in and sync',
              'Backup and restore','PRO, TPMS and the lock screen','Permissions, sharing and retention','Control and deletion']
    selected=[nodes[16],nodes[17]]
    for idx,wording in enumerate(headings):
        el=doc.new_tag('h2');el.string=wording
        selected.extend([el,nodes[18+idx]])
    nodes[25].string='Android and Google Play'
    nodes[29].a.string='Support and account deletion'
    nodes[64]['id']='banner-advertising'
    nodes[28].string="For adult drivers aged 18 and over; not directed at children."
    nodes[70].contents[0].replace_with('Road data © OpenStreetMap contributors, ODbL 1.0. The processed OSM database and license are available from the PG server ')
    selected.extend(nodes[i] for i in (25,27,28,29,32,33,36,37,40,41,45,46,47,51,52,53,56,57,59,
                                     64,65,66,67,71,72,70,75,76,80,81,82))
    return selected


def phrases(doc):
    for node in doc.find_all(string=True):
        if isinstance(node,Comment) or any(p.name in {'style','script','svg'} for p in node.parents):
            continue
        text = str(node).strip()
        if text and any(ch.isalpha() for ch in text):
            yield node, text


def attributes(doc):
    for el in doc.find_all(True):
        for name in ('alt','aria-label','title','placeholder'):
            if isinstance(el.get(name),str) and el[name].strip():
                yield el,name,el[name]


def sources():
    home=english_home()
    words=[text for _,text in phrases(home)]
    words.extend(value for *_,value in attributes(home))
    words.extend(n['content'] for n in home.select('meta[name="description"],meta[property="og:title"],meta[property="og:description"]'))
    for el in privacy_nodes('en'):
        words.extend(text for _,text in phrases(el))
    return sorted({w for w in words if any(ch.isalpha() for ch in w)},key=lambda s:(len(s),s))
