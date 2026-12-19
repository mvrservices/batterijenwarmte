# Video's voor YouTube (@batterijenwarmte.online)

Kanaal: https://www.youtube.com/@batterijenwarmte.online (Batterijenwarmte.online, merkaccount van Michel).
Upload gaat via de Composio-koppeling `youtube` (account `batterijenwarmte-kanaal`).

## Ritme en onderwerp

- Twee video's per maand. Meer niet: YouTube weert kanalen die veel gelijksoortige video's met een computerstem maken ("inauthentic content").
- Onderwerp: het recentste gepubliceerde blogartikel of de rekentool die nog geen video heeft. Kijk in `GEMAAKT.md` wat er al is.
- Kies wat mensen nu zoeken. Rond een datum (jaarwisseling, nieuwe tarieven per 1 juli) heeft dat voorrang.

## Het plan (video/plannen/<slug>.json)

```json
{
  "slug": "kort-en-uniek",
  "titel": "Titel van maximaal 60 tekens",
  "thumbnail": {"label": "Einde salderen 2027", "groot": "Korte kreet", "accent": "tweede regel in geel", "onder": "Ondertitel"},
  "eind": {"kop": "Reken het zelf uit", "url": "batterijenwarmte.online/<pagina>"},
  "scenes": [
    {"hoofdstuk": "Opening", "beeld": "thumbnail", "tekst": "..."},
    {"hoofdstuk": "Naam hoofdstuk", "beeld": {"pagina": "<pagina>.html", "naar": "tekst:<begin van een kop of alinea>", "hoogte": 0.12}, "tekst": "..."},
    {"beeld": {"pagina": "<pagina>.html", "naar": "input[name=opwek]", "hoogte": 0.3, "markeer": ["input[name=opwek]"], "markeer_vanaf": 2, "waarden": {"direct": "40"}, "waarden_vanaf": 4}, "tekst": "..."},
    {"beeld": "eind", "tekst": "..."}
  ]
}
```

- `beeld`: `"thumbnail"`, `"eind"`, of een pagina van de site. Bij een pagina scrolt de camera rustig naar `naar` (een CSS-selector of `tekst:` plus het begin van een kop, alinea of lijstpunt). `hoogte` is waar dat element in beeld komt (0 = boven, 0,5 = midden).
- `markeer`: elementen met een oranje rand. `waarden`: velden van een rekentool invullen (op `name` of `id`), met `waarden_vanaf` in seconden.
- Dezelfde pagina in opeenvolgende scènes blijft open: de camera schuift door.
- `hoofdstuk`: de eerste scène moet `"Opening"` zijn (YouTube eist 0:00). Minstens drie hoofdstukken, elk minstens 10 seconden.

Maken: `python3 video/maak_video.py video/plannen/<slug>.json /tmp/video-<slug>`. Dat levert `video.mp4`, `thumbnail.png` en `hoofdstukken.txt`. Duurt een paar minuten.
Bekijk daarna een paar stilstaande beelden (`ffmpeg -ss <sec> -i video.mp4 -frames:v 1 x.jpg`): klopt de markering, staat de thumbnailtekst niet over het plaatje?

## De tekst om in te spreken

- Volg STIJLGIDS.md: gewoon Nederlands, korte zinnen, geen AI-woorden, geen hype.
- **Alle feiten en bedragen komen uit het artikel of de rekentool.** Verzin niets. Klopt een bedrag niet met wat de tool laat zien, dan klopt de video niet.
- Getallen en data voluit in woorden ("tweeduizend zevenentwintig", "vierhonderdvijfentwintig euro"), anders leest de stem ze verkeerd. Afkortingen zoals ACM kunnen wel.
- De stem is van de computer. Laat hem dus **niet** zeggen "ik ben Michel" of persoonlijke ervaringen vertellen. "Op de site", "de rekentool", "je" werkt goed.
- 2 tot 3 minuten, 8 tot 12 scènes. Eén gedachte per scène.
- Laatste scène altijd: de link staat in de beschrijving, en de melding over partnerlinks ("Op de site staan ook partnerlinks. Stap je via zo'n link over, dan krijgt de site een kleine vergoeding. De uitkomst van de rekentool verandert daar niet door.").

## Beschrijving (vast stramien)

```
#adv De site bevat partnerlinks. Als je via zo'n link overstapt of iets koopt, krijgt de site een vergoeding. Jij betaalt niets extra.

<2 zinnen waar de video over gaat>

<Link 1 omschrijving>:
https://batterijenwarmte.online/<pagina>

<eventueel link 2 en 3, alleen naar de eigen site>

<inhoud van hoofdstukken.txt>

<voorbehoud als er bedragen in staan: "De bedragen zijn een schatting ...">

De stem in deze video is computergegenereerd.
```

Nooit directe partnerlinks in de beschrijving: veel programma's staan YouTube niet toe.

## Uploaden

1. `video/upload_klaarzetten.sh /tmp/video-<slug>` zet video en thumbnail tijdelijk op de branch `video-upload` (wordt elke keer overschreven) en geeft de twee adressen.
2. Composio-workbench: download `video.mp4` van dat adres, `upload_local_file`, en gebruik de s3key in `YOUTUBE_MULTIPART_UPLOAD_VIDEO` met `privacyStatus: "unlisted"`, `categoryId: "27"`, titel, beschrijving en 5 tot 8 tags.
3. `YOUTUBE_UPDATE_THUMBNAIL` met het adres van `thumbnail.png`.
4. Zet een regel in `GEMAAKT.md` (datum, slug, video-id, status "verborgen") en commit het plan en GEMAAKT.md op `bron`.

## Openbaar maken: alleen na akkoord van Michel

Stuur Michel de link van de verborgen video, de titel en een zin waar hij over gaat. Vraag of hij openbaar mag. Zeg erbij dat hij in YouTube Studio bij de video "Gewijzigde of synthetische content: Ja" en "Betaalde promotie" aanvinkt (dat kan niet via de koppeling).
Pas na zijn "ja": `YOUTUBE_UPDATE_VIDEO` met `privacy_status: "public"` en de status in GEMAAKT.md bijwerken.
