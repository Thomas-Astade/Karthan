#!/usr/bin/env python3
"""Browser checks against a generated preview. --inline tests UI without HTTP navigation."""
import argparse
import functools
import http.server
import json
import os
from pathlib import Path
import threading
from urllib.parse import unquote, urljoin, urlsplit

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'


def inline_document(path):
    """Use exactly the generated document and local JS/CSS, without external requests."""
    doc = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
    for tag in doc.select('script[src]'):
        src = (path.parent / tag['src']).resolve()
        assert src.is_relative_to(DIST)
        del tag['src']
        tag.string = src.read_text(encoding='utf-8')
        if tag.has_attr('defer'):
            del tag['defer']; doc.body.append(tag.extract())
    for tag in doc.select('link[rel=stylesheet]'):
        src = (path.parent / tag['href']).resolve()
        assert src.is_relative_to(DIST)
        style = doc.new_tag('style'); style.string = src.read_text(encoding='utf-8')
        tag.replace_with(style)
    return str(doc)


def calendar_checks(page, lang, events):
    de = lang == 'de'
    rows = page.locator('#eventlist .chronicle-row')
    expect(rows).to_have_count(len(events))
    expect(page.locator('#days .day')).to_have_count(30)
    expect(page.locator('#days .rest')).to_have_count(3)
    page.locator('#year').fill('348'); page.locator('#year').press('Tab')
    page.locator('#thanksbtn').click()
    expect(page.locator('#days > div')).to_have_count(6)
    page.locator('#next').click()
    expect(page.locator('#year')).to_have_value('349')
    expect(page.locator('#monthtitle')).to_have_text(('Taumond' if de else 'Thaw Moon')+' 349')
    page.locator('#prev').click(); expect(page.locator('#days > div')).to_have_count(6)
    page.locator('#year').fill('349');page.locator('#year').press('Tab')
    expect(page.locator('#days > div')).to_have_count(5)
    # Date arithmetic, including leap day and year rollover.
    def set_date(group, year, month, day):
        page.locator(f'#{group} input').nth(1).fill(str(year))
        page.locator(f'#{group} select').select_option(str(month))
        page.locator(f'#{group} input').nth(0).fill(str(day))
    set_date('a',348,12,6);set_date('b',349,0,1)
    page.locator('#diff').click()
    expect(page.locator('#diffout')).to_have_text('1 Tage Abstand' if de else '1 days apart')
    set_date('c',348,12,6);page.locator('#offset').fill('1');page.locator('#add').click()
    expect(page.locator('#addout')).to_have_text('1. Taumond 349' if de else '1 Thaw Moon 349')
    page.locator('#offset').fill('-1');page.locator('#add').click()
    expect(page.locator('#addout')).to_have_text('5. Tage des Dankes 348' if de else '5. Days of Thanks 348')
    page.locator('#offset').fill('');page.locator('#add').click()
    expect(page.locator('#addout')).to_have_text('Bitte gültige Werte eingeben.' if de else 'Please enter valid values.')
    set_date('a',1,0,1);set_date('b',1,0,1);page.locator('#diff').click()
    expect(page.locator('#diffout')).to_have_text('0 Tage Abstand' if de else '0 days apart')
    # Filters must agree with the source JSON, not hardcoded event counts.
    page.locator('#bookfilter').select_option('2')
    expect(rows).to_have_count(sum(e['book']==2 for e in events))
    page.locator('#personfilter').select_option('Elian')
    expect(rows).to_have_count(sum(e['book']==2 and 'Elian' in e['people'] for e in events))
    page.locator('#resetfilters').click();expect(rows).to_have_count(len(events))
    page.locator('#draftdates').uncheck()
    expect(rows).to_have_count(sum(e['status'] not in ('draft','approx') for e in events))
    page.locator('#resetfilters').click()
    page.locator('#statusfilter').select_option('open')
    expect(rows).to_have_count(sum(e['status']=='open' for e in events))
    page.locator('#resetfilters').click()
    page.locator('#eventsearch').fill('xyzzy_no_matching_event');expect(rows).to_have_count(0)
    page.locator('#resetfilters').click();expect(rows).to_have_count(len(events))
    # Clicking a dated event moves the calendar; a marked day filters the chronicle.
    event=next(e for e in events if e['date'] and e['status']=='fixed')
    page.locator('#eventlist .chronicle-row button').first.click()
    y,m,d=event['date']
    expect(page.locator('#year')).to_have_value(str(y))
    cell=page.locator('#days > div').nth((0 if m==12 else 10)+d-1)
    expect(cell).to_have_class(__import__('re').compile('eventday'))
    cell.focus();cell.press('Enter')
    expect(rows).to_have_count(sum(e['date']==event['date'] for e in events))
    page.locator('#cleardate').click();expect(rows).to_have_count(len(events))


def character_checks(page):
    cards=page.locator('.character-card');shown=page.locator('.character-card:not([hidden])')
    total=cards.count();assert total>0
    expect(shown).to_have_count(total)
    expect(page.locator('.character-filters')).to_be_visible()
    page.locator('#char-search').fill('ELIAN')
    expect(shown).to_have_count(1);expect(shown.locator('h2')).to_have_text('Elian')
    page.locator('#char-search').fill('xyzzy_no_character');expect(shown).to_have_count(0)
    expect(page.locator('#char-empty')).to_be_visible()
    page.locator('#char-search').fill('');expect(shown).to_have_count(total)
    page.locator('#char-volume').select_option('2');expect(shown).to_have_count(cards.locator('xpath=self::*[contains(concat(" ",@data-volume," ")," 2 ")]').count())
    page.locator('#char-volume').select_option('')
    page.locator('#char-country').select_option('Karthan');expect(shown).to_have_count(page.locator('.character-card[data-country=Karthan]').count())
    page.locator('#char-search').fill('ELIAN');expect(shown).to_have_count(0)
    page.locator('#char-search').fill('');page.locator('#char-country').select_option('');expect(shown).to_have_count(total)


def search_checks(page, lang, inline):
    query = page.locator('#search-query')
    query.fill('Vigor')
    query.press('Enter')
    results = page.locator('#search-results li')
    assert results.count() > 0
    assert results.locator('mark').count() > 0
    if not inline:
        link = results.locator('a[href*="#"]').first
        href = link.get_attribute('href')
        assert href
        target_url = urljoin(page.url, href)
        fragment = unquote(urlsplit(target_url).fragment)
        assert fragment
        link.click()
        page.wait_for_url(target_url, wait_until='domcontentloaded')
        # Navigation may update the URL before the target DOM is complete.
        page.wait_for_function(
            '(id) => !!document.getElementById(id)', arg=fragment)
        assert page.evaluate('(id) => !!document.getElementById(id)', fragment), target_url
        page.go_back()
        query = page.locator('#search-query')
    query.fill('xyzzy_no_matching_page')
    query.press('Enter')
    expect(page.locator('#search-results li')).to_have_count(0)
    expect(page.locator('#search-status')).to_have_text('0 Treffer' if lang == 'de' else '0 results')


def expect_gazetteer_entry(page, anchor, name):
    """A fragment can address a heading directly or an empty anchor before it."""
    target = page.locator(f'[id="{anchor}"]')
    expect(target).to_have_count(1)
    heading = target.locator('xpath=self::h3 | self::a/following::h3[1]')
    expect(heading).to_have_count(1)
    expect(heading).to_contain_text(name)


def atlas_checks(page, base, lang):
    name = f'karthan-avenor-atlas-draft-{lang}.svg'
    url = base + f'{lang}/map.html#atlas'
    for width in (1640, 1280, 390):
        page.set_viewport_size({'width': width, 'height': 844})
        response = page.goto(url)
        assert response and response.ok
        frame = page.frame_locator(f'iframe[src="../images/{name}"]')
        expect(frame.locator('a.atlas-link')).to_have_count(58)
        container = page.locator(f'iframe[src="../images/{name}"]').locator('..')
        assert container.evaluate('(el) => el.scrollWidth <= el.clientWidth + 2')
        assert page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2')
        box = container.bounding_box()
        assert box and box['width'] >= width * 0.90, (width, box)
        assert abs(box['width'] / box['height'] - 2320 / 1380) < .02, box
        dimensions = frame.locator('svg').evaluate('el => ({width: el.clientWidth, height: el.clientHeight, viewport: innerWidth})')
        assert abs(dimensions['width'] - dimensions['viewport']) <= 2, dimensions
        page.locator('#atlas-zoom').check()
        assert container.evaluate('(el) => el.scrollWidth > el.clientWidth')
        page.locator('#atlas-zoom').uncheck()
        assert container.evaluate('(el) => el.scrollWidth <= el.clientWidth + 2')
        expect(page.locator('.atlas-technical')).to_have_count(4)
        assert page.locator('.atlas-technical[open]').count() == 0
        frame.locator('a.atlas-link[aria-label="Lunavel"] text').click()
        page.wait_for_url(base + f'{lang}/places.html#heimatdorf')
        expect_gazetteer_entry(page, 'heimatdorf', 'Lunavel')
    response = page.goto(base + 'images/' + name)
    assert response and response.ok
    page.locator('a.atlas-link[aria-label="Kareth"] text').click()
    page.wait_for_url(base + f'{lang}/places.html#kareth')
    expect_gazetteer_entry(page, 'kareth', 'Kareth')
    print(f'{lang}: atlas links, standalone SVG and full-map responsive layout OK')


def run(inline=False):
    events=json.loads((DIST/'data/chronicle.json').read_text(encoding='utf-8'))
    handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(DIST))
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler) if not inline else None
    if server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{server.server_port}/'
    try:
        with sync_playwright() as p:
            launch={'headless':True}
            if os.environ.get('CHROMIUM_PATH'):launch['executable_path']=os.environ['CHROMIUM_PATH']
            browser=p.chromium.launch(**launch)
            context=browser.new_context(viewport={'width':1280,'height':900})
            errors=[];page=context.new_page();page.on('pageerror',lambda error: errors.append(str(error)))
            # External links are not needed for this test.
            if not inline:
                page.route('**/*',lambda route: route.continue_() if urlsplit(route.request.url).netloc==urlsplit(base).netloc else route.abort())
            def load(rel):
                nonlocal page
                if inline:page.close(); page = context.new_page(); page.on('pageerror',lambda error: errors.append(str(error))); page.set_content(inline_document(DIST/rel))
                else:
                    response=page.goto(base+rel);assert response and response.ok
            for lang in ('de','en'):
                load(f'{lang}/kalender.html');calendar_checks(page,lang,events)
                print(f'{lang}: calendar, arithmetic, events and filters OK')
                load(f'{lang}/characters.html');character_checks(page)
                print(f'{lang}: character search and filters OK')
                load(f'{lang}/search.html');search_checks(page,lang,inline)
                print(f'{lang}: full-text search, highlighting and result links OK')
            if not inline:
                for lang in ('de', 'en'):
                    atlas_checks(page, base, lang)
                page.set_viewport_size({'width':1280,'height':900})
                load('de/kalender.html');page.locator('header a.language[hreflang=en]').click();page.wait_for_url(base+'en/kalender.html')
                expect(page.locator('html')).to_have_attribute('lang','en')
                page.goto(base);page.wait_for_url(base+'en/');expect(page.locator('html')).to_have_attribute('lang','en')
                page.locator('header a.language[hreflang=de]').click();page.wait_for_url(base+'de/**')
                page.goto(base);page.wait_for_url(base+'de/');expect(page.locator('html')).to_have_attribute('lang','de')
                print('Language navigation and persistence OK')
            # Ensure that document-level horizontal scrolling never becomes necessary
            # on representative desktop, tablet and narrow smartphone pages.
            samples = ('index.html', 'world.html', 'quellen/index.html', 'rat/index.html',
                       'rat/003-phase-2-nivara.html', 'welt/magie.html',
                       'welt/wirtschaft.html', 'characters.html', 'kalender.html',
                       'contact.html', 'search.html')
            count = 0
            for width, height in ((1440, 900), (768, 1024), (390, 844), (320, 700)):
                for lang in ('de', 'en'):
                    for rel in samples:
                        load(f'{lang}/{rel}')
                        page.set_viewport_size({'width': width, 'height': height})
                        page.evaluate('document.fonts.ready')
                        sizes = page.evaluate('''() => ({ viewport: document.documentElement.clientWidth,
                                                         content: document.documentElement.scrollWidth })''')
                        assert sizes['content'] <= sizes['viewport'] + 2, (lang, rel, width, sizes)
                        count += 1
            for width in (1440, 900, 768, 700, 390, 320):
                load('technik/hilfsprogramme.html')
                page.set_viewport_size({'width': width, 'height': 900})
                table = page.locator('.program-table')
                expect(table.locator('a[download]')).to_have_count(6)
                assert table.locator('tbody tr').first.evaluate("(el) => getComputedStyle(el).display") == ('grid' if width <= 700 else 'table-row')
                assert page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2'), width
                for link in table.locator('a[download]').all():
                    assert link.evaluate("(el) => getComputedStyle(el).whiteSpace") == 'nowrap'
                count += 1
            print(f'Responsive layout: {count} page/viewport checks OK')
            assert not errors, errors
            browser.close()
    finally:
        if server:server.shutdown();server.server_close()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--inline',action='store_true');run(parser.parse_args().inline)
