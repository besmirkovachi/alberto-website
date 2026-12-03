#!/usr/bin/env python3
"""Independent content/SEO/build invariants for the bilingual static output."""
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import sys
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
        de, en = [Page(i18n.output_file('speisekarte', code).read_text()) for code in ('de', 'en')]
        menu = json.loads((ROOT / 'menu.json').read_text())
        self.assertEqual(de.names, [i['name'] for c in menu for i in c['items']])
        self.assertEqual(en.names, de.names)
        self.assertEqual(en.prices, de.prices)
        self.assertEqual(len(en.names), 151)
        source = json.loads((ROOT / 'templates/mittagstisch-menu.json').read_text())
        for lang in ('de', 'en'):
            data = Page(i18n.output_file('mittagstisch', lang).read_text()).scripts['lunch-data']
            self.assertEqual(list(data['recipes']), list(source['recipes']))
            self.assertEqual(data['closures'], source['closures'])
            self.assertEqual(data['prices'], i18n.BUSINESS['lunch']['prices'])
            self.assertEqual(len(data['weeks']), 12)
            for actual, expected in zip(data['weeks'], source['weeks']):
                self.assertEqual(len(actual), 4)
                for a, e in zip(actual, expected): self.assertEqual(a['dishes'], e['dishes'])

    def test_seo_all_twenty_pages(self):
        for page in i18n.CONFIG['pages']:
            for lang in i18n.CONFIG['languages']:
                with self.subTest(page=page, lang=lang):
                    result = Page(i18n.output_file(page, lang).read_text())
                    url = 'https://restaurantalberto.de' + i18n.route(page, lang)
                    self.assertEqual([x['href'] for x in result.links if x.get('rel') == 'canonical'], [url])
                    self.assertEqual(result.meta['robots'], 'index,follow')
                    self.assertEqual(result.meta['og:url'], url)
                    self.assertEqual(result.meta['og:title'], result.title)
                    self.assertEqual(result.meta['og:description'], result.meta['description'])
                    self.assertEqual({x['hreflang']: x['href'] for x in result.links if x.get('rel') == 'alternate'}, {code: 'https://restaurantalberto.de' + i18n.route(page, 'de' if code == 'x-default' else code) for code in ('de', 'en', 'x-default')})
                    schemas = [x for x in result.scripts.values() if isinstance(x, dict) and '@type' in x]
                    self.assertEqual([x['@type'] for x in schemas], ['Restaurant', 'WebPage'])
                    self.assertEqual(schemas[1]['inLanguage'], lang)
                    self.assertEqual(schemas[0]['telephone'], i18n.BUSINESS['phone'])
        tree = ET.parse(ROOT / 'sitemap.xml')
        self.assertEqual(len(tree.getroot()), 20)
        for row in tree.getroot(): self.assertEqual(len(row), 4)

    def test_missing_translations_fail_and_names_have_no_catalog(self):
        with self.assertRaises(ValueError): i18n.translate('A new untranslated sentence.', 'en')
        self.assertEqual(i18n.localized_url('/speisekarte?source=test#pizza', 'en'), '/en/menu?source=test#pizza')
        self.assertEqual(i18n.localized_url('https://www.lieferando.de/test', 'en'), 'https://www.lieferando.de/test')
        self.assertEqual(i18n.localized_url('tel:+4976216869205', 'en'), 'tel:+4976216869205')


if __name__ == '__main__': unittest.main(verbosity=2)
