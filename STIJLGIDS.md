# Stijlgids blogartikelen batterijenwarmte.online

## Voor wie
Nederlandse huiseigenaren (30-70 jaar) met zonnepanelen, of die erover denken. Ze willen weten wat het einde van de salderingsregeling (1 januari 2027) voor hen betekent en of een thuisbatterij, warmtepomp, airco, laadpaal, isolatie of ander energiecontract loont.

## De stem: menselijk, niet als een AI
Michel schrijft. Hij heeft zelf zonnepanelen en een warmtepomp en werkt in de energiebranche (verkoopt energiecontracten). Verder niets over hem verzinnen: geen anekdotes, geen buren, geen eigen meterstanden, tenzij Michel ze zelf aanlevert.

- Schrijf zoals een deskundige buurman uitlegt aan de keukentafel: direct, rustig, concreet.
- Spreek de lezer aan met "je". Gebruik "ik" spaarzaam en alleen voor wat waar is. Schrijf nooit "wij", "we", "ons" of "onze".
- Wissel korte en langere zinnen af. Geen opsommingen van drie bijvoeglijke naamwoorden.
- Begin met het antwoord, niet met een aanloop. Geen "In dit artikel gaan we...", geen "In de wereld van vandaag".
- VERBODEN woorden en zinnen (klinken als AI): "cruciaal", "essentieel", "in een notendop", "duik in", "ontdek", "navigeren", "het is belangrijk om op te merken", "baanbrekend", "naadloos", "kortom" als afsluiter, "Of je nu ... of ...", "Laten we", "In het huidige", "een wereld van verschil", "game changer". Geen uitroeptekens. Geen emoji.
- Eerlijk over twijfel: als iets niet loont of onzeker is, zeg dat.
- Nederlands zoals mensen het spreken: "stroom" i.p.v. "elektriciteit" waar dat kan; "terugleveren", "thuisbatterij", "stekkerbatterij".

## Feiten
- Elk getal, bedrag, regel en datum komt uit een bron die je die dag hebt geopend. Voorkeur: Rijksoverheid, RVO, ACM, Milieu Centraal, Consumentenbond, ANWB, Netbeheer Nederland, CBS; daarna vakmedia (Solar Magazine) en vergelijkers (met datum).
- Noem bij wisselende cijfers de peildatum.
- Geen bedragen verzinnen of "schatten" zonder dat erbij te zeggen hoe.
- Let op de tijdsvorm rond 1 januari 2027: gebruik "vanaf 1 januari 2027", niet "sinds", zolang het nog 2026 is.

## Opbouw (HTML in batterijenwarmte/pages/blog-<slug>.html)
Kopregels (verplicht), daarna de inhoud zoals de bestaande artikelen:
```
<!--
titel: <max 60 tekens, belangrijkste zoekwoord vooraan>
omschrijving: <120-155 tekens>
type: artikel
datum: JJJJ-MM-DD
kop: <de H1>
kort: <1-2 zinnen voor de blogkaart>
-->
<article class="artikel">
  <div class="wrap smal">
    <h1>...</h1>
    <!--ARTIKEL-META-->
    <p class="intro">...</p>
    <h2>Het korte antwoord</h2> (3-4 bullets)
    ... 4-7 h2-secties, 900-1500 woorden totaal ...
    <div class="cta"> ... link naar passende rekentool of vergelijkingspagina ... </div>
    <h2>Bronnen</h2><ul class="bronnen">...</ul>
    <p class="affiliate-melding">... <a href="over.html#verdienmodel">Meer over ons verdienmodel</a>.</p>
  </div>
</article>
```
- Tabellen in `<div class="tabel-scroll"><table>...</table></div>`, bron eronder in `<p class="tabel-bron">`.
- Interne links (minstens 3) naar: rekentool-einde-salderen.html, rekentool-thuisbatterij.html, thuisbatterij-vergelijken.html, energiecontract-vergelijken.html, zonnepanelen.html, warmtepomp.html, airco.html, isolatie-en-besparen.html, laadpaal.html, salderingsregeling-gestopt.html en andere blog-*.html.
- Externe links: `rel="noopener"`. Partnerlinks alleen al bestaande links hergebruiken (zie andere pagina's), met `rel="sponsored nofollow noopener" target="_blank"` en `<p class="affiliate-label">`.
- Geen dubbel onderwerp: lees eerst welke blog-*.html er al zijn.
