#!/usr/bin/env python3
"""Adds the ward box to the checkout page of one website release. Usage: dia_chi_web.py RELEASE_DIR

It edits the files that are live (they are ahead of this repository) and stops without
writing anything when they are not the ones it knows. The box asks /api/shop/wards; when that
fails, or when the buyer prefers, the old province list and ward field are shown instead."""
import os
import sys
from pathlib import Path

VERSION = '20261228'

BOX = r'''
  // Ward box: finds present and former names, then fills the province list and the ward field.
  const wardBox = form => {
    const byHand = ['province', 'ward'].map(k => form.elements.namedItem(k)), labels = byHand.map(e => e.closest('.f'));
    const el = (tag, props, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
    const input = el('input', {id: 'order-place', type: 'text', maxLength: 120, autocomplete: 'off', placeholder: 'Gõ tên phường/xã, tên cũ cũng được'});
    const list = el('div', {id: 'place-list', className: 'place-list', hidden: true});
    const error = el('small', {className: 'err', id: 'place-err'});
    const name = el('b'), was = el('small'), change = el('button', {type: 'button', textContent: 'Đổi'});
    const chosen = el('div', {className: 'place-chosen', hidden: true}, el('span', {}, name, was), change);
    const picked = el('input', {type: 'hidden', name: 'ward_picked', value: ''});
    const box = el('div', {className: 'f f--wide place'}, el('label', {htmlFor: 'order-place', textContent: 'Phường/Xã nhận hàng'}), input, list, chosen, error, picked);
    list.setAttribute('role', 'listbox'); list.setAttribute('aria-label', 'Phường/Xã');
    Object.entries({role: 'combobox', 'aria-autocomplete': 'list', 'aria-expanded': 'false', 'aria-controls': 'place-list', 'aria-describedby': 'place-err'}).forEach(([k, v]) => input.setAttribute(k, v));
    labels[0].before(box);
    labels.forEach(l => l.hidden = true);
    let hits = [], at = -1, timer, asked = '';
    const options = () => [...list.querySelectorAll('[role=option]')];
    const close = () => { clearTimeout(timer); asked = ''; list.hidden = true; at = -1; input.setAttribute('aria-expanded', 'false'); input.removeAttribute('aria-activedescendant'); };
    const mark = i => {
      const all = options(); if (!all.length) return;
      at = (i + all.length) % all.length;
      all.forEach((o, k) => o.setAttribute('aria-selected', String(k === at)));
      input.setAttribute('aria-activedescendant', all[at].id); all[at].scrollIntoView({block: 'nearest'});
    };
    const hand = () => { close(); box.hidden = true; picked.value = ''; labels.forEach(l => l.hidden = false); };
    const pick = h => {
      const option = [...byHand[0].options].find(o => o.value.replace(/^TP\. /, '') === h.province);
      if (!option) { hand(); byHand[1].value = h.ward; byHand[0].focus(); return; }
      byHand[0].value = option.value; byHand[1].value = h.ward; picked.value = '1';
      name.textContent = h.ward + ', ' + option.value; was.textContent = h.was ? 'Trước là ' + h.was : '';
      close(); input.hidden = true; chosen.hidden = false; error.textContent = ''; input.removeAttribute('aria-invalid');
      form.elements.namedItem('address').focus();
    };
    const show = () => {
      const other = el('button', {type: 'button', className: 'place-other', textContent: 'Không thấy? Tự ghi phường/xã'});
      other.addEventListener('click', () => { hand(); byHand[0].focus(); });
      list.replaceChildren(...hits.map((h, i) => {
        const o = el('div', {id: 'place-' + i, className: 'place-hit'}, el('b', {textContent: h.ward + ', ' + h.province}), ...(h.was ? [el('small', {textContent: 'Trước là ' + h.was})] : []));
        o.setAttribute('role', 'option'); o.addEventListener('click', () => pick(h)); return o;
      }), ...(hits.length ? [] : [el('p', {textContent: 'Chưa thấy tên này. Bạn thử gõ thêm quận/huyện hoặc tỉnh.'})]), other);
      list.hidden = false; input.setAttribute('aria-expanded', 'true'); at = -1; if (hits.length) mark(0);
    };
    const ask = () => {
      const q = input.value.trim(); clearTimeout(timer);
      if (q.length < 2) return close();
      timer = setTimeout(async () => {
        asked = q;
        try {
          const r = await fetch('/api/shop/wards?q=' + encodeURIComponent(q), {signal: AbortSignal.timeout(8000)});
          if (!r.ok) throw new Error(r.status);
          const found = await r.json(); if (asked !== q) return;
          hits = found; show();
        } catch (_) { if (asked === q) { hand(); byHand[0].focus(); } }
      }, 180);
    };
    input.addEventListener('input', ask);
    input.addEventListener('focus', () => { if (list.hidden) ask(); });
    input.addEventListener('keydown', e => {
      if (e.key === 'Enter') { e.preventDefault(); if (!list.hidden && hits[at]) pick(hits[at]); }
      else if (list.hidden) return;
      else if (e.key === 'ArrowDown') { e.preventDefault(); mark(at + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); mark(at - 1); }
      else if (e.key === 'Escape') close();
    });
    list.addEventListener('mousedown', e => e.preventDefault());
    box.addEventListener('focusout', e => { if (!box.contains(e.relatedTarget)) close(); });
    change.addEventListener('click', () => { byHand.forEach(e => e.value = ''); picked.value = ''; chosen.hidden = true; input.hidden = false; input.value = ''; input.focus(); });
    return {
      // The two hidden fields show their errors here. Returns the field to focus, or nothing.
      fail(fields) {
        if (box.hidden || !(fields.ward || fields.province)) return;
        if (!chosen.hidden) change.click();
        error.textContent = 'Chọn phường/xã trong danh sách.'; input.setAttribute('aria-invalid', 'true'); return input;
      }
    };
  };
'''

CSS = '''
.place{position:relative}.place>label{color:var(--mute)}.place input::placeholder{color:var(--mute);opacity:.8}
.place-list{position:absolute;z-index:20;inset-inline:0;top:calc(100% + 6px);max-height:min(340px,50vh);overflow:auto;overscroll-behavior:contain;padding:6px;border:1px solid var(--line-2);border-radius:14px;background:var(--panel-2);box-shadow:0 18px 44px rgba(0,0,0,.45);color:var(--ink)}
.place-hit{padding:10px 12px;border-radius:9px;cursor:pointer}.place-hit b,.place-chosen b{display:block;font-weight:600;font-size:15px;color:var(--ink)}.place-hit small,.place-chosen small{display:block;font-size:13px;color:var(--mute)}.place-chosen small:empty{display:none}
.place-hit:hover,.place-hit[aria-selected=true]{background:var(--bg-2)}.place-list p{margin:0;padding:10px 12px;font-size:14px;color:var(--mute)}
.shop .place-other{display:block;width:100%;min-height:44px;padding:8px 12px;border:0;border-top:1px solid var(--line);background:none;color:var(--teal);font:inherit;font-size:14px;text-align:start;cursor:pointer}
.place-chosen{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 8px 10px 14px;border:1px solid var(--teal);border-radius:12px;background:var(--bg-2)}
.shop .place-chosen button{flex:none;min-height:40px;padding:0 14px;border:1px solid var(--line-2);border-radius:10px;background:none;color:var(--ink);font:inherit;font-size:14px;cursor:pointer}
'''

JS = 'assets/commerce.js'
STYLE = 'assets/commerce.css'
PAGE = 'vi/thanh-toan/index.html'
EDITS = {
    JS: [
        # after a refused order the button stayed off, so the buyer could not send the corrected address
        ("      $('#review-agree').checked = false; $('#confirm-msg').hidden = true;\n",
         "      $('#review-agree').checked = false; $('#confirm-msg').hidden = true; $('#confirm-order').disabled = false;\n"),
        ("  const form = $('#order');\n", BOX + "  const form = $('#order');\n  const place = form && wardBox(form);\n"),
        ("      let first;\n", "      let first; const placeInput = place.fail(fields);\n"),
        ("      first?.focus();\n", "      if (placeInput && (!first || ['province', 'ward'].includes(first.name) || placeInput.compareDocumentPosition(first) & Node.DOCUMENT_POSITION_FOLLOWING)) first = placeInput;\n"
                                      "      first?.focus();\n"),
    ],
    PAGE: [
        ('/assets/commerce.js?v=20261224c', f'/assets/commerce.js?v={VERSION}'),
        ('/assets/commerce.css?v=20261222k', f'/assets/commerce.css?v={VERSION}'),
    ],
}


def changed(root):
    """{file: new text}. Raises when a file is not the known one."""
    out = {}
    for name, edits in EDITS.items():
        text = (root / name).read_bytes().decode()
        for old, new in edits:
            if text.count(old) != 1:
                raise SystemExit(f'{name}: không phải bản đang biết, dừng lại.')
            text = text.replace(old, new)
        out[name] = text
    css = (root / STYLE).read_bytes().decode()
    if '.place-list' in css:
        raise SystemExit(f'{STYLE}: đã có ô địa chỉ, dừng lại.')
    out[STYLE] = css.rstrip('\n') + CSS
    return out


def main():
    root = Path(sys.argv[1])
    for name, text in changed(root).items():
        part = root / (name + '.moi')            # a new file, so that a hard link to the old release stays as it is
        part.write_bytes(text.encode())
        os.chmod(part, 0o644)
        os.replace(part, root / name)
        print('đã sửa', name)


if __name__ == '__main__':
    main()
