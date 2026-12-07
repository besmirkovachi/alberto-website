#!/usr/bin/env python3
"""Independent content/SEO/build invariants for the multilingual static output."""
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import sys
import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import i18n


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.stack, self.text, self.images, self.names, self.prices = [], [], [], [], []
        self.links, self.meta, self.scripts = [], {}, {}
        self.title = ''
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'img': self.images.append(a)
        if tag == 'link': self.links.append(a)
        if tag == 'meta': self.meta[a.get('name', a.get('property'))] = a.get('content')
        if tag not in i18n.VOID: self.stack.append((tag, a))

    def handle_endtag(self, tag):
        for n in range(len(self.stack) - 1, -1, -1):
            if self.stack[n][0] == tag:
                self.stack = self.stack[:n]
                break

    def handle_data(self, value):
        if not self.stack: return
        tag, attrs = self.stack[-1]
        if tag == 'title': self.title += value
        if tag == 'script':
            self.scripts[attrs.get('id', 'schema' + str(len(self.scripts)))] = json.loads(value) if attrs.get('type') in ('application/json', 'application/ld+json') else value
        clean = ' '.join(value.split())
        if not clean or any(t in ('script', 'style') for t, _ in self.stack): return
        if any(t == 'main' for t, _ in self.stack): self.text.append(clean)
        if tag == 'h3' and any('dish-title' in a.get('class', '').split() for _, a in self.stack): self.names.append(clean)
        if 'dish-price' in attrs.get('class', '').split(): self.prices.append(clean)


class Invariants(unittest.TestCase):
    def test_lunch_initializes_before_the_notes_in_every_language(self):
        initializer = '<script>' + (ROOT / 'mittagstisch.js').read_text(encoding='utf-8') + '</script>'
        for lang in i18n.CONFIG['languages']:
            with self.subTest(lang=lang):
                html = i18n.output_file('mittagstisch', lang).read_text(encoding='utf-8')
                self.assertEqual(html.count(initializer), 1)
                self.assertNotRegex(html, r'<script[^>]+src="[^"]*mittagstisch\.js')
                self.assertLess(html.index('id="lunch-special"'), html.index('id="lunch-data"'))
                self.assertLess(html.index('id="lunch-data"'), html.index(initializer))
                self.assertLess(html.index(initializer), html.index('class="lunch-notes"'))

    def test_german_content_media_and_metadata_are_preserved(self):
        fixture = json.loads((ROOT / 'tests/fixtures/i18n-baseline.json').read_text())
        for page, before in fixture['pages'].items():
            with self.subTest(page=page):
                after = Page(i18n.output_file(page, 'de').read_text())
                self.assertEqual(after.text, before['main_text'])
                self.assertEqual(after.names, before['names'])
                self.assertEqual(after.prices, before['prices'])
                self.assertEqual(after.title, before['metadata']['title'])
                self.assertEqual(after.meta['description'], before['metadata']['description'])
                # Compare original image attributes, allowing only absent parser defaults.
                self.assertEqual([{k: a.get(k) for k in b} for a, b in zip(after.images, before['images'])], before['images'])
                self.assertEqual(len(after.images), len(before['images']))
        for name, digest in fixture['files'].items():
            if name.startswith('assets/') or name.endswith('.css') or name in ('menu.json', 'templates/mittagstisch-menu.json', 'motion.js'):
                self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest, name)

    def test_shared_menu_names_prices_and_lunch_rotation(self):
        de, en, it, fr = [Page(i18n.output_file('speisekarte', code).read_text()) for code in ('de', 'en', 'it', 'fr')]
        menu = json.loads((ROOT / 'menu.json').read_text())
        self.assertEqual(de.names, [i['name'] for c in menu for i in c['items']])
        self.assertEqual(en.names, de.names)
        self.assertEqual(en.prices, de.prices)
        self.assertEqual(len(en.names), 151)
        source = json.loads((ROOT / 'templates/mittagstisch-menu.json').read_text())
        self.assertEqual(it.names, de.names)
        self.assertEqual(it.prices, de.prices)
        self.assertEqual(fr.names, de.names)
        self.assertEqual(fr.prices, de.prices)
        for lang in i18n.CONFIG['languages']:
            data = Page(i18n.output_file('mittagstisch', lang).read_text()).scripts['lunch-data']
            self.assertEqual(list(data['recipes']), list(source['recipes']))
            self.assertEqual(data['closures'], source['closures'])
            self.assertEqual(data['prices'], i18n.BUSINESS['lunch']['prices'])
            self.assertEqual(len(data['weeks']), 12)
            for actual, expected in zip(data['weeks'], source['weeks']):
                self.assertEqual(len(actual), 4)
                for a, e in zip(actual, expected): self.assertEqual(a['dishes'], e['dishes'])

    def test_seo_all_localized_pages(self):
        for page in i18n.CONFIG['pages']:
            for lang in i18n.CONFIG['languages']:
                with self.subTest(page=page, lang=lang):
                    markup = i18n.output_file(page, lang).read_text()
                    self.assertRegex(markup, f'<html lang="{lang}">')
                    result = Page(markup)
                    url = 'https://restaurantalberto.de' + i18n.route(page, lang)
                    self.assertEqual([x['href'] for x in result.links if x.get('rel') == 'canonical'], [url])
                    self.assertEqual(result.meta['robots'], 'index,follow')
                    self.assertEqual(result.meta['og:url'], url)
                    self.assertEqual(result.meta['og:title'], result.title)
                    self.assertEqual(result.meta['og:description'], result.meta['description'])
                    self.assertEqual({x['hreflang']: x['href'] for x in result.links if x.get('rel') == 'alternate'}, {code: 'https://restaurantalberto.de' + i18n.route(page, 'de' if code == 'x-default' else code) for code in (*i18n.CONFIG['languages'], 'x-default')})
                    schemas = [x for x in result.scripts.values() if isinstance(x, dict) and '@type' in x]
                    self.assertEqual([x['@type'] for x in schemas], ['Restaurant', 'WebPage'])
                    self.assertEqual(schemas[1]['inLanguage'], lang)
                    self.assertEqual(schemas[0]['telephone'], i18n.BUSINESS['phone'])
        tree = ET.parse(ROOT / 'sitemap.xml')
        self.assertEqual(len(tree.getroot()), len(i18n.CONFIG['pages']) * len(i18n.CONFIG['languages']))
        for row in tree.getroot(): self.assertEqual(len(row), len(i18n.CONFIG['languages']) + 2)

    def test_missing_translations_fail_and_names_have_no_catalog(self):
        with self.assertRaises(ValueError): i18n.translate('A new untranslated sentence.', 'en')
        self.assertEqual(i18n.localized_url('/speisekarte?source=test#pizza', 'en'), '/en/menu?source=test#pizza')
        self.assertEqual(i18n.localized_url('https://www.lieferando.de/test', 'en'), 'https://www.lieferando.de/test')
        self.assertEqual(i18n.localized_url('tel:+4976216869205', 'en'), 'tel:+4976216869205')

    def test_ingredient_numbers_and_allergen_markings(self):
        descriptions = [i['description'] for c in json.loads((ROOT / 'menu.json').read_text()) for i in c['items']]
        descriptions += list(json.loads((ROOT / 'templates/mittagstisch-menu.json').read_text())['recipes'].values())
        glossary = {'Sahne': 'cream', 'Schwein': 'pork', 'Puten': 'turkey', 'Garnelen': 'prawn', 'Thunfisch': 'tuna', 'Sardellen': 'anchov', 'Champignons': 'mushroom', 'Schinken': 'ham', 'Mozzarella': 'mozzarella', 'Gorgonzola': 'gorgonzola'}
        for original in descriptions:
            translated = i18n.translate(original, 'en')
            self.assertEqual(re.findall(r'\d+(?:[,.]\d+)?', original), re.findall(r'\d+(?:[,.]\d+)?', translated), original)
            self.assertEqual(re.findall(r'\([A-Z0-9, .]+\)', original), re.findall(r'\([A-Z0-9, .]+\)', translated), original)
            for de, en in glossary.items():
                if de.lower() in original.lower(): self.assertIn(en, translated.lower(), original)

    def test_italian_preserves_ingredients_and_allergen_markings(self):
        descriptions = [i['description'] for c in json.loads((ROOT / 'menu.json').read_text()) for i in c['items']]
        descriptions += list(json.loads((ROOT / 'templates/mittagstisch-menu.json').read_text())['recipes'].values())
        glossary = {'Sahne': 'panna', 'Schwein': 'maiale', 'Puten': 'tacchino', 'Garnelen': 'gamberi', 'Thunfisch': 'tonno', 'Sardellen': 'acciughe', 'Champignons': 'champignon', 'Schinken': 'prosciutto', 'Mozzarella': 'mozzarella', 'Gorgonzola': 'gorgonzola'}
        for original in descriptions:
            translated = i18n.translate(original, 'it')
            self.assertEqual(re.findall(r'\d+(?:[,.]\d+)?', original), re.findall(r'\d+(?:[,.]\d+)?', translated), original)
            self.assertEqual(re.findall(r'\([A-Z0-9, .]+\)', original), re.findall(r'\([A-Z0-9, .]+\)', translated), original)
            for de, it in glossary.items():
                if de.lower() in original.lower(): self.assertIn(it, translated.lower(), original)

    def test_french_preserves_ingredients_and_allergen_markings(self):
        descriptions = [i['description'] for c in json.loads((ROOT / 'menu.json').read_text()) for i in c['items']]
        descriptions += list(json.loads((ROOT / 'templates/mittagstisch-menu.json').read_text())['recipes'].values())
        glossary = {'Sahne': 'crème', 'Schwein': 'porc', 'Puten': 'dinde', 'Garnelen': 'crevettes', 'Thunfisch': 'thon', 'Sardellen': 'anchois', 'Champignons': 'champignon', 'Schinken': 'jambon', 'Mozzarella': 'mozzarella', 'Gorgonzola': 'gorgonzola'}
        for original in descriptions:
            translated = i18n.translate(original, 'fr')
            self.assertEqual(re.findall(r'\d+(?:[,.]\d+)?', original), re.findall(r'\d+(?:[,.]\d+)?', translated), original)
            self.assertEqual(re.findall(r'\([A-Z0-9, .]+\)', original), re.findall(r'\([A-Z0-9, .]+\)', translated), original)
            for de, fr in glossary.items():
                if de.lower() in original.lower():
                    terms = ('jambon', 'épaule de porc cuite') if de == 'Schinken' else (fr,)
                    self.assertTrue(any(term in translated.lower() for term in terms), original)

    def test_isolated_build_is_repeatable_shared_and_fails_before_writing(self):
        with tempfile.TemporaryDirectory(prefix='alberto-i18n-build-') as tmp:
            copy = Path(tmp) / 'site'
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('.git', 'assets', 'node_modules', '__pycache__', 'backups', 'artifacts'))
            def build(ok=True):
                result = subprocess.run([sys.executable, 'scripts/build.py'], cwd=copy, capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, ok, result.stderr[-1500:])
            def outputs(): return {str(p.relative_to(copy)): p.read_bytes() for p in list(copy.glob('*.html')) + list(copy.glob('en/*.html')) + list(copy.glob('it/*.html')) + list(copy.glob('fr/*.html')) + [copy / 'sitemap.xml', copy / 'robots.txt']}
            before = outputs(); build(); self.assertEqual(outputs(), before)
            # A single shared menu edit must update both languages, without a new name translation.
            menu = json.loads((copy / 'menu.json').read_text())
            menu[0]['items'][0]['name'] = 'Shared Name Test'
            menu[0]['items'][0]['price'] = '13,01 €'
            (copy / 'menu.json').write_text(json.dumps(menu, ensure_ascii=False))
            facts = json.loads((copy / 'data/business.json').read_text())
            facts['phone'] = '+497621000000'
            facts['lunch']['prices'][0] = '18,01 €'
            (copy / 'data/business.json').write_text(json.dumps(facts, ensure_ascii=False))
            build()
            for file in ('speisekarte.html', 'en/menu.html', 'it/menu.html', 'fr/carte.html'):
                page = Page((copy / file).read_text()); self.assertEqual(page.names[0], 'Shared Name Test'); self.assertEqual(page.prices[0], '13,01 €')
                self.assertIn('tel:+497621000000', (copy / file).read_text())
            for file in ('mittagstisch.html', 'en/lunch.html', 'it/pranzo.html', 'fr/menu-du-midi.html'):
                self.assertEqual(Page((copy / file).read_text()).scripts['lunch-data']['prices'][0], '18,01 €')
            before = outputs()
            catalog = json.loads((copy / 'locales/en.json').read_text()); catalog['text'].pop('Zum Inhalt springen')
            (copy / 'locales/en.json').write_text(json.dumps(catalog))
            build(False); self.assertEqual(outputs(), before)


if __name__ == '__main__': unittest.main(verbosity=2)
