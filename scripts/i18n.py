"""Strict build-time localization. Standard library only; no browser translator."""
from pathlib import Path
from html import escape, unescape
from html.parser import HTMLParser
from urllib.parse import urlsplit, urlunsplit
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'locales/config.json').read_text())
CATALOGS = {code: json.loads((ROOT / 'locales' / (code + '.json')).read_text())
            for code in CONFIG['languages']}
BUSINESS = json.loads((ROOT / 'data/business.json').read_text())
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}


def route(page, language):
    return CONFIG['pages'][page][language]


def translate(value, language):
    key = ' '.join(value.split())
    if not key or not any(c.isalpha() for c in key):
        return value
    if language == 'de':
        return value
    catalog = CATALOGS[language]['text']
    if key.endswith(' – vergrößern'):
        result = translate(key.removesuffix(' – vergrößern'), language) + ' – ' + CATALOGS[language]['runtime']['enlarge']
    elif key in catalog:
        result = catalog[key]
    else:
        raise ValueError(f'Missing {language} translation: {key!r}')
    return re.match(r'^\s*', value)[0] + result + re.search(r'\s*$', value)[0]


def localized_url(value, language):
    parts = urlsplit(value)
    if parts.scheme or parts.netloc or not parts.path:
        return value
    path = parts.path
    for page, translations in CONFIG['pages'].items():
        aliases = {translations['de'], '/' + page + '.html'}
        if page == 'index':
            aliases.update({'index.html', '/index', '/index.html'})
        if path in aliases:
            return urlunsplit(('', '', translations[language], parts.query, parts.fragment))
    if language != 'de' and not path.startswith('/'):
        path = '/' + path
    return urlunsplit(('', '', path, parts.query, parts.fragment))


def menu_search(language):
    """Search translated ingredients/categories while retaining every dish name."""
    result = {}
    for category in json.loads((ROOT / 'menu.json').read_text()):
        for item in category['items']:
            group = item.get('group', '')
            sizes = ' '.join(v['size'] for v in item['variants']) if item.get('variants') else item.get('size', '')
            fields = [item['name'], item['description'], group, category['title'], sizes]
            result[' '.join(fields)] = ' '.join([fields[0], *(translate(x, language) for x in fields[1:])])
    return result


class LocalizedHTML(HTMLParser):
    def __init__(self, language):
        super().__init__(convert_charrefs=True)
        self.language, self.output, self.stack = language, [], []
        self.search = menu_search(language)

    def handle_decl(self, value):
        self.output.append('<!' + value + '>')

    def handle_comment(self, value):
        self.output.append('<!--' + value + '-->')

    def handle_starttag(self, tag, attrs):
        source = dict(attrs)
        result = []
        for key, value in attrs:
            if value is not None:
                if key in {'alt', 'aria-label', 'placeholder', 'data-caption', 'title'}:
                    value = translate(value, self.language)
                elif key in {'href', 'src', 'poster', 'data-src'}:
                    value = localized_url(value, self.language)
                elif key == 'srcset':
                    value = ', '.join(' '.join([localized_url(p.split()[0], self.language), *p.split()[1:]]) for p in value.split(','))
                elif key == 'data-search':
                    value = self.search[value]
                elif key == 'data-group':
                    value = translate(value, self.language)
                elif key == 'lang' and value in {'de', 'it'}:
                    value = self.language
            result.append(key if value is None else f'{key}="{escape(value, quote=True)}"')
        self.output.append('<' + tag + (' ' + ' '.join(result) if result else '') + '>')
        if tag not in VOID:
            self.stack.append((tag, source))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        self.output.append('</' + tag + '>')
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                break

    def handle_data(self, value):
        if any(tag in {'script', 'style'} for tag, _ in self.stack):
            if self.stack[-1][1].get('id') == 'lunch-data':
                data = json.loads(value)
                data['recipes'] = {name: translate(desc, self.language) for name, desc in data['recipes'].items()}
                for week in data['weeks']:
                    for day in week:
                        day['side'] = translate(day['side'], self.language)
                value = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
            self.output.append(value)
            return
        # Dish names are shared data, never passed to a translation catalog.
        dish_name = (self.stack and self.stack[-1][1].get('id') == 'lunch-special-title') or (self.stack and self.stack[-1][0] == 'h3'
                     and any('dish-title' in a.get('class', '').split() for _, a in self.stack))
        self.output.append(escape(value if dish_name else translate(value, self.language), quote=False))


def language_links(page, language, mobile=False):
    label = CATALOGS[language]['runtime']['choose_language']
    items = []
    for code, config in CONFIG['languages'].items():
        current = ' aria-current="true"' if code == language else ''
        items.append(f'<a href="{route(page, code)}" lang="{code}" hreflang="{code}" aria-label="{config["name"]}"{current}>{code.upper()}</a>')
    return f'<div class="language-switch{ " language-switch-mobile" if mobile else ""}" role="navigation" aria-label="{label}">' + ''.join(items) + '</div>'


def bind_business(html, page):
    """Legacy DE copy is the translation key; all rendered facts use one source."""
    for original, field in sorted(CONFIG['business_tokens'].items(), key=lambda x: -len(x[0])):
        value = BUSINESS
        for key in field.split('.'):
            value = value[key]
        html = html.replace(original, escape(str(value), quote=True))
    # Scope offer prices: never rewrite a menu item with the same amount.
    if page == 'mittagstisch':
        html = html.replace('<h3 id="lunch-special-title">Espresso &amp; Tiramisu</h3>', '<h3 id="lunch-special-title">' + escape(BUSINESS['lunch']['special_name']) + '</h3>')
        html = html.replace('<p>4,90 €</p>', '<p>' + escape(BUSINESS['lunch']['special_price']) + '</p>')
    if page == 'bestellen':
        html = html.replace('20 €', escape(BUSINESS['delivery_minimum']))
    for original, hours in zip(['11:30–14:00', '17:00–22:30'], BUSINESS['opening_times']):
        html = html.replace(original, '–'.join(hours))
    return html


def document(html, page, language, site_url):
    catalog = CATALOGS[language]
    title, description = catalog['seo'][page]['title'], catalog['seo'][page]['description']
    # Replace metadata before parsing; the body translator must not reinterpret it.
    head, body = html.split('</head>', 1)
    head = re.sub(r'<title>.*?</title>', '<title>' + escape(title) + '</title>', head, flags=re.S)
    head = re.sub(r'<meta name="description"[^>]*>', '<meta name="description" content="' + escape(description, quote=True) + '">', head)
    for prop, value in {'og:title': title, 'og:description': description, 'og:locale': CONFIG['languages'][language]['locale'], 'og:url': site_url + route(page, language), 'og:image': site_url + '/assets/hero.webp', 'og:image:alt': catalog['runtime']['social_image_alt']}.items():
        head = re.sub(r'<meta property="' + re.escape(prop) + r'"[^>]*>', '', head)
        head += '<meta property="' + prop + '" content="' + escape(value, quote=True) + '">'
    head = re.sub(r'<link rel="canonical"[^>]*>', '', head)
    head += f'<link rel="canonical" href="{site_url}{route(page, language)}">'
    for code, config in CONFIG['languages'].items():
        head += f'<link rel="alternate" hreflang="{code}" href="{site_url}{route(page, code)}">'
        if code != language:
            head += f'<meta property="og:locale:alternate" content="{config["locale"]}">'
    head += f'<link rel="alternate" hreflang="x-default" href="{site_url}{route(page, "de")}">'
    head = head.replace('<html lang="de">', f'<html lang="{language}">')
    # Absolute assets share one cache entry across DE and EN.
    if language != 'de':
        head = re.sub(r'(href|src)="(?!https?:|/|#)([^\"]+)"', r'\1="/\2"', head)
        parser = LocalizedHTML(language)
        parser.feed(body)
        body = ''.join(parser.output)
    body = body.replace('</nav>\n<button class="nav-toggle"', language_links(page, language) + '</nav>\n<button class="nav-toggle"', 1)
    mobile = re.search(r'(<div class="mobile-menu-top">.*?</button></div>)', body, re.S)
    if mobile:
        body = body[:mobile.end()] + language_links(page, language, True) + body[mobile.end():]
    body = body.replace('<noscript><nav class="nojs-nav"', '<noscript>' + language_links(page, language, True) + '<nav class="nojs-nav"', 1)
    head += f'<link rel="stylesheet" href="/i18n.css?v={hashlib.sha256((ROOT / "i18n.css").read_bytes()).hexdigest()[:12]}">'
    runtime = catalog['runtime']
    head += '<script id="alberto-i18n" type="application/json">' + json.dumps(runtime, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c') + '</script>'
    def schema(match):
        value = json.loads(match[1])
        value.update({'@id': site_url + '/#restaurant', 'name': BUSINESS['name'], 'telephone': BUSINESS['phone'], 'email': BUSINESS['email'], 'address': {'@type': 'PostalAddress', **BUSINESS['address']}, 'url': site_url + '/', 'image': site_url + '/assets/hero.webp', 'hasMenu': site_url + route('speisekarte', language)})
        value['openingHoursSpecification'] = [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': BUSINESS['opening_days'], 'opens': start, 'closes': end} for start, end in BUSINESS['opening_times']]
        return '<script type="application/ld+json">' + json.dumps(value, ensure_ascii=False).replace('<', r'\u003c') + '</script>'
    head = re.sub(r'<script type="application/ld\+json">(.*?)</script>', schema, head, flags=re.S)
    webpage = {'@context': 'https://schema.org', '@type': 'WebPage', '@id': site_url + route(page, language) + '#webpage', 'url': site_url + route(page, language), 'name': title, 'description': description, 'inLanguage': language, 'about': {'@id': site_url + '/#restaurant'}}
    head += '<script type="application/ld+json">' + json.dumps(webpage, ensure_ascii=False).replace('<', r'\u003c') + '</script>'
    result = head + '</head>' + body
    for filename in ['script.js', 'mittagstisch.js']:
        digest = hashlib.sha256((ROOT / filename).read_bytes()).hexdigest()[:12]
        result = result.replace('src="' + filename + '"', 'src="/' + filename + '?v=' + digest + '"').replace('src="/' + filename + '"', 'src="/' + filename + '?v=' + digest + '"')
    return bind_business(result, page)


def output_file(page, language):
    path = route(page, language)
    return ROOT / (path.lstrip('/') + 'index.html' if path.endswith('/') else path.lstrip('/') + '.html')


def sitemap(site_url):
    rows = []
    for page in CONFIG['pages']:
        links = ''.join(f'<xhtml:link rel="alternate" hreflang="{code}" href="{site_url}{route(page, code)}"/>' for code in CONFIG['languages'])
        links += f'<xhtml:link rel="alternate" hreflang="x-default" href="{site_url}{route(page, "de")}"/>'
        for language in CONFIG['languages']:
            rows.append(f'<url><loc>{site_url}{route(page, language)}</loc>{links}</url>')
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">' + ''.join(rows) + '</urlset>\n'
