# Raporti DE/EN — version për shqyrtim, jo publikim

U implementuan 20 faqe statike në një projekt të përbashkët: 10 DE dhe 10 EN. Versioni gjerman ruan URL-të, titujt SEO, përshkrimet, përmbajtjen dhe mediat ekzistuese. Anglishtja përdor `/en/` dhe lidhjet përkatëse.

Përzgjedhësi DE/EN punon në çdo faqe, në header desktop dhe në menunë mobile. Ndërrimi ruan faqen përkatëse; navigimi vazhdon në gjuhën e zgjedhur. Kërkimi, filtrat, galeria, kontrollet e videove dhe njoftimet e Mittagstisch janë lokalizuar.

Emrat e 151 artikujve, 153 çmimet, kodet numerike/alergjenët, 92 recetat dhe 192 pozicionet e Mittagstisch kontrollohen kundrejt burimit të përbashkët. Nuk u ndryshuan 49 fotografitë e galerisë, katër videot, CSS-ja ekzistuese, template-et origjinale ose animacionet. Nuk u shtua bibliotekë përkthimi ose shërbim i jashtëm.

## Rezultatet

- Build: 20 faqe; build-i i përsëritur jep rezultat identik. U provua edhe në kopje të izoluar: një ndryshim emri/çmimi del në DE dhe EN; mungesa e përkthimit ndalon build-in përpara shkrimit të faqeve.
- Kontrollet statike: ruajtja e përmbajtjes DE, emrave, çmimeve, mediave, përbërësve/kodeve, canonical, hreflang, Open Graph, Schema dhe sitemap.
- Suita ekzistuese: 21 kontrolle browser kaluan; 6 kontrolle statike/i18n, 8 kontrolle kalendari dhe 5 teste API/Reviews kaluan.
- Responsive: 180 kombinime (20 faqe × 320, 390, 430, 760, 761, 820, 1001, 1024, 1440 px). Pa dalje horizontale ose gabime JavaScript të kapura.
- Ndërrimi i gjuhës: në të gjitha faqet, desktop/mobile; ruan edhe query/fragment me JS. Versioni statik dhe lidhjet DE/EN funksionojnë edhe pa JS.
- Menuja: kërkim sipas përbërësve anglisht, filtra/kategori, rezultate bosh, reset, emra dhe çmime identike.
- Galeria: 49 fotografi, filtër, lightbox, shigjeta tastiere, numërues anglisht.
- Mittagstisch: 20–23 nëntor, ditët normale, e mërkura, fundjava, përzgjedhja manuale, kalimi të shtunën dhe të hënën me faqen hapur, Feiertage/Betriebsferien, DST dhe vitet e ardhshme. Data e simuluar përdoret vetëm në teste/screenshots.
- Recensionet: përmbajtje statike dhe lidhje te ofruesit, pa thirrje API në sfond. API-ja ekzistuese dhe mbrojtja e skedarëve privatë testohen veçmas.

Raportet e ekzekutimeve janë `current-browser.json`, `current-i18n-browser.json`, `current-unit.txt`, `current-lunch-browser.txt`, `current-ratings-browser.txt` dhe `current-ratings.txt` në këtë dosje.

## Gjashtë dështimet e vjetra

| Testi | Shkaku i verifikuar | Përditësimi |
|---|---|---|
| Video autoplay | Kërkonte videon e vetme `#kitchen-video` dhe autoplay, të zëvendësuara më parë me 4 video click-to-play | Kontrollon rendin e të katër videove, zero MP4 para klikimit, playsinline, play/pause dhe ndalimin e videos tjetër |
| Video reduced motion / autoplay blocked | ID dhe modeli i vjetër autoplay | Kontrollon nisjen vetëm me klikim, data-saver/reduced-motion dhe provën e dytë pas refuzimit të play |
| Pozicioni i butonave Hero | Matja zgjidhte butonin desktop të fshehur në mobile | Mat butonin realisht të dukshëm; ruan kontrollet e dimensioneve dhe fotografisë |
| Video pa JavaScript | Kërkonte ID e vjetër dhe controls të vjetra | Kontrollon katër lidhjet origjinale `noscript` drejt MP4 dhe preload none |
| Shiriti mobile Feiern | Priste `/speisekarte`, megjithëse ishte miratuar `/galerie` | Kontrollon destinacionin aktual sipas faqes, pa ndryshuar shiritin |
| HTTP adapter Reviews | Priste një meta endpoint që nuk përdoret nga recensionet statike | Verifikon përmbajtjen statike, mungesën e skriptit/endpoint-it në faqe, plus të njëjtat kontrolle API/cache/privatësi |

Testi i metadata tani lexon veçmas Restaurant dhe WebPage JSON-LD të ri. Testi i fokusit vendos fokusin brenda dialogut përpara provës që elementi në sfond është inert; shmang ndalesën e përkohshme të Tab-it në shiritin e browser-it dhe ruan kontrollin e aksesueshmërisë. U përshtat edhe skripti i veçantë i vjetër Reviews për funksionimin real statik.

## Performanca dhe kufijtë

Shtesa e vlerësuar e transferimit të kompresuar është rreth 1,6 KB për Homepage (HTML + JavaScript + CSS i gjuhëve). Mediat nuk janë dyfishuar; videot nuk kërkohen para ndërveprimit. U regjistruan 36 matje lokale para/pas në Chromium; këto nuk janë Core Web Vitals nga përdorues realë.

Mittagstisch kishte zhvendosje ekzistuese të layout-it gjatë shfaqjes së menusë dinamike: CLS laboratorik deri rreth 0,514 në mobile dhe 0,150 në desktop, i njëjtë para/pas. Nuk u ndryshua dizajni për ta korrigjuar. Matjet LCP ndryshojnë në këtë ambient lokal; nuk pretendojmë përmirësim ose garanci për shpejtësinë në internet. Shih `performance.json` dhe `performance-browser.json`.

**Safari real mbetet për kontrollin tënd:** WebKit nuk ishte i instaluar dhe shkarkimi u bllokua nga rrjeti me 403. Nuk e paraqes Chromium-in mobile si provë për iPhone Safari.

**Imazhi origjinal Mittags-Special:** mbetet i paprekur, përfshirë shkrimin gjerman dhe çmimin e shtypur brenda PNG-së. Titulli i aksesueshëm HTML është përkthyer. Për anglishte edhe brenda imazhit do të duhej një version tjetër i miratuar; nuk u krijua pa leje.

Lidhjet e jashtme të porosive, Google Maps dhe rrjeteve sociale mbeten ato ekzistuese; gjuha brenda shërbimeve të jashtme kontrollohet nga ofruesit e tyre.

Impressum/Datenschutz janë përkthyer duke ruajtur kuptimin e tekstit gjerman ekzistues. Ky implementim nuk rivlerëson ose ndryshon deklaratat origjinale të biznesit mbi ofruesit e tij.

## Gjendja

Versioni është gati për shqyrtim lokal. Kërkohet kontrolli vizual i pronarit në Safari dhe vendimi për tekstin brenda imazhit Mittags-Special përpara publikimit. Nuk u bë merge apo deployment; branch-i Production nuk u ndryshua. Konfigurimi Cloudflare i përdorur është ai që pronari konfirmoi; nuk kemi qasje API për ta verifikuar drejtpërdrejt nga llogaria.

Për hapjen në Windows dhe mirëmbajtjen: [TECHNICAL.md](TECHNICAL.md). Për backup-in e qëndrueshëm dhe checksum: [BACKUP.md](BACKUP.md).
