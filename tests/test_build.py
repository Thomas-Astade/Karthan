"""Run after installing requirements: python3 -m unittest discover -s tests."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import build

class BuildTests(unittest.TestCase):
    def test_version(self):
        proc=subprocess.run([sys.executable,str(ROOT/'build.py'),'--version'],capture_output=True,text=True)
        self.assertEqual(proc.returncode,0)
        self.assertEqual(proc.stdout.strip(),build.VERSION)

    def test_site(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t); build.build(out)
            manifest=json.loads((out/'build-info.json').read_text())
            self.assertEqual(manifest['schema_version'],2);self.assertEqual(manifest['generator'],'Karthan')
            self.assertNotIn('publishable',manifest);self.assertNotIn('mode',manifest)
            self.assertEqual(manifest['pages'],len(list(out.rglob('*.html'))))
            events=json.loads((ROOT/'data/chronicle.json').read_text())
            self.assertEqual(manifest['events'],len(events))
            self.assertEqual(json.loads((out/'chronicle-data.js').read_text().strip()[len('const chronicle='):-1]),events)
            ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
            urls={e.text for e in ET.parse(out/'sitemap.xml').findall('s:url/s:loc',ns)}
            expected={build.public_url(p.relative_to(out).as_posix()) for p in out.rglob('*.html') if p != out/'index.html' and p.name not in ('legal.html','privacy.html')}
            self.assertEqual(urls,expected)
            legacy=json.loads((ROOT/'tests/legacy-paths.json').read_text())
            self.assertEqual(manifest['legacy_paths_checked'],len(legacy))
            for path in legacy:self.assertTrue((out/path).is_file(),path)
            ns['x']='http://www.w3.org/1999/xhtml'
            for entry in ET.parse(out/'sitemap.xml').findall('s:url',ns):
                loc=entry.find('s:loc',ns).text
                rel=loc[len(build.BASE):]
                alternates={x.attrib['hreflang']:x.attrib['href'] for x in entry.findall('x:link',ns)}
                self.assertEqual(alternates,{code:build.BASE+('de' if code=='x-default' else code)+rel[2:] for code in ('de','en','x-default')})
                self.assertTrue(set(alternates.values())<=urls)
            for p in out.rglob('*.html'):
                dest=p.relative_to(out).as_posix()
                doc=BeautifulSoup(p.read_text(),'html.parser')
                self.assertEqual(len(doc.select('link[rel=canonical]')),1,dest)
                self.assertEqual(doc.select_one('link[rel=canonical]')['href'],build.BASE+'de/' if dest=='index.html' else build.public_url(dest))
                self.assertEqual(len(doc.select('link[rel=alternate][hreflang]')),3,dest)
                self.assertTrue(doc.select_one('meta[name=description]')['content'].strip(),dest)
                self.assertEqual(doc.select_one('meta[name=robots]')['content'],'index, follow, max-image-preview:large',dest)
            self.assertIn('Allow: /',(out/'robots.txt').read_text())
            self.assertNotIn('Disallow: /',(out/'robots.txt').read_text())
            self.assertIn('Sitemap: '+build.BASE+'sitemap.xml',(out/'robots.txt').read_text())
            self.assertGreater(manifest['anchors_checked'],0)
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
