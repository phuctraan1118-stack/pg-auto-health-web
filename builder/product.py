import json
from html import escape

from website_copy import ROOT, fragment

COPY = json.loads((ROOT / 'product-copy.json').read_text())
TRANSLATIONS = json.loads((ROOT / 'product-locales.json').read_text())
FEATURES = ('obd', 'trips', 'tires', 'sos', 'account', 'screen')


def show_product(doc, locale):
    words = dict(zip(COPY['keys'], COPY.get(locale) or TRANSLATIONS[locale], strict=True))
    copy = {key: escape(value) for key, value in words.items()}
    signs = ''.join(
        f'''<li class="road-preview__alert">
          <img src="/assets/img/features/{image}.png" width="48" height="48" alt="">
          <span>{copy[key]}<strong dir="ltr">{distance} m</strong></span>
        </li>'''
        for image, key, distance in (('w_209', 'signals', 170), ('w_227', 'works', 420))
    )
    tiles = ''.join(
        f'<article class="product-card"><h3>{copy[key]}</h3><p>{copy[key + "_body"]}</p></article>'
        for key in FEATURES
    )
    content = fragment(f'''
      <section id="tinh-nang" class="section product" aria-labelledby="product-heading">
        <div class="wrap">
          <h2 id="product-heading">{copy['heading']}</h2>
          <div class="product__highlights">
            <article class="product-card product-card--highlight">
              <h3>{copy['road']}</h3>
              <p>{copy['road_body']}</p>
              <p class="product-card__platform" dir="ltr">OpenFreeMap · 2D / 3D · iPhone</p>
              <figure class="product-figure">
                <div class="road-preview">
                  <div class="road-preview__gauges">
                    <div class="road-readout">
                      <strong class="road-readout__sign">60</strong><span>{copy['limit']}</span>
                    </div>
                    <div class="road-readout">
                      <strong class="road-readout__speed">55</strong><span dir="ltr">km/h</span>
                    </div>
                  </div>
                  <ul class="road-preview__alerts">{signs}</ul>
                </div>
                <figcaption>{copy['preview']}</figcaption>
              </figure>
              <p class="product-card__note">{copy['road_note']}</p>
            </article>
            <article class="product-card product-card--highlight">
              <h3>{copy['logbook']}</h3>
              <p>{copy['logbook_body']}</p>
              <figure class="product-figure">
                <img class="product-figure__logbook" src="/assets/img/features/logbook.png" width="1080"
                     height="2400" loading="lazy" alt="{copy['logbook_image']}">
                <figcaption>{copy['preview']}</figcaption>
              </figure>
            </article>
          </div>
          <div class="product__grid">{tiles}</div>
        </div>
      </section>
    ''').section
    diagnostics = doc.select_one('#tinh-nang')
    diagnostics['id'] = 'thong-so-obd'
    diagnostics.select_one('h2').string = words['obd_heading']
    diagnostics.select_one('.kicker').decompose()
    doc.select_one('.marquee').insert_after(content)

    changes = {
        '.hero .lead': 'lead',
        '.statement .facts > div:last-of-type dt': 'demo',
        '.statement .facts > div:last-of-type dd': 'fuel_types',
        '.plan--pro .trial': 'trial',
        '.plan--pro .plan__price': 'plans',
        '.plan--pro .plan__terms': 'price_note',
        '.plan--pro .plan__for': 'pro_for',
        '#cua-so-noi h2': 'overlay',
    }
    for selector, key in changes.items():
        doc.select_one(selector).string = words[key]
    price = doc.select_one('.plan--pro .plan__price')
    if price.string.endswith('/tháng'):
        amount = price.string[:-len('/tháng')]
        price.string = amount
        small = doc.new_tag('small')
        small.string = '/tháng'
        price.append(small)
    doc.select_one('#cua-so-noi .kicker').string = 'Android · PRO'
    doc.select_one('.plan--pro li:nth-of-type(8)').append(' · Android')
    doc.head.append(doc.new_tag('link', rel='stylesheet', href='/assets/product.css?v=1'))

