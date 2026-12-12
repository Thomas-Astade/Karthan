"""Run after installing requirements: python3 -m unittest discover -s tests."""
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import build

class BuildTests(unittest.TestCase):
    def test_editorial_approval_detector(self):
        pages = {
            'de/map.html': build.soup('<p><strong>Freigegeben am 11.12.2026.</strong></p>'),
            'en/map.html': build.soup('<p>Approved on 11 December 2026.</p>'),
            'de/history.html': build.soup('<p>Quelle vom 11. Dezember 2026. Der König genehmigte die Anordnung.</p>'),
            'technik/index.html': build.soup('<p>Freigegeben am 11.12.2026.</p>'),
        }
        self.assertEqual([p for p, _ in build.editorial_violations(pages)], ['de/map.html', 'en/map.html'])

    def test_public_map_labels(self):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t)
            (out / 'images').mkdir()
            path = out / 'images' / 'map.svg'
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg"><path id="border" d="M 1 2 L 3 4"/><text x="10">Landesumriss 01 (freigegeben)</text></svg>')
            build.clean_public_maps(out)
            root = ET.parse(path).getroot()
            ns = {'s': 'http://www.w3.org/2000/svg'}
            self.assertEqual(root.find('s:path', ns).get('d'), 'M 1 2 L 3 4')
            self.assertEqual(root.find('s:text', ns).text, 'Landesumriss')
            self.assertEqual(root.find('s:text', ns).get('x'), '10')

    def test_version(self):
        proc=subprocess.run([sys.executable,str(ROOT/'build.py'),'--version'],capture_output=True,text=True)
        self.assertEqual(proc.returncode,0)
        self.assertEqual(proc.stdout.strip(),build.VERSION)

    def test_documentation_area(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            area=root/'technik'
            area.mkdir()
            (area/'index.md').write_text('# Technische Dokumentation\n\n[Regeln](sub/regeln.md)\n')
            (area/'sub').mkdir()
            (area/'sub/regeln.md').write_text('# Coding-Regeln\n\n[Start](../index.md)\n')
            with patch.object(build, 'ROOT', root):
                pages=build.documentation_pages('technik','de')
            self.assertEqual(set(pages), {'technik/index.html','technik/sub/regeln.html'})
            for dest, doc in pages.items():
                build.rewrite(doc)
                build.normalize_metadata(doc,dest)
                build.robots_metadata(doc,dest)
                self.assertEqual(doc.select_one('meta[name=robots]')['content'],'noindex, follow')
                self.assertEqual(doc.html['lang'],'de')
                self.assertEqual(doc.select_one('link[rel=canonical]')['href'],build.BASE+dest)
                self.assertFalse(doc.select('link[hreflang]'))
                self.assertEqual(len(doc.select('header nav a')),2)
                self.assertEqual(doc.select_one('link[rel=stylesheet]')['href'],build.relative('style.css',dest))
            self.assertEqual(pages['technik/index.html'].select_one('main a')['href'],'sub/regeln.html')
            self.assertEqual(pages['technik/sub/regeln.html'].select_one('main a')['href'],'../index.html')

    def test_search(self):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t)
            pages = {
                'de/world.html': build.shell('de', 'de/world.html', 'Welt'),
                'en/world.html': build.shell('en', 'en/world.html', 'World'),
                'technik/index.html': build.soup('<html><head><title>Tech</title></head><body><main>Internal</main></body></html>'),
            }
            pages['de/world.html'].main.clear()
            build.append_html(pages['de/world.html'].main, build.soup('<p>😀 Einleitung</p><h2 id="known">Währung</h2><p>Karth und Auron</p><h2>Weitere Angaben</h2><p>Ende</p>'))
            build.search_pages(pages, out)
            for lang in build.LANGS:
                raw = (out / f'search-{lang}.js').read_text()
                records = json.loads(raw[len('window.karthanSearchIndex = '):].rstrip().rstrip(';'))
                self.assertEqual(len(records), 1)
                self.assertEqual(records[0]['url'], 'world.html')
                self.assertNotIn('Internal', raw)
                self.assertIsNotNone(pages[f'{lang}/search.html'].select_one('#search-query'))
            self.assertIn('Karth und Auron', (out/'search-de.js').read_text())
            raw = (out/'search-de.js').read_text()
            record = json.loads(raw[len('window.karthanSearchIndex = '):].rstrip().rstrip(';'))[0]
            self.assertEqual(record['sections'][0]['id'], 'known')
            self.assertEqual(record['sections'][0]['offset'], len('😀 Einleitung '.encode('utf-16-le')) // 2)
            for section in record['sections']:
                self.assertIsNotNone(pages['de/world.html'].find(id=section['id']))

    def test_revision_footer(self):
        commit = 'a' * 40
        for lang in build.LANGS:
            for dirty in (False, True):
                page = build.soup(f'<html lang="{lang}"><body><footer>Thomas Astade</footer></body></html>')
                build.revision_footer(page, commit, dirty)
                link = page.select_one('footer .git-revision a')
                self.assertEqual(link.get_text(), commit[:10])
                self.assertEqual(link['href'], 'https://github.com/Thomas-Astade/Karthan/commit/' + commit)
                self.assertEqual('(' in page.footer.get_text(), dirty)
            page = build.soup(f'<html lang="{lang}"><body></body></html>')
            build.revision_footer(page, None, None)
            self.assertIn('unbekannt' if lang == 'de' else 'unknown', page.footer.get_text())

    def test_git_revision(self):
        with tempfile.TemporaryDirectory() as t:
            repo = Path(t)
            subprocess.run(['git', 'init', '-q', str(repo)], check=True)
            (repo/'build.py').write_text('first')
            subprocess.run(['git', '-C', str(repo), 'add', 'build.py'], check=True)
            subprocess.run(['git', '-C', str(repo), '-c', 'user.name=Test',
                            '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'initial'], check=True)
            with patch.object(build, 'ROOT', repo):
                commit, dirty = build.git_revision()
                self.assertRegex(commit, r'^[0-9a-f]{40}$')
                self.assertFalse(dirty)
                (repo/'build.py').write_text('changed')
                self.assertEqual(build.git_revision(), (commit, True))
            with patch.object(build, 'ROOT', repo/'missing'):
                self.assertEqual(build.git_revision(), (None, None))

    def test_site(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t); build.build(out)
            self.assertEqual((out/'.htaccess').read_bytes(), (ROOT/'assets/server/.htaccess').read_bytes())
            manifest=json.loads((out/'build-info.json').read_text())
            self.assertEqual(manifest['schema_version'],2);self.assertEqual(manifest['generator'],'Karthan')
            self.assertNotIn('publishable',manifest);self.assertNotIn('mode',manifest)
            self.assertEqual(manifest['pages'],len(list(out.rglob('*.html'))))
            events=json.loads((ROOT/'data/chronicle.json').read_text())
            self.assertEqual(manifest['events'],len(events))
            self.assertEqual(json.loads((out/'chronicle-data.js').read_text().strip()[len('const chronicle='):-1]),events)
            ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
            urls={e.text for e in ET.parse(out/'sitemap.xml').findall('s:url/s:loc',ns)}
            expected={build.public_url(p.relative_to(out).as_posix()) for p in out.rglob('*.html') if p != out/'index.html' and p.relative_to(out).parts[0] != 'technik' and p.name not in ('legal.html','privacy.html')}
            self.assertEqual(urls,expected)
            for lang in build.LANGS:
                self.assertFalse((out/lang/'frag-aurelia.html').exists())
                self.assertNotIn(build.BASE+lang+'/frag-aurelia.html', urls)
                self.assertNotIn('frag-aurelia.html', (out/f'search-{lang}.js').read_text())
                for path in (out/lang).rglob('*.html'):
                    doc = BeautifulSoup(path.read_text(), 'html.parser')
                    self.assertFalse(doc.select('a[href*="frag-aurelia.html"], a[href^="mailto:aurelia"], .aurelia-invite'), path)
            self.assertFalse(any(url.startswith(build.BASE+'technik/') for url in urls))
            legacy=json.loads((ROOT/'tests/legacy-paths.json').read_text())
            self.assertEqual(manifest['legacy_paths_checked'],len(legacy))
            for path in legacy:self.assertTrue((out/path).is_file(),path)
            ns['x']='http://www.w3.org/1999/xhtml'
            for entry in ET.parse(out/'sitemap.xml').findall('s:url',ns):
                loc=entry.find('s:loc',ns).text
                rel=loc[len(build.BASE):]
                alternates={x.attrib['hreflang']:x.attrib['href'] for x in entry.findall('x:link',ns)}
                codes=('de','en','x-default') if rel.split('/')[0] in build.LANGS else ()
                self.assertEqual(alternates,{code:build.BASE+('de' if code=='x-default' else code)+rel[2:] for code in codes})
                self.assertTrue(set(alternates.values())<=urls)
            for p in out.rglob('*.html'):
                dest=p.relative_to(out).as_posix()
                doc=BeautifulSoup(p.read_text(),'html.parser')
                self.assertEqual(len(doc.select('link[rel=canonical]')),1,dest)
                self.assertEqual(doc.select_one('link[rel=canonical]')['href'],build.BASE+'de/' if dest=='index.html' else build.public_url(dest))
                self.assertEqual(len(doc.select('link[rel=alternate][hreflang]')),3 if dest.split('/')[0] in build.LANGS or dest=='index.html' else 0,dest)
                self.assertTrue(doc.select_one('meta[name=description]')['content'].strip(),dest)
                policy='noindex, follow' if dest.startswith('technik/') else 'index, follow, max-image-preview:large'
                self.assertEqual(len(doc.select('meta[name=robots]')),1,dest)
                self.assertEqual(doc.select_one('meta[name=robots]')['content'],policy,dest)
            self.assertIn('Allow: /',(out/'robots.txt').read_text())
            self.assertNotIn('Disallow: /',(out/'robots.txt').read_text())
            self.assertIn('Sitemap: '+build.BASE+'sitemap.xml',(out/'robots.txt').read_text())
            for source in (ROOT/'assets/downloads').glob('*'):
                self.assertEqual((out/'technik/downloads'/source.name).read_bytes(),source.read_bytes())
            helper=BeautifulSoup((out/'technik/hilfsprogramme.html').read_text(),'html.parser')
            self.assertEqual(len(helper.select('a[download]')),7)
            self.assertIsNotNone(helper.select_one('a[download][href="downloads/karthan-website-nachweis.sh"]'))
            self.assertEqual(len(BeautifulSoup((out/'technik/konfiguration.html').read_text(),'html.parser').select('a[download]')),1)
            diagram=out/'technik/downloads/komponentendiagramm.svg'
            self.assertEqual(ET.parse(diagram).getroot().tag,'{http://www.w3.org/2000/svg}svg')
            architecture=BeautifulSoup((out/'technik/architektur.html').read_text(),'html.parser')
            self.assertIsNotNone(architecture.select_one('img[src="downloads/komponentendiagramm.svg"]'))
            self.assertGreater(manifest['anchors_checked'],0)
            # SVG documents are copied as assets; verify their actual link targets
            # against the rendered gazetteer, including anchors in table cells.
            for lang in build.LANGS:
                name = f'karthan-avenor-atlas-draft-{lang}.svg'
                atlas = ET.parse(out/'images'/name).getroot()
                svg_ns = '{http://www.w3.org/2000/svg}'
                self.assertEqual(atlas.tag, svg_ns+'svg')
                links = atlas.findall('.//'+svg_ns+'a')
                self.assertEqual(len(links), 58)
                gazetteer = BeautifulSoup((out/lang/'places.html').read_text(), 'html.parser')
                for link in links:
                    href = link.attrib['href']
                    self.assertEqual(href, link.attrib['{http://www.w3.org/1999/xlink}href'])
                    self.assertEqual(link.attrib['target'], '_top')
                    path, fragment = href.split('#', 1)
                    self.assertEqual(path, f'../{lang}/places.html')
                    self.assertEqual(len(gazetteer.select(f'[id="{fragment}"]')), 1, href)
                self.assertEqual(len({link.attrib['href'] for link in links}), 58)
                home = BeautifulSoup((out/lang/'index.html').read_text(), 'html.parser')
                self.assertIsNotNone(home.select_one('header nav a[href="map.html#atlas"]'))
                page = BeautifulSoup((out/lang/'map.html').read_text(), 'html.parser')
                self.assertIsNotNone(page.select_one(f'iframe[src="../images/{name}"]'))
                self.assertEqual(len(page.select('details.atlas-technical')), 4)
                self.assertFalse(page.select('details.atlas-technical[open]'))
                for anchor in ('atlas', 'provinces', 'transport', 'avenor'):
                    self.assertIsNotNone(page.find(id=anchor))
                self.assertIsNotNone(page.select_one('.atlas-viewport iframe'))
                self.assertEqual(len(page.select('details.atlas-text-links')), 1)
                fallback = page.select('details.atlas-text-links a[href^="places.html#"]')
                self.assertEqual({a['href'] for a in fallback},
                                 {link.attrib['href'].removeprefix(f'../{lang}/') for link in links})
            glossaries = []
            for lang in build.LANGS:
                glossary = BeautifulSoup((out/lang/'glossary.html').read_text(), 'html.parser')
                terms = glossary.select('main h3[id]')
                self.assertGreaterEqual(len(terms), 24)
                # Compare explicit term anchors, not language-local search IDs.
                source = (ROOT/lang/'glossary.md').read_text(encoding='utf-8')
                term_ids = re.findall(r'<a name="([^"]+)"></a>\s*\n\s*### ', source)
                self.assertGreaterEqual(len(term_ids), 24)
                self.assertEqual(len(term_ids), len(set(term_ids)))
                self.assertEqual(len(terms), len(term_ids))
                for term_id in term_ids:
                    self.assertEqual(len(glossary.select(f'[id="{term_id}"], a[name="{term_id}"]')), 1, term_id)
                glossaries.append(set(term_ids))
                overview = BeautifulSoup((out/lang/'world.html').read_text(), 'html.parser')
                self.assertIsNotNone(overview.select_one('main a[href="glossary.html"]'))
                self.assertIn(build.BASE+lang+'/glossary.html',urls)
                raw = (out/f'search-{lang}.js').read_text()
                self.assertIn('"url":"glossary.html"',raw)
            self.assertEqual(*glossaries)
            for lang in build.LANGS:
                raw = (out/f'search-{lang}.js').read_text()
                records = json.loads(raw[len('window.karthanSearchIndex = '):].rstrip().rstrip(';'))
                for record in records:
                    target = out/lang/record['url']
                    self.assertTrue(target.is_file())
                    page = BeautifulSoup(target.read_text(), 'html.parser')
                    for section in record['sections']:
                        self.assertIsNotNone(page.find(id=section['id']), (target, section))
            for lang in ('de','en'):
                if (ROOT/lang/'welt/aussenhandel.md').is_file():
                    self.assertIn(build.BASE+lang+'/welt/aussenhandel.html',urls)
                for p in (out/lang).rglob('*.html'):
                    doc=BeautifulSoup(p.read_text(),'html.parser')
                    for a in doc.select('a[href]'):
                        if a['href'].split('/')[-1]=='sample.html' and 'language' not in a.get('class',[]) and not a.get('hreflang'):
                            self.assertIn('Über die Romane' if lang=='de' else 'About the novels',a.get_text())
                for name,expected_count in [('world.html',len(list((ROOT/lang/'welt').glob('*.md')))),('quellen/index.html',len(list((ROOT/lang/'quellen').glob('kapitel-*.md'))))]:
                    doc=BeautifulSoup((out/lang/name).read_text(),'html.parser')
                    self.assertEqual(len(doc.select('.source-grid .source-card')),expected_count,name)
                council=BeautifulSoup((out/lang/'rat/index.html').read_text(),'html.parser')
                self.assertGreater(len(council.select('.source-grid .source-card')),0)
                self.assertEqual([a.get_text(strip=True) for a in BeautifulSoup((out/lang/'sample.html').read_text(),'html.parser').select('header a.language')],['DE','EN'])
                chars=BeautifulSoup((out/lang/'characters.html').read_text(),'html.parser')
                self.assertGreater(len(chars.select('.character-card')),0)
                self.assertIsNotNone(chars.select_one('#char-search'))
                cal=BeautifulSoup((out/lang/'kalender.html').read_text(),'html.parser')
                for name in ('eventlist','year','days','thanksbtn','diff','add'):
                    self.assertIsNotNone(cal.find(id=name))
                self.assertIsNotNone(cal.select_one('meta[name="robots"][content="index, follow, max-image-preview:large"]'))
                for source in (ROOT/lang).rglob('*.md'):
                    self.assertTrue((out/source.relative_to(ROOT).with_suffix('.html')).is_file())

if __name__=='__main__':unittest.main()
