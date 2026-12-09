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

class PreviewTests(unittest.TestCase):
    def test_production_is_blocked(self):
        proc=subprocess.run([sys.executable,str(ROOT/'build.py'),'--require-production'],capture_output=True)
        self.assertEqual(proc.returncode,2)

    def test_site(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t); build.build(out)
            manifest=json.loads((out/'build-info.json').read_text())
            self.assertFalse(manifest['publishable']);self.assertEqual(manifest['mode'],'preview')
            self.assertEqual(manifest['pages'],len(list(out.rglob('*.html'))))
            events=json.loads((ROOT/'data/chronicle.json').read_text())
            self.assertEqual(manifest['events'],len(events))
            self.assertEqual(json.loads((out/'chronicle-data.js').read_text().strip()[len('const chronicle='):-1]),events)
            ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
            urls={e.text for e in ET.parse(out/'sitemap.xml').findall('s:url/s:loc',ns)}
            expected={build.BASE+p.relative_to(out).as_posix() for p in out.rglob('*.html') if p.name not in ('legal.html','privacy.html')}
            self.assertEqual(urls,expected)
            self.assertIn('Disallow: /',(out/'robots.txt').read_text())
            for lang in ('de','en'):
                self.assertIn(build.BASE+lang+'/welt/aussenhandel.html',urls)
                for p in (out/lang).rglob('*.html'):
                    doc=BeautifulSoup(p.read_text(),'html.parser')
                    for a in doc.select('a[href]'):
                        if a['href'].split('/')[-1]=='sample.html':
                            self.assertIn('Über die Romane' if lang=='de' else 'About the novels',a.get_text())
                chars=BeautifulSoup((out/lang/'characters.html').read_text(),'html.parser')
                self.assertGreater(len(chars.select('.character-card')),0)
                self.assertIsNotNone(chars.select_one('#char-search'))
                cal=BeautifulSoup((out/lang/'kalender.html').read_text(),'html.parser')
                for name in ('eventlist','year','days','thanksbtn','diff','add'):
                    self.assertIsNotNone(cal.find(id=name))
                self.assertIsNotNone(cal.select_one('meta[name="robots"][content="noindex,nofollow"]'))
                for source in (ROOT/lang).rglob('*.md'):
                    self.assertTrue((out/source.relative_to(ROOT).with_suffix('.html')).is_file())

if __name__=='__main__':unittest.main()
