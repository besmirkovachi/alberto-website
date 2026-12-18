#!/usr/bin/env python3
"""Build the static Alberto website. Python 3 standard library only."""
from pathlib import Path
from html import escape
import argparse
import json
import os
import re
from urllib.parse import urlsplit
from social import social_links
from i18n import CONFIG, CATALOGS, BUSINESS, document, output_file, sitemap

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = os.environ.get('SITE_URL', 'https://restaurantalberto.de').rstrip('/')
INDEXABLE = os.environ.get('SITE_INDEXABLE', '1') == '1'
if SITE_URL:
    parsed = urlsplit(SITE_URL)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username
            or parsed.password or parsed.query or parsed.fragment):
        raise SystemExit('SITE_URL must be an HTTPS website URL without credentials, query, or fragment.')
if INDEXABLE and not SITE_URL:
    raise SystemExit('Set the confirmed SITE_URL before enabling search indexing.')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--page', choices=['mittagstisch'], help='Build only the lunch page; leave all other output intact.')
args = parser.parse_args()
PAGES = tuple(CONFIG['pages'])
NAV = [('speisekarte','Speisekarte'),('ueber-uns','Über uns'),('galerie','Galerie'),('feiern','Private Feiern'),('bestellen','Lieferung'),('kontakt','Kontakt')]
HEADER_NAV = [NAV[0], ('mittagstisch', 'Mittagstisch'), *NAV[1:]]
SIZES = {'hero':(1536,1024),'pizza':(1024,1536),'antipasti':(1024,1536),'steak':(1024,1536),'dessert':(1536,1152),'fish':(1536,1152),'risotto':(1152,1536),'pasta':(1152,1536),'room':(1152,1536),'room2':(1152,1536),'room3':(1152,1536),'event':(1152,1536)}
SIZES.update({
    'alberto-gastraum-weinregal-tisch': (1200, 1600),
    'alberto-gastraum-lange-tafel': (1200, 1600),
    'alberto-gastraum-vierertisch': (1200, 1600),
    'alberto-tischdekoration-rose-leuchte': (1200, 1600),
    'alberto-gastraum-tafel-am-fenster': (1200, 1600),
    'alberto-gastraum-tisch-am-fenster': (1200, 1600),
})
SIZES.update({'alberto-grillplatten-gemuese': (1152, 1536), 'alberto-pizzen-auswahl': (1152, 1536), 'alberto-feierraum-gedeckte-tische': (1152, 1536), 'alberto-fleischgerichte-kroketten': (1152, 1536), 'alberto-terrasse-abendhimmel': (1536, 1152), 'alberto-terrasse-abendbeleuchtung': (1536, 1152), 'alberto-desserts-tiramisu': (1152, 1536), 'alberto-tisch-rose-abendlicht': (1152, 1536), 'alberto-gastraum-abendstimmung': (1152, 1536), 'alberto-salat-gemuese': (1200, 1600), 'alberto-feierraum-tafeln': (1152, 1536), 'alberto-steak-kroketten': (1152, 1536), 'alberto-fischfilets-gemuese': (1152, 1536)})
SIZES.update({'alberto-risotto-zwiebelringe': (1024, 1536), 'alberto-pasta-garnelen': (1067, 1600), 'alberto-schnitzel-pasta': (1024, 1536), 'alberto-pizza-kaese-tisch': (1067, 1600), 'alberto-dessert-beerensauce': (1066, 1600), 'alberto-lachs-zitrone-reis': (1067, 1600), 'alberto-fleisch-gemuese-kraeuterbutter': (1152, 1536), 'alberto-steak-pasta-gemuese': (1152, 1536), 'alberto-feierraum-rote-servietten': (1152, 1536), 'alberto-pizzen-vor-ofen': (1536, 1152), 'alberto-paniertes-fleisch-pommes': (1152, 1536), 'alberto-antipasti-platte': (1152, 1536), 'alberto-bandnudeln-sauce': (1067, 1600), 'alberto-pizza-pilze-oliven': (1067, 1600), 'alberto-pizza-hasenform': (1152, 1536), 'alberto-schnitzel-pommes-platte': (1067, 1600), 'alberto-salamipizza-pasta': (1024, 1536), 'alberto-ofenauflauf-terrasse': (1024, 1536)})
SIZES.update({'alberto-schokoladenkuchen-eis-dessertteller': (1152, 1536), 'alberto-schokoladenkuchen-eis-nahaufnahme': (1152, 1536)})
MAP = 'https://www.google.com/maps/search/?api=1&amp;query=Ristorante+Pizzeria+Alberto+Holzmattenweg+13+Weil+am+Rhein'

def photo(name, alt, cls='', eager=False):
    w,h = SIZES[name]
    return f'<img class="{cls}" src="assets/{name}.webp" srcset="assets/responsive/{name}-480.webp 480w, assets/responsive/{name}-960.webp 960w, assets/{name}.webp {w}w" sizes="(max-width: 700px) 100vw, (max-width: 1100px) 70vw, 55vw" width="{w}" height="{h}" alt="{escape(alt, quote=True)}" loading="{"eager" if eager else "lazy"}" decoding="async" {"fetchpriority=high" if eager else ""}>'

def image_token(match):
    parts=[part.strip() for part in match.group(1).split('|')]
    parts[1]=' '.join(parts[1].split())
    return photo(parts[0],parts[1],parts[2] if len(parts)>2 else '',len(parts)>3 and parts[3]=='eager')

def nav(page, mobile=False, items=None, menu_dialog=False):
    links = ([('index','Startseite')]+HEADER_NAV) if mobile else (NAV if items is None else items)
    if menu_dialog:
        mobile_order = ('index', 'speisekarte', 'mittagstisch', 'bestellen', 'feiern', 'ueber-uns', 'galerie', 'kontakt')
        by_slug = dict(links)
        links = [(slug, by_slug[slug]) for slug in mobile_order]
    return ''.join(f'<a href="{'/' if slug == 'index' else '/' + slug}" {"aria-current=page" if slug==page else ""}><span>{label}</span>{"<span aria-hidden=true>↗</span>" if mobile else ""}</a>' for slug,label in links)

def header(page):
    return f'''<a class="skip-link" href="#main">Zum Inhalt springen</a>
<header class="site-header"><div class="header-inner">
<nav class="desktop-nav nav-left" aria-label="Restaurant entdecken">{nav(page,items=HEADER_NAV[:4])}</nav>
<a class="brand" href="/" aria-label="Alberto Ristorante · Pizzeria – Startseite"><img src="assets/logo.png" alt="Alberto" width="1600" height="300"><span>RISTORANTE · PIZZERIA</span></a>
<nav class="desktop-nav nav-right" aria-label="Besuch planen">{nav(page,items=HEADER_NAV[4:])}</nav>
<button class="nav-toggle" aria-haspopup="dialog" aria-controls="mobile-menu" aria-expanded="false"><span>Menü</span><span class="menu-lines" aria-hidden="true"></span></button>
</div></header>
<dialog class="mobile-menu" id="mobile-menu" aria-label="Hauptnavigation"><div class="mobile-menu-top"><span class="eyebrow">Benvenuti da Alberto</span><button class="icon-button menu-close" aria-label="Menü schließen">×</button></div><nav aria-label="Mobile Hauptnavigation">{nav(page,True,menu_dialog=True)}</nav><div class="mobile-menu-bottom"><span class="tricolore" aria-hidden="true"></span><p>Ein Stück Italien.<br>Mitten in Weil am Rhein.</p><a href="tel:+4976216869205">+49 7621 686 92 05 ↗</a></div></dialog>
<noscript><nav class="nojs-nav" aria-label="Seitennavigation">{nav(page,True)}</nav></noscript>'''

def footer(page=""):
    mobile_target = "/bestellen" if page == "speisekarte" else "/speisekarte"
    mobile_label = "Bestellen" if page == "speisekarte" else "Speisekarte"
    call_label = "Reservieren" if page in ("kontakt", "feiern") else "Anrufen"
    call_icon = '<svg class="arrow-icon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.12.96.35 1.9.69 2.79a2 2 0 0 1-.45 2.11L8.09 9.89a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.89.34 1.83.57 2.79.69A2 2 0 0 1 22 16.92z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>' if page in ("kontakt", "feiern") else "↗"
    mobile_icon = '<svg class="arrow-icon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><rect x="3" y="3" width="18" height="18" rx="2" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="8" cy="8" r="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="m21 15-5-5L5 21" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>' if page == "feiern" else "↗"
    if page == "feiern":
        mobile_target = "/galerie"
        mobile_label = "Galerie"
    return f'''<footer class="site-footer"><div class="container footer-top"><div class="footer-intro"><span class="eyebrow">A presto, bei Alberto.</span><p class="footer-heading">Das gute Leben<br>beginnt am <em>Tisch.</em></p><span class="tricolore" aria-hidden="true"></span></div><div><h2>Hier sind wir</h2><address>Ristorante Pizzeria Alberto<br>Holzmattenweg 13<br>79576 Weil am Rhein</address><a class="subtle-link" href="{MAP}" target="_blank" rel="noopener noreferrer">Route planen ↗</a></div><div><h2>Unsere Öffnungszeiten</h2><p>Mo, Di & Do–So<br>11:30–14:00 · 17:00–22:30</p><p class="footer-muted">Mittwoch Ruhetag</p><a href="tel:+4976216869205">+49 7621 686 92 05</a></div></div><nav class="container footer-nav" aria-label="Weitere Seiten">{nav('')}</nav><div class="container footer-bottom"><a class="footer-logo" href="/" aria-label="Alberto – Startseite"><img src="assets/logo.png" width="1600" height="300" alt="Alberto"></a><div class="footer-social"><p class="eyebrow">Alberto auf Social Media</p>{social_links()}</div><div class="legal-links"><a href="/impressum">Impressum</a><a href="/datenschutz">Datenschutz</a><span>© Alberto</span></div></div></footer>
<div class="mobile-actions"><a href="tel:+4976216869205"><span aria-hidden="true">{call_icon}</span> {call_label}</a><a href="{mobile_target}">{mobile_label} <span aria-hidden="true">{mobile_icon}</span></a></div>
<dialog class="lightbox" id="lightbox" aria-label="Bildergalerie"><button class="icon-button lightbox-close" aria-label="Bild schließen">×</button><div class="lightbox-stage"><button class="icon-button lightbox-prev" aria-label="Vorheriges Bild">←</button><figure><img alt=""><figcaption id="lightbox-caption" aria-live="polite"></figcaption></figure><button class="icon-button lightbox-next" aria-label="Nächstes Bild">→</button></div></dialog>'''

def contact():
    return f'''<section class="visit section-space" aria-labelledby="visit-title"><div class="container visit-grid"><div class="reveal"><p class="eyebrow"><span class="tiny-dot"></span> Ci vediamo</p><h2 id="visit-title">Ein guter Ort.<br>Für eine <em>gute Zeit.</em></h2><p>Mittags eine kleine Auszeit. Abends noch ein bisschen bleiben.<br class="desktop-only"> Wir freuen uns auf Sie.</p><a class="text-link" href="/kontakt">Kontakt & Anfahrt <span aria-hidden="true">↗</span></a></div><div class="visit-details reveal"><div><span class="eyebrow">Besuchen</span><address>Holzmattenweg 13<br>79576 Weil am Rhein</address><a class="subtle-link" href="{MAP}" target="_blank" rel="noopener noreferrer">Route planen ↗</a></div><div><span class="eyebrow">Genießen</span><p>Mo, Di & Do–So<br>11:30–14:00 · 17:00–22:30</p><span class="muted">Mittwoch Ruhetag</span></div><a class="visit-phone" href="tel:+4976216869205">+49 7621 686 92 05 <span aria-hidden="true">↗</span></a></div></div></section>'''

def menu():
    categories=json.loads((ROOT/'menu.json').read_text())
    # Category order, printed notes and variants follow Alberto's 2026 PDF.
    group_labels={
        'SPAGHETTI':'Spaghetti', 'PENNE':'Penne', 'GNOCCHI':'Gnocchi',
        'TORTELLONI':'Tortelloni', 'TAGLIATELLE':'Tagliatelle',
        'Vom KALB / SCHWEIN':'Vom Kalb / Schwein', 'Vom RIND':'Vom Rind',
        'ALKOHOLFREIE GETRÄNKE':'Alkoholfreie Getränke', 'FLASCHEN':'Flaschen',
        'WARME GETRÄNKE':'Warme Getränke', 'VOM FASS':'Vom Fass',
        'FLASCHEN (0,75 l)':'Flaschen · 0,75 l', 'OFFENE':'Offene Weine',
    }
    sidebar='<aside class="menu-sidebar"><p class="eyebrow">Worauf haben Sie Lust?</p><div class="menu-category-picker js-only"><label for="menu-category-select">Kategorie wählen</label><select id="menu-category-select" aria-controls="menu-list"><option value="all">Alles entdecken</option>'
    for category in categories:
        sidebar+=f'<option value="{escape(category["id"],quote=True)}">{escape(category["title"])}</option>'
    sidebar+='</select></div><nav aria-label="Speisekartenkategorien" tabindex="0" data-lenis-prevent><a href="#menu-list" data-category="all" aria-current="true">Alles entdecken <span>↗</span></a>'
    for category in categories:
        key,label,items=category['id'],category['title'],category['items']
        sidebar+=f'<a href="#{escape(key,quote=True)}" data-category="{escape(key,quote=True)}">{escape(label)}<span>{len(items):02}</span></a>'
    sidebar+='</nav><span class="tricolore" aria-hidden="true"></span><p class="menu-sidebar-note">Gutes Essen.<br>Ganz nach Ihrem Geschmack.</p></aside>'
    result=f'<div class="menu-layout container">{sidebar}<div id="menu-list" class="menu-list"><div class="menu-search js-only"><label for="dish-search">Lieblingsgericht finden</label><div class="search-field"><span aria-hidden="true">⌕</span><input id="dish-search" type="search" placeholder="Zum Beispiel Pizza, Carbonara …" autocomplete="off" enterkeyhint="search" spellcheck="false"><button type="button" id="clear-search" aria-label="Suche zurücksetzen" hidden>×</button></div><p id="menu-count" class="muted" role="status"></p></div><div id="no-results" hidden><h2>Nichts gefunden?</h2><p>Versuchen Sie einen anderen Suchbegriff oder entdecken Sie die ganze Karte.</p><button class="button" id="reset-menu">Alle Gerichte anzeigen ↗</button></div>'
    for category in categories:
        key,label,items=category['id'],category['title'],category['items']
        result+=f'<section class="menu-category" id="{escape(key,quote=True)}" data-menu-category="{escape(key,quote=True)}" aria-labelledby="title-{escape(key,quote=True)}">'
        if key=='desserts':
            result+='<span id="dolci" class="menu-anchor-alias" aria-hidden="true"></span>'
        result+=f'<div class="menu-category-heading"><h2 id="title-{escape(key,quote=True)}">{escape(label)}</h2>'
        if category.get('subtitle'): result+=f'<span>{escape(category["subtitle"])}</span>'
        result+='</div>'
        if category.get('note'): result+=f'<p class="menu-category-note">{escape(category["note"])}</p>'
        result+='<div class="menu-items">'
        for item in items:
            group=item.get('group','')
            variants=item.get('variants',[])
            sizes=' '.join(v['size'] for v in variants) if variants else item.get('size','')
            # Shared portion notes (e.g. Familienpizza Ø 50 cm) must not make
            # every product in the category match a specific dish's name.
            search=' '.join([item['name'],item['description'],group,label,sizes])
            result+=f'<article class="menu-item" data-source-page="{int(item["source_page"])}" data-source-row="{int(item["source_row"])}" data-group="{escape(group,quote=True)}" data-search="{escape(search,quote=True)}">'
            if group in group_labels: result+=f'<span class="dish-group">{escape(group_labels[group])}</span>'
            result+=f'<div class="dish-title"><h3>{escape(item["name"])}</h3>'
            if not variants: result+=f'<span class="dish-price">{escape(item["price"])}</span>'
            result+='</div>'
            if variants:
                result+='<ul class="dish-variants" aria-label="Größen und Preise">'
                for variant in variants:
                    result+=f'<li><span class="dish-size">{escape(variant["size"])}</span><span class="dish-price">{escape(variant["price"])}</span></li>'
                result+='</ul>'
            elif item.get('size'): result+=f'<span class="dish-size">{escape(item["size"])}</span>'
            if item['description']: result+=f'<p>{escape(item["description"])}</p>'
            result+='</article>'
        result+='</div></section>'
    result+='''<details class="allergens"><summary>Allergene & Zusatzstoffe <span aria-hidden="true">+</span></summary><p>Die Kennzeichnungen sind aus der bereitgestellten Speisekarte übernommen. Bei Allergien oder Unverträglichkeiten wenden Sie sich bitte vor der Bestellung an unser Team. Unsere separate Allergenkarte gibt Auskunft über die Zutaten.</p><p>Auch bei sorgfältiger Zubereitung können Spuren anderer Stoffe enthalten sein.</p><p><a class="text-link" href="tel:+4976216869205">Fragen zur Speisekarte? Anrufen ↗</a></p></details><p class="menu-footnote">Alle Preise in Euro inklusive Mehrwertsteuer. Für Online-Bestellungen gelten die Preise der jeweiligen Bestellplattform. Verfügbarkeit bitte vor Ort oder bei der Bestellung erfragen.</p></div></div>'''
    return result

GALLERY=[('pizza','Pizza mit Rucola und gehobeltem Parmesan','kueche','Pizza, amore e basta.'),('room','Festlich gedeckte Tische im separaten Raum im Obergeschoss','raeume','Platz für Ihre Menschen.'),('risotto','Risotto vor dem leuchtenden Alberto-Schriftzug','kueche','Ein Teller. Ganz viel Italien.'),('hero','Pizza und Fleischgericht auf einem gedeckten Tisch bei Alberto','kueche','Gemeinsam schmeckt’s besser.'),('antipasti','Antipasti mit Käse, Tomaten und italienischem Aufschnitt','kueche','Ein guter Anfang.'),('room2','Heller Feierraum mit einer langen gedeckten Tafel','raeume','Ein besonderer Rahmen.'),('dessert','Auf einem Teller angerichtete Desserts','kueche','La dolce vita.'),('fish','Fischfilets mit Pasta und Gemüse','kueche','Noch mehr zu entdecken.'),('room3','Blick in den separaten Raum mit gedeckten Tischen','raeume','Zeit, zusammenzukommen.'),('steak','Fleischgericht und Pizza am Tisch','kueche','Für den großen Appetit.')]

GALLERY.extend([
    ('alberto-gastraum-weinregal-tisch', 'Gedeckter Holztisch mit roter Rose, Tischleuchte und Weinregal im Ristorante Pizzeria Alberto', 'raeume', 'Ein Tisch zum Wohlfühlen.'),
    ('alberto-gastraum-lange-tafel', 'Lange gedeckte Tafel mit dunklen Stühlen und warmen Tischleuchten bei Alberto', 'raeume', 'Gemeinsam am langen Tisch.'),
    ('alberto-gastraum-vierertisch', 'Blick von oben auf einen gedeckten Vierertisch mit Tischleuchte und roter Rose bei Alberto', 'raeume', 'Für einen gemeinsamen Abend.'),
    ('alberto-tischdekoration-rose-leuchte', 'Tischdekoration mit roter Rose, schwarzer Tischleuchte und gefalteten Servietten bei Alberto', 'raeume', 'Liebevolle Details am Tisch.'),
    ('alberto-gastraum-tafel-am-fenster', 'Lange gedeckte Tafel mit Tischleuchten vor den Fenstern im Gastraum von Alberto', 'raeume', 'Platz für gute Gespräche.'),
    ('alberto-gastraum-tisch-am-fenster', 'Gedeckter Holztisch am Fenster mit roter Rose und warmer Tischbeleuchtung bei Alberto', 'raeume', 'Ein gemütlicher Platz am Fenster.'),
])

GALLERY.extend([('alberto-grillplatten-gemuese', 'Fleischplatten mit Gemüse und Beilagen in der Küche von Alberto', 'kueche', 'Frisch angerichtet.'), ('alberto-pizzen-auswahl', 'Vier frisch gebackene Pizzen mit unterschiedlichem Belag bei Alberto', 'kueche', 'Pizza für jeden Geschmack.'), ('alberto-feierraum-gedeckte-tische', 'Gedeckte Tische mit weißen Tischdecken und gefalteten Servietten im Feierraum', 'raeume', 'Bereit für gemeinsame Momente.'), ('alberto-fleischgerichte-kroketten', 'Angerichtete Fleischgerichte mit Kroketten und Gemüse in der Küche', 'kueche', 'Mit Sorgfalt angerichtet.'), ('alberto-terrasse-abendhimmel', 'Terrasse von Alberto mit Tischen und Sonnenschirmen unter rosa Abendhimmel', 'raeume', 'Abendstimmung auf der Terrasse.'), ('alberto-terrasse-abendbeleuchtung', 'Beleuchtete Terrasse mit Sitzplätzen und Sonnenschirmen in der Abenddämmerung', 'raeume', 'Den Abend draußen genießen.'), ('alberto-desserts-tiramisu', 'Dessertteller mit Tiramisu und weiteren süßen Nachspeisen bei Alberto', 'kueche', 'Ein süßer Abschluss.'), ('alberto-tisch-rose-abendlicht', 'Gedeckter Tisch mit roter Rose und warmer Tischleuchte am Fenster', 'raeume', 'Ein gemütlicher Abend.'), ('alberto-gastraum-abendstimmung', 'Gastraum mit gedeckten Tischen und dekorativen Blüten an der Decke', 'raeume', 'Willkommen bei Alberto.'), ('alberto-salat-gemuese', 'Bunter Salatteller mit Blattsalat, Gurke, Tomate und geraspelten Karotten', 'kueche', 'Bunt und frisch.'), ('alberto-feierraum-tafeln', 'Blick auf gedeckte Tafeln mit weißen Tischdecken im separaten Feierraum', 'raeume', 'Raum für Ihre Feier.'), ('alberto-steak-kroketten', 'Aufgeschnittenes Steak mit Kroketten und Gemüse auf weißen Tellern', 'kueche', 'Für besondere Genussmomente.'), ('alberto-fischfilets-gemuese', 'Angerichtete Fischfilets mit Gemüse auf rechteckigen Tellern', 'kueche', 'Ein Blick in unsere Küche.')])

GALLERY.extend([('alberto-risotto-zwiebelringe', 'Risotto mit gebratenen Zwiebelringen und frischen Kräutern auf einem weißen Teller', 'kueche', 'Ein Moment zum Genießen.'), ('alberto-pasta-garnelen', 'Bandnudeln mit Garnelen und Basilikum auf einer länglichen Platte', 'kueche', 'Pasta und Meeresgenuss.'), ('alberto-schnitzel-pasta', 'Paniertes Schnitzel mit Pasta auf einer länglichen Platte', 'kueche', 'Herzhaft genießen.'), ('alberto-pizza-kaese-tisch', 'Frisch gebackene Pizza mit Käse auf dem gedeckten Tisch', 'kueche', 'Pizza bei Alberto.'), ('alberto-dessert-beerensauce', 'Cremiges Dessert mit Beerensauce, Beeren und Minze', 'kueche', 'Ein fruchtiger Abschluss.'), ('alberto-lachs-zitrone-reis', 'Lachsfilet mit Zitronenscheiben, Reis und Gemüse', 'kueche', 'Frisch auf den Teller.'), ('alberto-fleisch-gemuese-kraeuterbutter', 'Fleischgericht mit Gemüse und Kräuterbutter auf einem weißen Teller', 'kueche', 'Mit Liebe angerichtet.'), ('alberto-steak-pasta-gemuese', 'Aufgeschnittenes Steak mit Pasta, Gemüse und Kräuterbutter', 'kueche', 'Genuss auf einem Teller.'), ('alberto-feierraum-rote-servietten', 'Lange festlich gedeckte Tafel mit roten Servietten im Feierraum', 'raeume', 'Gemeinsam feiern.'), ('alberto-pizzen-vor-ofen', 'Drei frisch gebackene Pizzen vor dem Pizzaofen', 'kueche', 'Direkt aus unserer Küche.'), ('alberto-paniertes-fleisch-pommes', 'Paniertes Fleischgericht mit Pommes frites und Zitronenspalte', 'kueche', 'Ein herzhafter Klassiker.'), ('alberto-antipasti-platte', 'Antipasti-Platte mit Aufschnitt, Mozzarella, Tomaten und gegrilltem Gemüse', 'kueche', 'Genuss zum Teilen.'), ('alberto-bandnudeln-sauce', 'Bandnudeln in Sauce mit frischen Kräutern auf einem weißen Teller', 'kueche', 'Pasta, ganz Alberto.'), ('alberto-pizza-pilze-oliven', 'Pizza mit Pilzen, Oliven und weiterem Belag auf dem Tisch', 'kueche', 'Zeit für Pizza.'), ('alberto-pizza-hasenform', 'Pizza in Hasenform mit Tomaten, Käse und Oliven', 'kueche', 'Pizza mit einem Lächeln.'), ('alberto-schnitzel-pommes-platte', 'Paniertes Schnitzel mit Pommes frites auf einer länglichen Platte', 'kueche', 'Für den großen Appetit.'), ('alberto-salamipizza-pasta', 'Salamipizza und ein Pastagericht auf der Küchentheke', 'kueche', 'Pizza und Pasta.'), ('alberto-ofenauflauf-terrasse', 'Goldbraun überbackenes Gericht in einer weißen Form auf der Terrasse', 'kueche', 'Ofenfrisch genießen.')])

GALLERY.extend([('alberto-schokoladenkuchen-eis-dessertteller', 'Vier Dessertteller mit Schokoladenkuchen, Eis und Fruchtgarnitur bei Alberto', 'kueche', 'Süße Momente zum Teilen.'), ('alberto-schokoladenkuchen-eis-nahaufnahme', 'Schokoladenkuchen mit Eis, Minze und Fruchtgarnitur auf einem Dessertteller', 'kueche', 'Schokolade und Eis zum Abschluss.')])

def gallery():
    out='<div class="gallery-filters js-only" role="group" aria-label="Galerie filtern"><button data-gallery-filter="all" aria-pressed="true">Alle Einblicke</button><button data-gallery-filter="kueche" aria-pressed="false">Unsere Küche</button><button data-gallery-filter="raeume" aria-pressed="false">Unsere Räume</button></div><p class="sr-only" id="gallery-count" role="status"></p><div class="gallery-grid">'
    for i,(name,alt,category,caption) in enumerate(GALLERY):
        out+=f'<figure class="gallery-tile reveal" data-gallery-category="{category}"><a href="assets/{name}.webp" data-lightbox data-caption="{caption}" aria-label="{escape(alt)} – vergrößern">{photo(name,alt)}<span class="gallery-expand" aria-hidden="true">↗</span></a><figcaption><span>{caption}</span><span>{i+1:02}</span></figcaption></figure>'
    return out+'</div>'

schema={'@context':'https://schema.org','@type':'Restaurant','name':'Ristorante Pizzeria Alberto','telephone':'+4976216869205','email':'info@restaurant-alberto.de','servesCuisine':'Italian','address':{'@type':'PostalAddress','streetAddress':'Holzmattenweg 13','postalCode':'79576','addressLocality':'Weil am Rhein','addressCountry':'DE'},'openingHoursSpecification':[{'@type':'OpeningHoursSpecification','dayOfWeek':['Monday','Tuesday','Thursday','Friday','Saturday','Sunday'],'opens':start,'closes':end} for start,end in [('11:30','14:00'),('17:00','22:30')]]}
if SITE_URL: schema.update(url=SITE_URL,image=SITE_URL+'/assets/hero.webp',hasMenu=SITE_URL+'/speisekarte')

# Homepage-only festive notice; expire at midnight Europe/Berlin on 2 Jan 2027.
HOLIDAY_HOURS_HEAD = "<style>.holiday-hours{display:none;background:#f5f1e8;color:#173b2e;border-bottom:1px solid #ded5c7}.holiday-hours-active .holiday-hours{display:block}.holiday-hours__inner{max-width:76rem;margin:auto;padding:20px clamp(18px,5vw,40px) 18px;display:grid;grid-template-columns:1fr 1.65fr;align-items:center;gap:14px 36px}.holiday-hours__eyebrow{margin:0 0 3px;color:#8f4437;font:600 .65rem/1.35 Manrope,sans-serif;letter-spacing:.045em;text-transform:uppercase}.holiday-hours h2{margin:0;font:500 clamp(1.7rem,5vw,2.4rem)/1.05 \"Cormorant Garamond\",Georgia,serif;color:inherit}.holiday-hours dl{margin:0;font:400 clamp(.73rem,2.95vw,.85rem)/1.25 Manrope,sans-serif}.holiday-hours__row{display:grid;grid-template-columns:1fr auto;align-items:baseline;gap:7px;border-top:1px solid #dad2c5;padding:6px 0}.holiday-hours dt{font-weight:600}.holiday-hours dd{margin:0;text-align:right}.holiday-hours__row--closed dd{color:#8f4437}.holiday-hours__row:last-child dd{font-weight:600}@media(max-width:720px){.holiday-hours__inner{display:block;padding-top:14px;padding-bottom:12px}.holiday-hours dl{margin-top:8px}}</style><script>(()=>{const timeLeft=Date.UTC(2027,0,1,23)-Date.now();if(timeLeft<=0)return;const root=document.documentElement;root.classList.add(\"holiday-hours-active\");if(timeLeft<2147483647)setTimeout(()=>root.classList.remove(\"holiday-hours-active\"),timeLeft);})();</script>"
HOLIDAY_HOURS_MARKUP = {
    "de": "<aside class=\"holiday-hours\" aria-labelledby=\"holiday-hours-title\"><div class=\"holiday-hours__inner\"><div><p class=\"holiday-hours__eyebrow\">Weihnachten &amp; Neujahr</p><h2 id=\"holiday-hours-title\">Öffnungszeiten</h2></div><dl><div class=\"holiday-hours__row holiday-hours__row--closed\"><dt>23.–24. Dezember</dt><dd>Geschlossen</dd></div><div class=\"holiday-hours__row\"><dt>25.–29. Dezember</dt><dd>Geöffnet</dd></div><div class=\"holiday-hours__row holiday-hours__row--closed\"><dt>30.–31. Dezember</dt><dd>Geschlossen</dd></div><div class=\"holiday-hours__row\"><dt>1. Januar</dt><dd>Ab 17:00 Uhr geöffnet</dd></div></dl></div></aside>",
    "en": "<aside class=\"holiday-hours\" aria-labelledby=\"holiday-hours-title\"><div class=\"holiday-hours__inner\"><div><p class=\"holiday-hours__eyebrow\">Christmas &amp; New Year</p><h2 id=\"holiday-hours-title\">Opening hours</h2></div><dl><div class=\"holiday-hours__row holiday-hours__row--closed\"><dt>23–24 December</dt><dd>Closed</dd></div><div class=\"holiday-hours__row\"><dt>25–29 December</dt><dd>Open</dd></div><div class=\"holiday-hours__row holiday-hours__row--closed\"><dt>30–31 December</dt><dd>Closed</dd></div><div class=\"holiday-hours__row\"><dt>1 January</dt><dd>Open from 17:00</dd></div></dl></div></aside>",
    "it": "<aside class=\"holiday-hours\" aria-labelledby=\"holiday-hours-title\"><div class=\"holiday-hours__inner\"><div><p class=\"holiday-hours__eyebrow\">Natale e Capodanno</p><h2 id=\"holiday-hours-title\">Orari di apertura</h2></div><dl><div class=\"holiday-hours__row holiday-hours__row--closed\"><dt>23–24 dicembre</dt><dd>Chiuso</dd></div><div class=\"holiday-hours__row\"><dt>25–29 dicembre</dt><dd>Aperto</dd></div><div class=\"holiday-hours__row holiday-hours__row--closed\"><dt>30–31 dicembre</dt><dd>Chiuso</dd></div><div class=\"holiday-hours__row\"><dt>1° gennaio</dt><dd>Aperto dalle 17:00</dd></div></dl></div></aside>",
    "fr": "<aside class=\"holiday-hours\" aria-labelledby=\"holiday-hours-title\"><div class=\"holiday-hours__inner\"><div><p class=\"holiday-hours__eyebrow\">Noël et Nouvel An</p><h2 id=\"holiday-hours-title\">Horaires d’ouverture</h2></div><dl><div class=\"holiday-hours__row holiday-hours__row--closed\"><dt>23–24 décembre</dt><dd>Fermé</dd></div><div class=\"holiday-hours__row\"><dt>25–29 décembre</dt><dd>Ouvert</dd></div><div class=\"holiday-hours__row holiday-hours__row--closed\"><dt>30–31 décembre</dt><dd>Fermé</dd></div><div class=\"holiday-hours__row\"><dt>1er janvier</dt><dd>Ouvert à partir de 17 h</dd></div></dl></div></aside>"
}

def with_holiday_hours(html, language):
    marker = '<main id="main">'
    if html.count('</head>') != 1 or html.count(marker) != 1:
        raise ValueError('Homepage holiday notice requires a single head and main')
    html = html.replace('</head>', HOLIDAY_HOURS_HEAD + '</head>', 1)
    return html.replace(marker, marker + HOLIDAY_HOURS_MARKUP[language], 1)

rendered = {}
for page in PAGES:
    title = CATALOGS['de']['seo'][page]['title']
    desc = CATALOGS['de']['seo'][page]['description']
    if args.page and page != args.page:
        continue
    body=(ROOT/'templates'/f'{page}.html').read_text()
    body=body.replace('{{SOCIAL}}', social_links()).replace('{{MENU}}',menu() if page=='speisekarte' else '').replace('{{GALLERY}}',gallery() if page=='galerie' else '').replace('{{CONTACT}}',contact())
    body=re.sub(r'\{\{image:([^}]+)\}\}',image_token,body)
    css_files=['premium.css']
    if page == 'mittagstisch':
        css_files.append('mittagstisch.css')
        data = json.loads((ROOT/'templates'/'mittagstisch-menu.json').read_text())
        data['prices'] = BUSINESS['lunch']['prices']
        payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
        body = body.replace('{{LUNCH_DATA}}', payload)
        # Build the calendar and dishes before the parser exposes the notes/footer
        # below them. Same runtime and inline data, without a deferred fetch or
        # a fixed-height placeholder that would fail on closures/translations.
        initializer = (ROOT / 'mittagstisch.js').read_text(encoding='utf-8')
        if re.search(r'</script', initializer, re.IGNORECASE):
            raise ValueError('Unsafe closing script tag in the lunch initializer.')
        body = body.replace('{{LUNCH_INITIALIZER}}', initializer)
    if page == 'speisekarte': css_files.append('menu-premium.css')
    if page in ('ueber-uns','galerie','feiern'): css_files.append('story-pages.css')
    if page in ('bestellen','kontakt','impressum','datenschutz'): css_files.append('service-pages.css')
    if page in ('index','bestellen'): css_files.append('ratings.css')
    if page == 'index': css_files.append('homepage-mittagstisch.css')
    ratings_assets = ''  # Provider links are static; no background ratings requests.
    page_styles=''.join(f'<link rel="stylesheet" href="{name}">' for name in css_files)
    canonical=SITE_URL+('/' if page=='index' else '/'+page) if SITE_URL else ''
    metadata=f'<link rel="canonical" href="{escape(canonical)}"><meta property="og:url" content="{escape(canonical)}">' if canonical else ''
    document_title, document_desc = title, desc
    html=f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#173b2e">
<title>{escape(document_title)}</title><meta name="description" content="{escape(document_desc,quote=True)}"><meta name="robots" content="{"index,follow" if INDEXABLE else "noindex,follow"}">
<meta property="og:type" content="website"><meta property="og:locale" content="de_DE"><meta property="og:site_name" content="Ristorante Pizzeria Alberto"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(desc,quote=True)}"><meta property="og:image" content="{SITE_URL+'/assets/hero.webp' if SITE_URL else 'assets/hero.webp'}"><meta property="og:image:alt" content="Pizza und italienische Küche bei Alberto"><meta name="twitter:card" content="summary_large_image">{metadata}
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="preload" href="assets/fonts/cormorant-garamond-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="assets/fonts/manrope-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="assets/vendor/lenis.css">{page_styles}{ratings_assets}<script src="assets/vendor/gsap.min.js" defer></script><script src="assets/vendor/ScrollTrigger.min.js" defer></script><script src="assets/vendor/lenis.min.js" defer></script><script src="script.js" defer></script><script src="motion.js" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head>
<body class="page-{page}">{header(page)}<main id="main">{body}</main>{footer(page)}</body></html>'''
    arrow='<svg class="arrow-icon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M5 19 19 5M5 5h14v14" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'
    flower='<svg class="flower-icon" viewBox="0 0 100 100" width="50" height="50" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="2"><path d="M50 6v88M6 50h88M19 19l62 62M19 81l62-62"/><circle cx="50" cy="50" r="16"/></g></svg>'
    html=html.replace('↗',arrow).replace('✳',flower)
    for language in CONFIG['languages']:
        destination = output_file(page, language)
        localized = document(html, page, language, SITE_URL)
        rendered[destination] = with_holiday_hours(localized, language) if page == 'index' else localized
# Validate every translation before replacing any generated page.
for destination, content in rendered.items():
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding='utf-8')
if args.page:
    print(f'Built {args.page}.html')
    raise SystemExit(0)
if SITE_URL:
    (ROOT/'sitemap.xml').write_text(sitemap(SITE_URL))
elif (ROOT/'sitemap.xml').exists():
    (ROOT/'sitemap.xml').unlink()
(ROOT/'robots.txt').write_text('User-agent: *\n'+('Allow: /\n\n' if INDEXABLE else 'Disallow: /\n')+(f'Sitemap: {SITE_URL}/sitemap.xml\n' if SITE_URL else ''))
print(f'Built {len(PAGES) * len(CONFIG['languages'])} static pages. Search indexing: {"enabled" if INDEXABLE else "disabled for draft"}.')
