"""Bouwt de statische site Batterijenwarmte.online uit losse inhoudsbestanden.

Elke pagina in src/ begint met een kopblok:
<!--
titel: ...
omschrijving: ...
-->
en daarna de HTML van de inhoud. Het script zet header, footer en meta-tags eromheen.
"""
import html as htmlmod
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
DOMEIN = "https://batterijenwarmte.online"

# Verificatiecodes van externe diensten, alleen op de homepage
VERIFICATIE_HOME = [
    '<meta name="3efb307be07790a" content="4425164bbe969673188ee0405bc599f6" />',  # Daisycon
]

# Menu: losse links en uitklapmenu's (label, [(href, tekst), ...])
NAV = [
    ("index.html", "Home"),
    ("Onderwerpen", [
        ("zonnepanelen.html", "Zonnepanelen"),
        ("thuisbatterij-vergelijken.html", "Thuisbatterijen"),
        ("warmtepomp.html", "Warmtepompen"),
        ("airco.html", "Airco's"),
        ("isolatie-en-besparen.html", "Isolatie en besparen"),
        ("laadpaal.html", "Laadpalen"),
        ("salderingsregeling-gestopt.html", "Einde salderingsregeling"),
    ]),
    ("Rekentools", [
        ("rekentool-einde-salderen.html", "Wat kost het einde van salderen?"),
        ("rekentool-thuisbatterij.html", "Loont een thuisbatterij?"),
        ("zonnepanelen.html#rekentool", "Terugverdientijd zonnepanelen"),
        ("warmtepomp.html#rekentool", "Subsidie warmtepomp"),
        ("airco.html#rekentool", "Verwarmen met een airco"),
        ("isolatie-en-besparen.html#bespaarcheck", "Bespaarcheck"),
        ("laadpaal.html#rekentool", "Terugverdientijd laadpaal"),
    ]),
    ("energiecontract-vergelijken.html", "Energiecontract"),
    ("blog.html", "Blog"),
    ("over.html", "Over mij"),
]

MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
           "augustus", "september", "oktober", "november", "december"]


def nl_datum(iso: str) -> str:
    j, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MAANDEN[m - 1]} {j}"


def artikel_kop(meta) -> str:
    """Datum- en auteurregel boven een blogartikel."""
    datum = meta["datum"]
    regel = f'<time datetime="{datum}">{nl_datum(datum)}</time>'
    if meta.get("bijgewerkt") and meta["bijgewerkt"] != datum:
        regel += f' &middot; bijgewerkt <time datetime="{meta["bijgewerkt"]}">{nl_datum(meta["bijgewerkt"])}</time>'
    return f'<p class="artikel-meta">Door <a href="over.html">Michel</a> &middot; {regel}</p>'


def artikel_schema(meta, naam) -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": htmlmod.unescape(meta["kop"]),
        "description": htmlmod.unescape(meta["omschrijving"]),
        "datePublished": meta["datum"],
        "dateModified": meta.get("bijgewerkt", meta["datum"]),
        "author": {"@type": "Person", "name": "Michel", "url": DOMEIN + "/over"},
        "publisher": {"@type": "Organization", "name": "Batterijenwarmte.online",
                      "logo": {"@type": "ImageObject", "url": DOMEIN + "/logo-icoon.svg"}},
        "mainEntityOfPage": canonical(naam),
        "inLanguage": "nl-NL",
    }
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>\n'


SITE_SCHEMA = (
    '<script type="application/ld+json">'
    + json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": DOMEIN + "/#website", "url": DOMEIN + "/",
             "name": "Batterijenwarmte.online", "inLanguage": "nl-NL",
             "publisher": {"@id": DOMEIN + "/#organisatie"}},
            {"@type": "Organization", "@id": DOMEIN + "/#organisatie",
             "name": "Batterijenwarmte.online", "url": DOMEIN + "/",
             "logo": DOMEIN + "/logo-icoon.svg", "email": "info@batterijenwarmte.online",
             "founder": {"@type": "Person", "@id": DOMEIN + "/over#michel", "name": "Michel",
                         "url": DOMEIN + "/over"}},
        ],
    }, ensure_ascii=False)
    + "</script>\n"
)


def laatste_artikelen(artikelen, aantal=3) -> str:
    kaarten = []
    for naam, meta in artikelen[:aantal]:
        kaarten.append(
            f'      <a class="kaart kaart-link blog-kaart reveal" href="{naam}">\n'
            f'        <p class="artikel-meta"><time datetime="{meta["datum"]}">{nl_datum(meta["datum"])}</time></p>\n'
            f'        <h3>{meta["kop"]}</h3>\n'
            f'        <p>{meta["kort"]}</p>\n'
            f'        <span class="meer">Lees verder &rarr;</span>\n'
            f'      </a>'
        )
    return '<div class="blog-lijst blog-drie">\n' + "\n".join(kaarten) + '\n    </div>'


def mini_css(tekst: str) -> str:
    """Eenvoudige verkleining: commentaar en overbodige witruimte weg."""
    tekst = re.sub(r"/\*.*?\*/", "", tekst, flags=re.S)
    tekst = re.sub(r"\s+", " ", tekst)
    tekst = re.sub(r"\s*([{};:,>])\s*", r"\1", tekst)
    return tekst.replace(";}", "}").strip()


def blog_overzicht(artikelen) -> str:
    kaarten = []
    for naam, meta in artikelen:
        kaarten.append(
            f'      <a class="kaart kaart-link blog-kaart" href="{naam}">\n'
            f'        <p class="artikel-meta"><time datetime="{meta["datum"]}">{nl_datum(meta["datum"])}</time></p>\n'
            f'        <h2>{meta["kop"]}</h2>\n'
            f'        <p>{meta["kort"]}</p>\n'
            f'        <span class="meer">Lees verder &rarr;</span>\n'
            f'      </a>'
        )
    return (
        '<article class="artikel">\n  <div class="wrap smal">\n'
        '    <h1>Blog</h1>\n'
        '    <p class="intro">Uitleg, cijfers en tips over zonnepanelen, thuisbatterijen en energiecontracten na het einde van de salderingsregeling. Elk artikel met bronnen.</p>\n'
        '    <div class="blog-lijst">\n'
        + "\n".join(kaarten)
        + '\n    </div>\n  </div>\n</article>'
    )

MENU_SCRIPT = """<script>
(function(){var m=document.querySelectorAll('.nav details');
function dicht(uit){m.forEach(function(d){if(d!==uit)d.removeAttribute('open');});}
m.forEach(function(d){d.addEventListener('toggle',function(){if(d.open)dicht(d);});});
document.addEventListener('click',function(e){if(!e.target.closest('.nav details'))dicht(null);});
document.addEventListener('keydown',function(e){if(e.key==='Escape')dicht(null);});})();
</script>
"""


def menu_html(huidig):
    regels = []
    for label, doel in NAV:
        if isinstance(doel, list):
            actief = any(h.split("#")[0] == huidig and "#" not in h for h, _ in doel)
            items = "\n".join(
                f'          <li><a href="{h}"' + (' aria-current="page"' if h == huidig else "") + f">{t}</a></li>"
                for h, t in doel
            )
            regels.append(
                f'      <details class="uitklap">\n'
                f'        <summary' + (' class="actief"' if actief else "") + f'>{label}</summary>\n'
                f'        <ul>\n{items}\n        </ul>\n'
                f'      </details>'
            )
        else:
            regels.append(f'      <a href="{label}"' + (' aria-current="page"' if label == huidig else "") + f">{doel}</a>")
    return "\n".join(regels)


HEADER = """<header class="site-header">
  <div class="wrap">
    <a class="logo" href="index.html"><img src="logo-icoon.svg" alt="" width="36" height="36"><span class="woord">Batterijen<span>warmte</span><span class="tld">.online</span></span></a>
    <nav class="nav" aria-label="Hoofdmenu">
{links}
    </nav>
  </div>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <p class="footer-kop">Batterijenwarmte.online</p>
        <p>Eerlijke uitleg en rekentools over thuisbatterijen, warmtepompen en energiecontracten. Ook als iets n&iacute;et loont.</p>
      </div>
      <div>
        <p class="footer-kop">Rekentools</p>
        <ul>
          <li><a href="rekentool-thuisbatterij.html">Verdient een thuisbatterij zich terug?</a></li>
          <li><a href="rekentool-einde-salderen.html">Wat kost het einde van salderen?</a></li>
          <li><a href="thuisbatterij-vergelijken.html">Thuisbatterijen vergelijken</a></li>
          <li><a href="warmtepomp.html#rekentool">Hoeveel warmtepompsubsidie krijg ik?</a></li>
          <li><a href="airco.html#rekentool">Wat bespaar ik met verwarmen via een airco?</a></li>
          <li><a href="zonnepanelen.html#rekentool">Wanneer heb ik zonnepanelen terugverdiend?</a></li>
          <li><a href="isolatie-en-besparen.html#bespaarcheck">Bespaarcheck kleine maatregelen</a></li>
          <li><a href="laadpaal.html#rekentool">Wanneer verdien ik mijn laadpaal terug?</a></li>
        </ul>
      </div>
      <div>
        <p class="footer-kop">Over deze site</p>
        <ul>
          <li><a href="salderingsregeling-gestopt.html">Salderingsregeling gestopt: wat nu?</a></li>
          <li><a href="blog.html">Blog</a></li>
          <li><a href="over.html">Over mij en hoe ik geld verdien</a></li>
          <li><a href="privacy.html">Privacy en cookies</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-onder">
      &copy; {jaar} Batterijenwarmte.online &middot; Deze site bevat affiliatelinks: als je via een link een contract of product afneemt, krijg ik een vergoeding. Jij betaalt niets extra. <a href="over.html#verdienmodel">Lees hoe dat werkt</a>.
    </div>
  </div>
</footer>"""

TEMPLATE = """<!DOCTYPE html>
<html lang="nl" class="js-uit">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titel}</title>
<meta name="description" content="{omschrijving}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{titel}">
<meta property="og:description" content="{omschrijving}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="nl_NL">
<meta property="og:site_name" content="Batterijenwarmte.online">
<meta property="og:image" content="https://batterijenwarmte.online/og-afbeelding.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Batterijenwarmte.online: thuisbatterij, warmtepomp of ander contract? Reken het zelf uit.">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/logo-icoon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#1f6f4a">
<style>{css}</style>
<script>document.documentElement.className=document.documentElement.className.replace("js-uit","js");</script>
{extra_head}</head>
<body>
{header}
<main>
{inhoud}
</main>
{footer}
{scripts}<script data-goatcounter="https://batterijonline.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""


def lees(pad: Path):
    tekst = pad.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->\s*", tekst, re.S)
    if not m:
        raise SystemExit(f"Geen kopblok in {pad}")
    meta = {}
    for regel in m.group(1).strip().splitlines():
        sleutel, _, waarde = regel.partition(":")
        meta[sleutel.strip()] = waarde.strip()
    return meta, tekst[m.end():]


def canonical(naam: str) -> str:
    if naam == "index.html":
        return DOMEIN + "/"
    return f"{DOMEIN}/{naam[:-5]}"


# Structured data voor gewone pagina's: korte naam in het kruimelpad
KRUIMEL = {
    "airco.html": "Airco's",
    "blog.html": "Blog",
    "energiecontract-vergelijken.html": "Energiecontract vergelijken",
    "isolatie-en-besparen.html": "Isolatie en besparen",
    "laadpaal.html": "Laadpalen",
    "over.html": "Over mij",
    "privacy.html": "Privacy en cookies",
    "rekentool-einde-salderen.html": "Rekentool einde salderen",
    "rekentool-thuisbatterij.html": "Rekentool thuisbatterij",
    "thuisbatterij-vergelijken.html": "Thuisbatterijen vergelijken",
    "warmtepomp.html": "Warmtepompen",
    "zonnepanelen.html": "Zonnepanelen",
}


def platte_tekst(stuk: str) -> str:
    return htmlmod.unescape(re.sub(r"<[^>]+>", "", stuk)).strip()


def pagina_schema(naam, meta, inhoud, artikelen) -> str:
    """WebPage, kruimelpad, maker en (als die er is) rekentool, modellenlijst of blog."""
    url = canonical(naam)
    org = {"@id": DOMEIN + "/#organisatie"}
    maker = {"@id": DOMEIN + "/over#michel"}
    h1 = platte_tekst(re.search(r"<h1[^>]*>(.*?)</h1>", inhoud, re.S)[1])
    pagina = {
        "@type": {"over.html": "AboutPage", "blog.html": "CollectionPage"}.get(naam, "WebPage"),
        "@id": url + "#pagina", "url": url, "name": h1,
        "description": htmlmod.unescape(meta["omschrijving"]), "inLanguage": "nl-NL",
        "isPartOf": {"@id": DOMEIN + "/#website"}, "publisher": org,
        "breadcrumb": {"@id": url + "#kruimelpad"},
    }
    if meta.get("bijgewerkt"):
        pagina["dateModified"] = meta["bijgewerkt"]
    organisatie = {"@type": "Organization", "@id": org["@id"], "name": "Batterijenwarmte.online", "url": DOMEIN + "/"}
    graaf = [pagina, {
        "@type": "BreadcrumbList", "@id": url + "#kruimelpad", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMEIN + "/"},
            {"@type": "ListItem", "position": 2, "name": KRUIMEL[naam], "item": url}],
    }, organisatie]
    if naam != "privacy.html":
        persoon = {"@type": "Person", "@id": maker["@id"], "name": "Michel", "url": DOMEIN + "/over"}
        if naam == "over.html":
            persoon["description"] = ("Maker van Batterijenwarmte.online. Werkt in de energiebranche en heeft "
                                      "thuis zelf zonnepanelen en een warmtepomp.")
            organisatie.update({"email": "info@batterijenwarmte.online", "founder": maker})
            pagina["mainEntity"] = org
        elif naam != "blog.html":
            pagina["author"] = maker
        graaf.append(persoon)
    if '<form class="tool"' in inhoud:
        kop = re.search(r'<h2 id="(rekentool|bespaarcheck)">(.*?)</h2>', inhoud, re.S)
        titel = re.sub(r"^Rekentool: ", "", platte_tekst(kop[2]) if kop else h1)
        graaf.append({
            "@type": "WebApplication", "@id": url + "#tool", "name": titel[0].upper() + titel[1:],
            "url": url + ("#" + kop[1] if kop else ""), "applicationCategory": "FinanceApplication",
            "operatingSystem": "Alle", "browserRequirements": "JavaScript", "inLanguage": "nl-NL",
            "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
            "publisher": org})
        pagina["hasPart" if kop else "mainEntity"] = {"@id": url + "#tool"}
    if naam == "thuisbatterij-vergelijken.html":
        modellen = re.findall(r'<tr><td><a href="#([\w-]+)">(.*?)</a>', inhoud)
        graaf.append({
            "@type": "ItemList", "@id": url + "#modellen-lijst", "name": "Vergeleken stekkerbatterijen",
            "numberOfItems": len(modellen), "itemListElement": [
                {"@type": "ListItem", "position": i, "name": platte_tekst(t), "url": f"{url}#{a}"}
                for i, (a, t) in enumerate(modellen, 1)]})
        pagina["mainEntity"] = {"@id": url + "#modellen-lijst"}
    if naam == "blog.html":
        graaf.append({
            "@type": "Blog", "@id": url + "#blog", "name": "Blog Batterijenwarmte.online", "url": url,
            "inLanguage": "nl-NL", "publisher": org, "blogPost": [
                {"@type": "BlogPosting", "headline": htmlmod.unescape(m["kop"]), "url": canonical(n),
                 "datePublished": m["datum"], "author": maker} for n, m in artikelen]})
        pagina["mainEntity"] = {"@id": url + "#blog"}
    data = json.dumps({"@context": "https://schema.org", "@graph": graaf}, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{data}</script>\n'


def nette_links(tekst: str, namen) -> str:
    """Interne links naar hetzelfde adres als canonical en sitemap: warmtepomp.html wordt /warmtepomp."""
    def wissel(m):
        if m[1] not in namen:
            return m[0]
        return f'href="/{"" if m[1] == "index.html" else m[1][:-5]}{m[2] or ""}"'
    return re.sub(r'href="/?([a-z0-9-]+\.html)(#[^"]*)?"', wissel, tekst)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    css = mini_css((SRC.parent / "style.css").read_text(encoding="utf-8"))
    pagina_namen = []
    bronnen = []
    artikelen = []
    for pad in sorted(SRC.glob("*.html")):
        meta, inhoud = lees(pad)
        bronnen.append((pad.name, meta, inhoud))
        if meta.get("type") == "artikel":
            artikelen.append((pad.name, meta))
    artikelen.sort(key=lambda a: a[1]["datum"], reverse=True)
    bronnen.append(("blog.html", {
        "titel": "Blog: uitleg en tips over energie na de saldering",
        "omschrijving": "Artikelen over terugleverkosten, thuisbatterijen, dynamische contracten en besparen na het einde van de salderingsregeling. Met bronnen en rekentools.",
    }, blog_overzicht(artikelen)))
    for naam, meta, inhoud in bronnen:
        pad = SRC / naam
        links = menu_html(pad.name)
        scripts = MENU_SCRIPT + '<script src="effecten.js" defer></script>\n'
        if meta.get("script"):
            scripts += f'<script src="{meta["script"]}"></script>\n'
        extra_head = meta.get("schema", "")
        if extra_head:
            extra_head = f'<script type="application/ld+json">{(SRC / extra_head).read_text(encoding="utf-8").strip()}</script>\n'
        if pad.name == "index.html":
            extra_head = "\n".join(VERIFICATIE_HOME) + "\n" + extra_head + SITE_SCHEMA
            inhoud = inhoud.replace("<!--LAATSTE-ARTIKELEN-->", laatste_artikelen(artikelen))
        if meta.get("noindex"):
            extra_head = '<base href="/">\n<meta name="robots" content="noindex">\n' + extra_head
        og_type = "website"
        if meta.get("type") == "artikel":
            og_type = "article"
            extra_head += artikel_schema(meta, pad.name)
            inhoud = inhoud.replace("<!--ARTIKEL-META-->", artikel_kop(meta))
        if pad.name in KRUIMEL:
            extra_head += pagina_schema(pad.name, meta, inhoud, artikelen)
        html = TEMPLATE.format(
            titel=meta["titel"],
            omschrijving=meta["omschrijving"],
            canonical=canonical(pad.name),
            og_type=og_type,
            extra_head=extra_head,
            header=HEADER.format(links=links),
            inhoud=inhoud.strip(),
            footer=FOOTER.replace("{jaar}", str(max(2027, date.today().year))),
            scripts=scripts,
            css=css,
        )
        (OUT / pad.name).write_text(nette_links(html, {n for n, _, _ in bronnen}), encoding="utf-8")
        if not meta.get("noindex"):
            pagina_namen.append((pad.name, meta.get("bijgewerkt") or meta.get("datum")))

    for extra in ["style.css", "rekentools.js", "logo-icoon.svg", "hero.svg", "effecten.js", "iconen.svg", "og-afbeelding.jpg", "favicon.ico", "apple-touch-icon.png", "icoon-192.png", "icoon-512.png", "site.webmanifest"]:
        shutil.copy(SRC.parent / extra, OUT / extra)

    vandaag = date.today().isoformat()
    urls = "\n".join(
        f"  <url><loc>{canonical(n)}</loc><lastmod>{d or vandaag}</lastmod></url>" for n, d in pagina_namen
    )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
        encoding="utf-8",
    )
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {DOMEIN}/sitemap.xml\n", encoding="utf-8"
    )
    print("Gebouwd:", ", ".join(n for n, _ in pagina_namen))


if __name__ == "__main__":
    main()
