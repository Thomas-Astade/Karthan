#!/usr/bin/env python3
"""Build the bilingual Karthan website from the public repository."""
import argparse
import json
import os
import posixpath
import re
import shutil
import sys
import subprocess
import tempfile
from xml.etree import ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, unquote
from bs4 import BeautifulSoup, NavigableString, Tag
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
VERSION = '0.11.4'
BASE = 'https://astade.de/romane/'
MD = MarkdownIt('commonmark', {'html': True}).enable('table')
LANGS = ('de', 'en')
# Independent documentation areas: source/output directory -> language.
DOCUMENTATION_AREAS = {'technik': 'de'}


def soup(html):
    return BeautifulSoup(html, 'html.parser')


def render(text):
    return soup(MD.render(text))


def template(name):
    return soup((ROOT / 'templates' / name).read_text(encoding='utf-8'))


def relative(target, dest):
    return posixpath.relpath(target, posixpath.dirname(dest) or '.')


def read_md(path):
    return (ROOT / path).read_text(encoding='utf-8')


def content(text):
    # Keep internal provenance in Markdown, not in the reader-facing HTML.
    text = re.sub(r'(?m)^---\s*\n\s*(?:Quelle der Erstübernahme|Original migration source):[^\n]*\n?', '', text)
    date = r'(?:\d{1,2}\.?(?:\s+(?:und|and)\s+\d{1,2}\.?)?\s+(?:Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember|January|February|March|April|May|June|July|August|September|October|November|December)\s+20\d{2})'
    internal = r'(?:verbindliche[nr]?\s+(?:Weltfestlegungen|Festlegungen(?:\s+zur\s+Wirtschaftsordnung)?)|(?:established|confirmed|approved)\s+(?:world[- ]?building|economic)\s+decisions)'
    # Remove dated provenance prefixes while preserving the factual sentence.
    text = re.sub(r'(?im)^Nach den am '+date+r'\s+ausdrücklich bestätigten Weltfestlegungen\s+hat Karthan\b', 'Karthan hat', text)
    text = re.sub(r'(?im)^Under the world[- ]building decisions expressly approved on '+date+r',\s*', '', text)
    # Remove standalone internal provenance sentences and parenthetical notes.
    text = re.sub(r'(?i)\s*\('+internal+r'(?:\s+v\d+(?:,\s*v\d+)*(?:\s+(?:und|and)\s+v\d+)?)?(?:\s+(?:vom|am|of|on)\s+'+date+r')?\.?\)', '', text)
    text = re.sub(r'(?i)[ \t]+(?:Grundlage|Basis):\s*'+internal+r'\s+(?:vom|of)\s+'+date+r'\.', '', text)
    # Archive identifiers are not bibliographic citations.
    text = re.sub(r'(?i)\s*\((?:Romanarchiv|novel archive)\s+v\d+\)', '', text)
    text = re.sub(r'(?i),\s*(?:Romanarchiv|novel archive)\s+v\d+(?=,|;|\.)', '', text)
    # Simplify mixed source lines without removing chapter references.
    text = re.sub(r'(?i)(?:;\s*|(?:,\s*)?(?:sowie die|and)\s+)'+internal+r'(?:\s+v\d+(?:,\s*v\d+)*(?:\s+(?:und|and)\s+v\d+)?)?(?:\s+(?:vom|of)\s+'+date+r')?(?=[.;\n])', '', text)
    text = re.sub(r'(?im)^((?:Grundlage|Basis):\s*)'+internal+r'\s+(?:vom|of)\s+'+date+r';\s*', r'\1', text)
    # Capitalize sentences after removing a provenance prefix.
    text = re.sub(r'(?m)^(karthan|hat Karthan)\b', lambda m: 'Karthan' if m[0]=='karthan' else 'Karthan hat', text)
    return text

# Explicit editorial metadata is not part of the fictional world.
EDITORIAL_DATE = r'(?:\d{1,2}\.\d{1,2}\.20\d{2}|\d{1,2}\.?\s+(?:Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember|January|February|March|April|May|June|July|August|September|October|November|December)\s+20\d{2})'
EDITORIAL_APPROVAL = re.compile(r'(?:freigegeben\s+(?:am|seit)|approved\s+on|Freigabe\s+vom|author.s approval on|redaktioneller Hinweis\s*\(|editorial note\s*\()\s*'+EDITORIAL_DATE, re.I)

def editorial_violations(pages):
    return [(dest, m.group()) for dest, page in pages.items()
            if dest.split('/')[0] in LANGS
            for m in EDITORIAL_APPROVAL.finditer(page.get_text(' ', strip=True))]

def public_map_label(value):
    replacements = {
        'Politische Arbeitskarte · Entwurf 03 · keine verbindlichen Grenzen': 'Politische Karte · ungefähre Grenzen',
        'Political working map · draft 03 · boundaries not approved': 'Political map · approximate boundaries',
        'Provinznamen freigegeben, Grenzen Entwurf.': 'Grenzverläufe ungefähr.',
        'province names approved, borders provisional.': 'approximate borders.',
        'Avenors Umriss freigegeben, Ortslagen teilweise vorläufig': 'Ortslagen teilweise ungefähr',
        'Avenor’s outline approved, some locations provisional': 'some locations approximate',
        'Alle eingezeichneten Orte unverändert · Avenors Landesumriss freigegeben am 11.12.2026.': 'Ortslagen teilweise ungefähr.',
        'All plotted places unchanged · Avenor’s outline approved 11 December 2026.': 'Some locations approximate.',
        'Namen freigegeben; Hauptortlagen und Straßen Entwurf.': 'Hauptortlagen und Straßen ungefähr.',
        'Names approved; seat positions and roads provisional.': 'Seat positions and roads approximate.',
        'Innere Grenzen freigegeben · ': '',
        'Internal borders approved · ': '',
        'Grenzen freigegeben · rote Rauten: Fürstensitze freigegeben': 'Rote Rauten: Fürstensitze',
        'Borders approved · red diamonds: approved seats': 'Red diamonds: princely seats',
        '15 freigegebene Siedlungslagen · Geografie und Landschaft als Entwurf': '15 Siedlungen · Landschaften schematisch',
        '15 approved settlement positions · proposed geography and landscape': '15 settlements · schematic landscapes',
        'Verkehrskarte · Entwurf 01 · Ortslagen und Wege noch nicht freigegeben': 'Verkehrskarte · ungefähre Ortslagen und Wege',
        'Transport map · draft 01 · positions and routes not approved': 'Transport map · approximate locations and routes',
        'Westliche Erweiterung · Entwurf 01 · 50-km-Raster, bisherige Geometrie unverändert': 'Westlicher Kartenausschnitt · 50-km-Raster',
        'Westliche Erweiterung · Entwurf 01 · 50-km-Raster, Provinzgrenzen Entwurf 03': 'Westlicher Kartenausschnitt · 50-km-Raster',
        'Western extension · draft 01 · 50 km grid, existing geometry unchanged': 'Western map area · 50 km grid',
        'Landschaftsentwurf 01': 'Landschaften',
        'landscape draft 01': 'landscapes',
        'Landesumriss 01 (freigegeben)': 'Landesumriss',
        'territorial outline 01 (approved)': 'territorial outline',
        ', Freigegebene Fassung 03': '',
        ', approved revision 03': '',
        ', Entwurf 02': '',
        ', draft 02': '',
        ' (Gebirgszone: Entwurf)': ' (Gebirgszone ungefähr)',
        ' (mountain zone: draft)': ' (approximate mountain zone)',
        ' (Entwurf)': ' (ungefähr)',
        ' (draft)': ' (approximate)',
        ' (freigegeben)': '',
        ' (approved)': '',
        ' · Entwurf': '',
        ' · draft': '',
        'Entwurf: ': 'Ungefähre Fläche: ',
        'Draft: ': 'Approximate area: ',
        'Avenor-Grenze (Vorschlag)': 'ungefähre Grenze Avenors',
        'proposed Avenor border': 'approximate Avenor border',
    }
    for old, new in replacements.items():
        value = value.replace(old, new)
    return value

def clean_public_maps(out):
    # Only text nodes in SVG images; preserve geometry, IDs and styling.
    for path in (out / 'images').rglob('*.svg'):
        raw = path.read_text(encoding='utf-8')
        cleaned = re.sub(r'(<(?:text|tspan|title|desc)\b[^>]*>)([^<]*)(</(?:text|tspan|title|desc)>)',
                         lambda m: m[1] + public_map_label(m[2]) + m[3], raw)
        if cleaned != raw:
            ET.fromstring(cleaned)
            path.write_text(cleaned, encoding='utf-8')

def clean_reader_metadata(pages):
    """Remove explicit editorial provenance before building the search index."""
    for dest, page in pages.items():
        if dest.split('/')[0] not in LANGS:
            continue
        for p in page.select('main p'):
            # Remove only complete, recognisable editorial sentences.
            for node in list(p.find_all(string=True)):
                if node.parent.name in ('script', 'style', 'code'):
                    continue
                value = str(node)
                value = re.sub(r'(?:Der Kapitelbezug (?:wurde mit|folgt der)|Der Romanbezug folgt der|The (?:chapter connection|connection to the novel|chapter reference) (?:was checked against|has been checked against|follows))[^.!?]*?(?:20\d{2}|abgeglichen|v\d{3}[^.!?]*)(?:[.;]|$)\s*', '', value, flags=re.I)
                value = re.sub(r'(?:Der vollständige Manuskripttext wurde nicht erneut abgeglichen|The full manuscript was not rechecked)\.\s*', '', value, flags=re.I)
                value = re.sub(r'\b(?:Romanarchiv|Manuskriptstand|Leseausgabe|novel archive|reading edition|manuscript version|archive)\s+v\d{3}\b', '', value, flags=re.I)
                if value != str(node):
                    node.replace_with(value)
            if not p.get_text(strip=True) and not p.select('img, a, [id]') and not p.get('id'):
                p.decompose()

def append_html(node, html):
    for child in list(html.contents):
        node.append(child)


def is_documentation_page(dest):
    return dest.split('/')[0] in DOCUMENTATION_AREAS


def robots_metadata(s, dest):
    for tag in s.head.select('meta[name="robots"]'):
        tag.decompose()
    policy = 'noindex, follow' if is_documentation_page(dest) else 'index, follow, max-image-preview:large'
    m = s.new_tag('meta', attrs={'name':'robots','content':policy}); s.head.append(m)


def shell(lang, dest, title):
    s = template(f'{lang}/article.html')
    # The article shell originates at lang/welt/gesellschaft.html. Rebase all chrome links.
    origin = f'{lang}/welt/gesellschaft.html'
    for a in s.select('header a[href], footer a[href], link[href]'):
        u = urlsplit(a['href'])
        if u.scheme or u.netloc: continue
        p = posixpath.normpath(posixpath.join(posixpath.dirname(origin), u.path))
        if u.path.endswith('/'): p += '/index.html'
        a['href'] = relative(p, dest)
        a.attrs.pop('aria-current', None)
    active = f'{lang}/world.html' if '/welt/' in dest else f'{lang}/rat/index.html' if '/rat/' in dest else f'{lang}/quellen/index.html' if '/quellen/' in dest else dest
    for a in s.select('header nav a[href]'):
        if a['href'] == relative(active, dest):
            if active==dest:a['aria-current']='page'
            else:a['aria-current']='location'
    for a in s.select('header a.language'):
        other = a.get('hreflang'); a['href'] = relative(other + dest[2:], dest)
        if other == lang: a['aria-current'] = 'page'
    s.title.string = title + ' | Thomas Astade'
    for a in s.select('link[rel="canonical"], link[hreflang]'):
        l = a.get('hreflang',lang); l = 'de' if l == 'x-default' else l
        a['href'] = BASE + l + dest[2:]
    for a in s.select('meta[property="og:title"],meta[name="twitter:title"]'):a['content']=s.title.string
    for a in s.select('meta[property="og:url"]'):a['content']=BASE+dest
    for a in s.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]'):a['content']=title
    return s


def normalize_navigation(s):
    lang = s.html.get('lang', 'de')
    label = 'Über die Romane' if lang == 'de' else 'About the novels'
    for a in s.select('a[href]'):
        if 'language' not in a.get('class', []) and not a.get('hreflang') and posixpath.basename(urlsplit(a['href']).path) == 'sample.html':
            a.string = label + (' ↗' if '↗' in a.get_text() else '')
    for tag in s.select('summary'):
        if tag.get_text(strip=True) in ('Klappentext & Leseprobe', 'Blurb & sample chapter'):
            tag.string = 'Klappentext' if lang == 'de' else 'Blurb'


def public_url(dest):
    # Preserve the canonical directory URLs of the two language homepages.
    return BASE + (dest[:-len('index.html')] if dest in ('de/index.html', 'en/index.html') else dest)


def normalize_metadata(s, dest):
    lang = s.html.get('lang')
    if dest == 'index.html':
        canonical = BASE + 'de/'
    else:
        canonical = public_url(dest)
    for link in s.head.select('link[rel=canonical], link[rel=alternate][hreflang]'):
        link.decompose()
    s.head.append(s.new_tag('link', rel='canonical', href=canonical))
    for code in (('de', 'en', 'x-default') if dest.split('/')[0] in LANGS or dest == 'index.html' else ()):
        other = 'de' if code == 'x-default' else code
        target = other + '/index.html' if dest == 'index.html' else other + dest[2:]
        s.head.append(s.new_tag('link', rel='alternate', hreflang=code, href=public_url(target)))
    # Use the article's introductory prose rather than merely repeating its title.
    description = s.head.select_one('meta[name=description]')
    if description is None:
        description = s.new_tag('meta', attrs={'name':'description', 'content':'Thomas Astade – philosophische Fantasy / philosophical fantasy'})
        s.head.append(description)
    if s.main:
        for p in s.main.select('p'):
            text = ' '.join(p.stripped_strings)
            if len(text) >= 70 and not p.select_one('a') and not text.startswith(('Grundlage:', 'Basis:', 'Quelle:', 'Source:')):
                if description.get('content','').strip() in (s.title.get_text().split(' | ')[0], ''):
                    description['content'] = text if len(text) <= 165 else text[:162].rsplit(' ',1)[0] + '…'
                break
    for prop in ('og:description','twitter:description'):
        m=s.head.select_one(f'meta[property="{prop}"], meta[name="{prop}"]')
        if m:m['content']=description['content']
    for m in s.head.select('meta[property="og:url"]'):m['content']=canonical


def sitemap(out, pages):
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    xhtml = 'http://www.w3.org/1999/xhtml'
    ET.register_namespace('', ns)
    ET.register_namespace('xhtml', xhtml)
    root = ET.Element(f'{{{ns}}}urlset')
    for dest in sorted(pages):
        if is_documentation_page(dest) or dest == 'index.html' or dest.endswith(('/legal.html', '/privacy.html')):
            continue
        entry=ET.SubElement(root, f'{{{ns}}}url')
        ET.SubElement(entry, f'{{{ns}}}loc').text = public_url(dest)
        for code in (('de','en','x-default') if dest.split('/')[0] in LANGS else ()):
            other='de' if code=='x-default' else code
            ET.SubElement(entry,f'{{{xhtml}}}link',rel='alternate',hreflang=code,href=public_url(other+dest[2:]))
    ET.ElementTree(root).write(out/'sitemap.xml', encoding='utf-8', xml_declaration=True)


def validate_legacy_paths(out):
    paths=json.loads((ROOT/'tests/legacy-paths.json').read_text(encoding='utf-8'))
    missing=[p for p in paths if not (out/p).is_file()]
    if missing:raise ValueError('Missing legacy paths: '+str(missing))
    return len(paths)


def rewrite(s):
    for a in s.select('a[href]'):
        u = urlsplit(a['href'])
        if not u.scheme and not u.netloc and u.path.endswith('.md'):
            a['href'] = urlunsplit(('', '', u.path[:-3]+'.html', u.query,u.fragment))
    for a in s.select('a[name]'):
        if not a.get('id'):a['id']=a['name']


def tag(s, name, cls=None):
    return s.new_tag(name, attrs={'class':cls} if cls else {})


def move(parent, nodes):
    for node in nodes:
        parent.append(node)


def decorate_article(s, doc, dest):
    section=tag(s,'section','reading sources'+(' council' if '/rat/' in dest else ''))
    # The introductory label and source basis are typography, not separate data.
    first=doc.find(True)
    if first and first.name=='p' and first.get_text().strip() in (
        'Die Welt','The World','Aurelia · Historische Quellen','Aurelia · Historical Sources',
        'Aurelia · Historical sources','Aurelia · Rat von Karthan','Aurelia · Council of Karthan'):
        first.name='span';first['class']='badge'
    for p in doc.find_all('p',recursive=False):
        t=p.get_text().strip()
        if t.startswith(('Grundlage:', 'Basis:', 'Der Roman ist noch unveröffentlicht;', 'The novel is not yet published;')):
            p['class']='isbn'
        if '/rat/' in dest and (t.startswith(('Hinweis:', 'Note:', 'Fiktionale Weltentwicklung ·', 'Fictional worldbuilding ·', 'Fictional world development ·'))):
            p.name='aside';p['class']='rat-note'
        n=p.find_next_sibling()
        if t in ('Inhalt','Contents','Inhaltsverzeichnis','Table of contents','Table of Contents') and n and n.name in ('ul','ol'):
            toc=tag(s,'div','rat-toc');p.insert_before(toc);move(toc,[p,n]);
    # Keep anchor names while restoring the original heading IDs.
    for a in doc.select('a[name]'):
        n=a.find_next_sibling()
        if n and n.name in ('h1','h2','h3','h4','h5','h6') and not n.get('id') and not a.get_text(strip=True):
            n['id']=a['name'];a.decompose()
    append_html(section,doc);s.main.append(section)
    if dest.endswith('/world.html'):
        world_overview(s,section)
    elif dest.endswith('/quellen/index.html'):
        card_groups(s,section,'h2',lambda a: re.fullmatch(r'kapitel-\d+\.md',urlsplit(a.get('href','')).path) is not None, badge='Aurelia')
    elif dest.endswith('/rat/index.html'):
        card_groups(s,section,'h3',lambda a: re.fullmatch(r'\d{3}-[^/]+\.md',urlsplit(a.get('href','')).path) is not None)
    return s


def card_groups(s, section, heading, accepts, badge=None):
    """Group consecutive linked entries into cards; never discard unrecognised content."""
    nodes=list(section.find_all(recursive=False));grid=None;i=0
    while i<len(nodes):
        h=nodes[i]
        if h.name!=heading:
            grid=None;i+=1;continue
        j=i+1
        while j<len(nodes) and nodes[j].name not in ('h1','h2','h3','h4','h5','h6','hr'):
            j+=1
        body=nodes[i+1:j]
        last=body[-1] if body else None
        link=last.find('a',href=True) if last and last.name=='p' else None
        if not link or last.get_text(strip=True)!=link.get_text(strip=True) or not accepts(link):
            grid=None;i+=1;continue
        if grid is None:
            grid=tag(s,'div','source-grid');h.insert_before(grid)
        card=tag(s,'article','source-card');grid.append(card)
        if badge:
            label=tag(s,'span','badge');label.string=badge;card.append(label)
        move(card,[h,*body[:-1]]);link['class']='btn';card.append(link);last.decompose();i=j


def world_overview(s,section):
    headings=section.find_all('h2',recursive=False)
    h1=section.find('h1',recursive=False)
    if len(headings)<4 or h1 is None:raise ValueError('World overview structure changed')
    band=tag(s,'section','band');wrap=tag(s,'div','wrap');band.append(wrap);section.insert_before(band)
    if h1.get('id'):band['id']=h1['id'];del h1['id']
    h1['class']='section-title';wrap.append(h1)
    grid=tag(s,'div','world');wrap.append(grid)
    for h in headings[:3]:
        card=tag(s,'article');grid.append(card);body=[]
        for n in h.find_next_siblings():
            if n.name in ('h1','h2'):break
            body.append(n)
        move(card,[h,*body])
    card_groups(s,section,'h2',lambda a: urlsplit(a.get('href','')).path.startswith('welt/'))


def characters(lang, text):
    s=template(f'{lang}/characters.html'); raw=content(text)
    # Each record starts with its volume label followed by an H2.
    pattern = r'(?m)^(?:Band|Volume) ([12])\n\n## ([^\n]+)\n\n'
    matches=list(re.finditer(pattern,raw)); assert matches, 'No character records'
    intro=render(raw[:matches[0].start()]); p=intro.find('h1').find_next('p')
    s.select_one('.character-index').find('p',recursive=False).string=p.get_text() if p else ''
    grid=s.select_one('#char-grid')
    for i,m in enumerate(matches):
        body=raw[m.end():matches[i+1].start() if i+1<len(matches) else len(raw)].strip()
        f=re.search(r'(?m)^(?:Erstnennung: Kapitel|First mention: chapter) [^\n]+ · ([^\n]+)$',body)
        if not f:raise ValueError('Missing first mention for '+m[2])
        country=f[1] if f[1] in ('Avenor','Karthan') else '?'
        card=s.new_tag('article',attrs={'class':'source-card character-card','data-country':country,'data-volume':m[1],'data-name':m[2].lower()})
        badge=s.new_tag('span',attrs={'class':'badge'});badge.string=('Band ' if lang=='de' else 'Volume ')+m[1];card.append(badge)
        h=s.new_tag('h2');h.string=m[2];card.append(h);append_html(card,render(body));grid.append(card)
    return s


def calendar(lang,text):
    s=template(f'{lang}/kalender.html'); doc=render(content(text)); h=doc.find('h1');s.select_one('.intro').string=h.find_next('p').get_text()
    headings=doc.find_all('h2'); ch=next(h for h in headings if h.get_text() in ('Chronik beider Romane','Chronology of both novels')); anchor=s.select_one('#chronicle').h2
    for item in list(ch.next_siblings):
        if getattr(item,'name',None)=='h2':break
        if getattr(item,'name',None)=='p':anchor.insert_after(item);anchor=item
    last=s.main.find_all('section',recursive=False)[-1]
    rules=next(h for h in headings if h.get_text() in ('Die Zeitrechnung','Reckoning of time'))
    for item in [rules,*list(rules.next_siblings)]:last.append(item)
    return s


def documentation_pages(area, lang):
    """Render a standalone Markdown area with shared styling and local navigation."""
    source = ROOT / area
    if not source.exists():
        return {}
    if not (source / 'index.md').is_file():
        raise ValueError('Missing documentation index: ' + area)
    docs = {}
    for p in sorted(source.rglob('*.md')):
        dest = p.relative_to(ROOT).with_suffix('.html').as_posix()
        doc = render(p.read_text(encoding='utf-8'))
        heading = doc.find('h1')
        if heading is None:
            raise ValueError('Missing title: ' + str(p.relative_to(ROOT)))
        docs[dest] = (heading.get_text(strip=True), doc)
    pages = {}
    home = area + '/index.html'
    for dest, (title, doc) in docs.items():
        s = soup('<!DOCTYPE html><html><head><meta charset="utf-8">'
                 '<meta name="viewport" content="width=device-width, initial-scale=1">'
                 '<title></title></head><body><header><a class="brand"></a>'
                 '<nav></nav></header><main class="wrap page"></main><footer></footer></body></html>')
        s.html['lang'] = lang
        s.title.string = title + ' | Thomas Astade'
        s.head.append(s.new_tag('link', rel='stylesheet', href=relative('style.css', dest)))
        s.head.append(s.new_tag('meta', attrs={'name':'description','content':title}))
        brand = s.select_one('.brand')
        brand.string = docs[home][0]
        brand['href'] = relative(home, dest)
        for target in [home, *sorted(set(docs) - {home})]:
            a = s.new_tag('a', href=relative(target, dest))
            a.string = docs[target][0]
            if target == dest:
                a['aria-current'] = 'page'
            s.nav.append(a)
        section = tag(s, 'section', 'reading sources')
        append_html(section, doc)
        s.main.append(section)
        s.footer.string = 'Thomas Astade'
        pages[dest] = s
    return pages


def search_record(page, path, dest):
    """Keep original anchors; add deterministic heading anchors for search."""
    used = {value for node in page.select('[id], a[name]')
            for value in (node.get('id'), node.get('name')) if value}
    counter = 0
    for heading in page.main.select('h1,h2,h3,h4,h5,h6'):
        if heading.get('id'):
            continue
        counter += 1
        anchor = f'search-section-{counter}'
        while anchor in used:
            counter += 1
            anchor = f'search-section-{counter}'
        heading['id'] = anchor
        used.add(anchor)
    main = soup(str(page.main))
    for node in main.select('script, style, noscript, nav, [hidden]'):
        node.decompose()
    chunks = []
    sections = []
    # Offsets use UTF-16 code units, as used by JavaScript string slicing.
    offset = 0
    for node in main.descendants:
        if isinstance(node, Tag) and node.name in ('h1','h2','h3','h4','h5','h6'):
            sections.append({'offset': offset + bool(chunks), 'id': node['id']})
        elif type(node) is NavigableString and node.strip():
            value = node.strip()
            offset += bool(chunks) + len(value.encode('utf-16-le')) // 2
            chunks.append(value)
    return {
        'url': relative(path, dest),
        'title': page.title.get_text(strip=True).split(' | ')[0],
        'text': ' '.join(chunks),
        'sections': sections,
    }


def search_pages(pages, out):
    """Build language-specific indexes from rendered reader-facing content."""
    for lang in LANGS:
        dest = f'{lang}/search.html'
        title = 'Suche' if lang == 'de' else 'Search'
        if dest in pages:
            raise ValueError('Search page already exists: ' + dest)
        records = []
        for path, page in sorted(pages.items()):
            if not path.startswith(lang + '/') or not page.main:
                continue
            records.append(search_record(page, path, dest))
        index = json.dumps(records, ensure_ascii=False, separators=(',', ':'))
        (out / f'search-{lang}.js').write_text(
            'window.karthanSearchIndex = ' + index + ';\n', encoding='utf-8')
        page = shell(lang, dest, title)
        section = tag(page, 'section', 'reading search-page')
        heading = page.new_tag('h1')
        heading.string = title
        section.append(heading)
        form = page.new_tag('form', id='site-search')
        label = page.new_tag('label', attrs={'for': 'search-query'})
        label.string = 'Suchbegriffe' if lang == 'de' else 'Search terms'
        form.append(label)
        form.append(page.new_tag('input', id='search-query', type='search',
                                 required='', autocomplete='off'))
        button = page.new_tag('button', type='submit', attrs={'class': 'btn'})
        button.string = title
        form.append(button)
        section.append(form)
        section.append(page.new_tag('p', id='search-status', role='status'))
        section.append(page.new_tag('ol', id='search-results'))
        note = page.new_tag('noscript')
        note.string = ('Die Suche benötigt JavaScript.' if lang == 'de'
                       else 'Search requires JavaScript.')
        section.append(note)
        page.main.append(section)
        for script in (f'search-{lang}.js', 'search.js'):
            page.body.append(page.new_tag('script', src=relative(script, dest), defer=''))
        pages[dest] = page
    for dest, page in pages.items():
        lang = dest.split('/')[0]
        if lang not in LANGS:
            continue
        link = page.new_tag('a', href=relative(f'{lang}/search.html', dest))
        link.string = 'Suche' if lang == 'de' else 'Search'
        if dest == f'{lang}/search.html':
            link['aria-current'] = 'page'
        page.select_one('header nav').append(link)


def git_revision():
    """Identify the actual source checkout, never the build or upload time."""
    def git(*args):
        return subprocess.check_output(['git', '-C', str(ROOT), *args],
                                       stderr=subprocess.DEVNULL, text=True).strip()
    try:
        if Path(git('rev-parse', '--show-toplevel')).resolve() != ROOT.resolve():
            return None, None
        commit = git('rev-parse', '--verify', 'HEAD')
        if not re.fullmatch(r'[0-9a-f]{40}', commit):
            return None, None
        # Include untracked input files, but not runtime locks or build output.
        dirty = bool(git('status', '--porcelain', '--untracked-files=normal', '--',
                         'build.py', 'de', 'en', 'templates', 'assets', 'data', 'technik', 'tests'))
        return commit, dirty
    except (OSError, subprocess.CalledProcessError):
        return None, None


def revision_footer(page, commit, dirty):
    footer = page.footer
    if footer is None:
        footer = page.new_tag('footer')
        page.body.append(footer)
    german = page.html.get('lang') != 'en'
    label = page.new_tag('span', attrs={'class': 'git-revision'})
    if footer.get_text(strip=True):
        label.append(' · ')
    label.append('Git: ')
    if commit:
        link = page.new_tag('a', href='https://github.com/Thomas-Astade/Karthan/commit/' + commit,
                            title=commit)
        link.string = commit[:10]
        label.append(link)
        if dirty:
            label.append(' (lokal geändert)' if german else ' (local changes)')
    else:
        label.append('unbekannt' if german else 'unknown')
    footer.append(label)


def build(out):
    commit, dirty = git_revision()
    pages={}
    for lang in LANGS:
        for p in (ROOT/lang).rglob('*.md'):
            rel=p.relative_to(ROOT).as_posix(); dest=rel[:-3]+'.html'; text=read_md(rel)
            if not (ROOT/('en' if lang=='de' else 'de')/p.relative_to(ROOT/lang)).is_file():raise ValueError('Missing language pair: '+rel)
            if p.name=='characters.md':s=characters(lang,text)
            elif p.name=='kalender.md':s=calendar(lang,text)
            else:
                doc=render(content(text)); h=doc.find('h1')
                if h is None:raise ValueError('Missing title: '+rel)
                s=shell(lang,dest,h.get_text());decorate_article(s,doc,dest)
            pages[dest]=s
        for p in (ROOT/'templates'/lang/'static').glob('*.html'):pages[f'{lang}/{p.name}']=soup(p.read_text(encoding='utf-8'))
    for area, lang in DOCUMENTATION_AREAS.items():
        pages.update(documentation_pages(area, lang))
    clean_reader_metadata(pages)
    search_pages(pages, out)
    pages['index.html']=template('index.html')
    for dest,s in pages.items():
        if dest.split('/')[0] not in DOCUMENTATION_AREAS:
            normalize_navigation(s)
        revision_footer(s, commit, dirty)
        rewrite(s);normalize_metadata(s,dest);robots_metadata(s,dest);p=out/dest;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(str(s),encoding='utf-8')
    for category in ('css','js'):
        for p in (ROOT/'assets'/category).iterdir():shutil.copyfile(p,out/p.name)
    shutil.copyfile(ROOT/'assets/server/.htaccess',out/'.htaccess')
    shutil.copytree(ROOT/'assets/images',out/'images')
    clean_public_maps(out)
    (out/'data').mkdir()
    shutil.copyfile(ROOT/'data/chronicle.json',out/'data/chronicle.json')
    events=json.loads((out/'data/chronicle.json').read_text(encoding='utf-8'))
    if len({e['id'] for e in events})!=len(events):raise ValueError('Duplicate chronicle ID')
    (out/'chronicle-data.js').write_text('const chronicle='+json.dumps(events,ensure_ascii=False)+';\n',encoding='utf-8')
    # Explicitly published, versioned download assets; never copy local configuration.
    downloads = ROOT / 'assets' / 'downloads'
    if downloads.is_dir():
        target = out / 'technik' / 'downloads'
        target.mkdir(parents=True, exist_ok=True)
        for p in sorted(downloads.iterdir()):
            if p.is_symlink() or not p.is_file():
                raise ValueError('Invalid download asset: ' + p.name)
            shutil.copyfile(p, target / p.name)
    # Render versioned PlantUML sources locally as scalable SVG downloads.
    if downloads.is_dir():
        for source in sorted(downloads.glob('*.puml')):
            executable = shutil.which('plantuml')
            if executable is None:
                raise ValueError('PlantUML fehlt: sudo apt install plantuml')
            result = subprocess.run(
                [executable, '-charset', 'UTF-8', '-tsvg', '-pipe'],
                input=source.read_bytes(), stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, timeout=120)
            if result.returncode:
                raise ValueError('PlantUML failed: ' + result.stderr.decode('utf-8', errors='replace'))
            svg = ET.fromstring(result.stdout)
            if svg.tag != '{http://www.w3.org/2000/svg}svg':
                raise ValueError('Invalid PlantUML SVG: ' + source.name)
            (out / 'technik' / 'downloads' / source.with_suffix('.svg').name).write_bytes(result.stdout)
    # Verify all relative document and asset paths and fragment targets.
    failures=[]; count=0; anchors=0
    targets={dest: {a.get('id') or a.get('name') for a in page.select('[id], a[name]')} for dest,page in pages.items()}
    for dest,s in pages.items():
        for a in s.select('[href],[src]'):
            u=urlsplit(a.get('href',a.get('src','')))
            if u.scheme or u.netloc:continue
            if not u.path and not u.fragment:continue
            target=posixpath.normpath(posixpath.join(posixpath.dirname(dest),unquote(u.path))) if u.path else dest
            if target=='.' or u.path.endswith('/'):target=posixpath.join(target,'index.html')
            count+=1
            if not (out/target).is_file():failures.append((dest,u.path))
            elif u.fragment and target in targets:
                anchors+=1
                if unquote(u.fragment) not in targets[target]:failures.append((dest,target+'#'+u.fragment))
    if failures:raise ValueError('Broken local links: '+str(failures[:20]))
    # Report residual editorial metadata without blocking publication.
    for dest, phrase in editorial_violations(pages):
        print(f'Editorial warning: {dest}: {phrase}', file=sys.stderr)
    map_marker = re.compile(r'\b(?:Entwurf|draft)\s+\d{2}\b|\b(?:freigegeben|approved)\s+(?:am|on)\b', re.I)
    for path in sorted((out / 'images').rglob('*.svg')):
        for node in ET.parse(path).getroot().iter():
            if node.tag.rsplit('}', 1)[-1] in ('text', 'title', 'desc'):
                label = ''.join(node.itertext())
                if map_marker.search(label):
                    print(f'Editorial warning: {path.relative_to(out)}: {label}', file=sys.stderr)
    sitemap(out, pages)
    legacy=validate_legacy_paths(out)
    (out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://astade.de/romane/sitemap.xml\n',encoding='utf-8')
    (out/'build-info.json').write_text(json.dumps({'schema_version':2,'generator':'Karthan','generator_version':VERSION,'git_commit':commit,'git_dirty':dirty,'pages':len(pages),'local_links_checked':count,'anchors_checked':anchors,'legacy_paths_checked':legacy,'events':len(events)},indent=2)+'\n')
    print(f'Generated: {len(pages)} HTML pages, {count} local links, {anchors} fragment links, {len(events)} events.')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--version',action='version',version=VERSION);args=p.parse_args()
    output=ROOT/'dist'
    if output.is_symlink() or (output.exists() and not output.is_dir()):raise ValueError('Unsafe dist')
    if output.exists() and any(output.iterdir()):
        marker=output/'build-info.json'
        if marker.is_symlink() or not marker.is_file():raise ValueError('Refusing to overwrite unrecognised output')
        info=json.loads(marker.read_text())
        legacy=(info.get('schema_version')==1 and info.get('mode') in ('dummy','preview','production') and 'generator_version' in info)
        if not (legacy or (info.get('schema_version')==2 and info.get('generator')=='Karthan')):raise ValueError('Refusing to overwrite unrecognised output')
        if any(f.is_symlink() for f in output.rglob('*')):raise ValueError('Symlink in output')
    with tempfile.TemporaryDirectory(prefix='.build-',dir=ROOT) as temp:
        candidate=Path(temp)/'site';candidate.mkdir();build(candidate)
        if output.exists():os.replace(output,Path(temp)/'previous')
        try:os.replace(candidate,output)
        except OSError:
            if (Path(temp)/'previous').exists():os.replace(Path(temp)/'previous',output)
            raise
    return 0

if __name__=='__main__':
    try:sys.exit(main())
    except (OSError,ValueError,KeyError,AssertionError,subprocess.TimeoutExpired,ET.ParseError) as e:
        print(f'Build failed: {e}',file=sys.stderr);sys.exit(1)
