"""Paging of the admin's lists: 25 rows a page, the page number in the address."""
import html

SIZE = 25


def asked(query):
    """The page in the address, from 1, or None."""
    n = query.get('page') or ''
    return int(n) if n.isascii() and n.isdigit() and len(n) < 6 and int(n) else None


def last_page(total):
    return max(1, -(-total // SIZE))


def cut(rows, query, is_open=None):
    """(rows of the page, page). Without a page in the address: the page that holds the opened row, else the first."""
    page = asked(query)
    if page is None:
        page = next((i // SIZE + 1 for i, r in enumerate(rows) if is_open(r)), 1) if is_open else 1
    page = min(page, last_page(len(rows)))
    return rows[(page - 1) * SIZE:page * SIZE], page


def bar(page, total, noun, link):
    """Row under a list. link(page) gives an unescaped address."""
    if not total:
        return ''
    last = last_page(total)
    text = f'{(page - 1) * SIZE + 1} đến {min(page * SIZE, total)} trong {total} {noun}' if last > 1 else f'{total} {noun}'
    if last == 1:
        return f'<div class="pages"><span>{text}</span></div>'
    step = lambda n, label, rel: (f'<a href="{html.escape(link(n))}" rel="{rel}">{label}</a>' if 1 <= n <= last else f'<span class="off">{label}</span>')
    items, before = [], 0
    for n in sorted({1, last, *range(max(1, page - 1), min(last, page + 1) + 1)}):
        if n - before > 1:
            items.append('<span class="gap">…</span>')
        items.append(f'<b aria-current="page">{n}</b>' if n == page else f'<a href="{html.escape(link(n))}" aria-label="Trang {n}">{n}</a>')
        before = n
    return (f'<div class="pages"><span>{text}</span><div role="navigation" aria-label="Phân trang">{step(page - 1, "Trước", "prev")}'
            f'{"".join(items)}{step(page + 1, "Sau", "next")}</div></div>')
