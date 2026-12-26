/* Rekentools Batterijenwarmte.online - eenvoudige jaarmodellen, alle aannames staan op de pagina. */
(function () {
  "use strict";

  var euro = new Intl.NumberFormat("nl-NL", { style: "currency", currency: "EUR", maximumFractionDigits: 0 });
  var getalFmt = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 0 });
  var jaarFmt = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 1, minimumFractionDigits: 1 });

  function waarde(form, naam) {
    var veld = form.elements[naam];
    if (!veld) return 0;
    var v = parseFloat(String(veld.value).replace(",", "."));
    return isFinite(v) ? v : 0;
  }

  function zet(id, tekst) {
    var el = document.getElementById(id);
    if (el) el.textContent = tekst;
  }

  function oordeel(id, klasse, tekst) {
    var el = document.getElementById(id);
    if (!el) return;
    el.className = "oordeel " + klasse;
    el.textContent = tekst;
  }

  /* ---------- Rekentool thuisbatterij ---------- */
  var RENDEMENT = 0.9;        // laden + ontladen
  var BRUIKBAAR = 0.9;        // bruikbaar deel van de capaciteit
  var CYCLI_PER_JAAR = 250;   // dagen met genoeg zon om (deels) vol te laden
  var LEVENSDUUR = 12;        // jaar, voorzichtige schatting

  // Voorbeelden per soort batterij; bronnen staan op de pagina.
  var VOORBEELD = {
    stekker: { capaciteit: "5", prijs: "1200" },
    vast: { capaciteit: "10", prijs: "4700" }
  };

  // Wisselt het voorbeeld, maar laat zelf ingevulde waarden staan.
  function kiesVoorbeeld(form) {
    var nieuw = VOORBEELD[form.elements["soort"].value];
    ["capaciteit", "prijs"].forEach(function (naam) {
      var veld = form.elements[naam];
      if (veld.value === VOORBEELD.stekker[naam] || veld.value === VOORBEELD.vast[naam]) veld.value = nieuw[naam];
    });
  }

  function berekenBatterij(form) {
    var soort = form.elements["soort"];
    var vast = !soort || soort.value === "vast";
    var opwek = Math.max(0, waarde(form, "opwek"));
    var verbruik = Math.max(0, waarde(form, "verbruik"));
    var directPct = Math.min(100, Math.max(0, waarde(form, "direct"))) / 100;
    var capaciteit = Math.max(0, waarde(form, "capaciteit"));
    var prijs = Math.max(0, waarde(form, "prijs"));
    var stroomprijs = waarde(form, "stroomprijs");
    var vergoeding = waarde(form, "vergoeding");
    var kosten = waarde(form, "kosten");
    var extra = waarde(form, "extra");

    var direct = opwek * directPct;
    var overschot = Math.max(0, opwek - direct);
    var avondvraag = Math.max(0, verbruik - direct);
    var maxOpslag = capaciteit * BRUIKBAAR * CYCLI_PER_JAAR;

    var opgeslagen = Math.min(overschot, maxOpslag, avondvraag / RENDEMENT);
    var geleverd = opgeslagen * RENDEMENT;
    var nettoTerugleveren = vergoeding - kosten; // wat 1 kWh terugleveren netto oplevert
    var besparing = geleverd * stroomprijs - opgeslagen * nettoTerugleveren + extra;

    zet("bat-opgeslagen", getalFmt.format(opgeslagen) + " kWh");
    zet("bat-besparing", euro.format(besparing));

    if (besparing <= 0) {
      zet("bat-terug", "nooit");
      zet("bat-netto", euro.format(besparing * LEVENSDUUR - prijs));
      oordeel("bat-oordeel", "slecht", "Met deze cijfers levert een thuisbatterij je niets op. Kijk eerst naar een ander energiecontract of naar het verschuiven van je verbruik.");
      return;
    }

    var terug = prijs / besparing;
    var netto = besparing * LEVENSDUUR - prijs;
    zet("bat-terug", jaarFmt.format(terug) + " jaar");
    zet("bat-netto", euro.format(netto));

    if (terug <= 8) {
      oordeel("bat-oordeel", "goed", "Gunstig: de batterij verdient zich ruim binnen de levensduur terug. " + (vast ? "Vraag wel meerdere offertes aan en reken opnieuw met de echte prijs." : "Vergelijk wel eerst een paar winkels en modellen, en reken opnieuw met de echte prijs."));
    } else if (terug <= LEVENSDUUR) {
      oordeel("bat-oordeel", "matig", "Twijfelgeval: je verdient de batterij terug, maar met weinig marge. Een lagere prijs, een dynamisch contract of hogere terugleverkosten maken het verschil.");
    } else {
      oordeel("bat-oordeel", "slecht", "Waarschijnlijk niet rendabel: de terugverdientijd is langer dan de verwachte levensduur van ongeveer " + LEVENSDUUR + " jaar.");
    }
  }

  /* ---------- Rekentool einde salderen ---------- */
  function berekenSalderen(form) {
    var opwek = Math.max(0, waarde(form, "opwek"));
    var verbruik = Math.max(0, waarde(form, "verbruik"));
    var directPct = Math.min(100, Math.max(0, waarde(form, "direct"))) / 100;
    var stroomprijs = waarde(form, "stroomprijs");
    var vergoeding = waarde(form, "vergoeding");
    var kosten = waarde(form, "kosten");

    var direct = opwek * directPct;
    var overschot = Math.max(0, opwek - direct);
    var netafname = Math.max(0, verbruik - direct);

    // Met saldering: teruggeleverde stroom tot je netafname waard als de stroomprijs, het meerdere tegen de vergoeding.
    var gesaldeerd = Math.min(overschot, netafname);
    var metSalderen = gesaldeerd * stroomprijs + (overschot - gesaldeerd) * vergoeding;
    // Zonder saldering: alles tegen vergoeding min terugleverkosten.
    var zonderSalderen = overschot * (vergoeding - kosten);
    var verlies = metSalderen - zonderSalderen;

    // Wat 10 procentpunt meer direct verbruik oplevert.
    var extraDirect = Math.min(opwek * 0.1, overschot, netafname);
    var winstVerschuiven = extraDirect * (stroomprijs - (vergoeding - kosten));

    zet("sal-teruglevering", getalFmt.format(overschot) + " kWh");
    zet("sal-met", euro.format(metSalderen));
    zet("sal-zonder", euro.format(zonderSalderen));
    zet("sal-verlies", euro.format(verlies));
    zet("sal-verschuiven", euro.format(winstVerschuiven));

    if (verlies > 600) {
      oordeel("sal-oordeel", "slecht", "Je loopt flink wat mis. Hier loont het om actief te worden: verbruik verschuiven, een contract met lage terugleverkosten en mogelijk een thuisbatterij.");
    } else if (verlies > 250) {
      oordeel("sal-oordeel", "matig", "Merkbaar verschil. Begin met gratis stappen (verbruik verschuiven) en vergelijk je energiecontract. Reken daarna uit of een batterij loont.");
    } else {
      oordeel("sal-oordeel", "goed", "Het valt mee: je gebruikt al veel zelf of levert weinig terug. Een batterij is voor jou waarschijnlijk niet nodig.");
    }
  }

  /* ---------- Rekentool ISDE warmtepomp (lucht-water, eerste warmtepomp) ---------- */
  function isdeBedrag(jaar, kw, aplus, slim) {
    var bedrag;
    if (jaar === "2026") {
      bedrag = 1025 + 225 * kw + (aplus ? 200 : 0);
    } else {
      bedrag = 1025 + 120 * kw + (aplus ? 250 : 0) + (slim ? 200 : 0);
    }
    return Math.max(500, bedrag);
  }

  function berekenIsde(form) {
    var kw = Math.max(0, waarde(form, "kw"));
    var jaar = form.elements["datum"] ? form.elements["datum"].value : "2026";
    var aplus = form.elements["aplus"] ? form.elements["aplus"].checked : false;
    var slim = form.elements["slim"] ? form.elements["slim"].checked : false;
    var ander = jaar === "2026" ? "2027" : "2026";
    zet("isde-bedrag", euro.format(isdeBedrag(jaar, kw, aplus, slim)));
    zet("isde-ander", euro.format(isdeBedrag(ander, kw, aplus, slim)));
  }

  /* ---------- Rekentool verwarmen met airco ---------- */
  var WARMTE_PER_M3 = 9.77 * 0.9; // kWh warmte per m3 gas in een cv-ketel

  function berekenAirco(form) {
    var gas = Math.max(0, waarde(form, "gas"));
    var gasprijs = Math.max(0, waarde(form, "gasprijs"));
    var stroomprijs = Math.max(0, waarde(form, "stroomprijs"));
    var scop = Math.max(1, waarde(form, "scop"));
    var warmte = gas * WARMTE_PER_M3;
    var kwh = warmte / scop;
    var gasKosten = gas * gasprijs;
    var stroomKosten = kwh * stroomprijs;
    zet("airco-gas", euro.format(gasKosten));
    zet("airco-stroom", euro.format(stroomKosten));
    zet("airco-kwh", getalFmt.format(kwh) + " kWh");
    zet("airco-besparing", euro.format(gasKosten - stroomKosten));
  }

  /* ---------- Rekentool zonnepanelen terugverdientijd (zonder saldering) ---------- */
  function berekenZon(form) {
    var panelen = Math.max(0, waarde(form, "panelen"));
    var wp = Math.max(0, waarde(form, "wp"));
    var opbrengst = Math.max(0, waarde(form, "opbrengst"));
    var prijs = Math.max(0, waarde(form, "prijs"));
    var directPct = Math.min(100, Math.max(0, waarde(form, "direct"))) / 100;
    var stroomprijs = waarde(form, "stroomprijs");
    var netto = waarde(form, "vergoeding") - waarde(form, "kosten");
    var kwh = panelen * wp * opbrengst;
    var jaar = kwh * directPct * stroomprijs + kwh * (1 - directPct) * netto;
    zet("zon-kwh", getalFmt.format(kwh) + " kWh");
    zet("zon-jaar", euro.format(jaar));
    zet("zon-netto", euro.format(jaar * 25 - prijs - 1000));
    zet("zon-terug", jaar > 0 ? jaarFmt.format(prijs / jaar) + " jaar" : "nooit");
  }

  /* ---------- Bespaarcheck kleine maatregelen ---------- */
  function berekenBespaar(form) {
    var gas = Math.max(0, waarde(form, "gas"));
    var gasprijs = Math.max(0, waarde(form, "gasprijs"));
    var graad = form.elements["graad"] ? form.elements["graad"].checked : false;
    var folie = Math.max(0, waarde(form, "folie"));
    var m3 = (graad ? gas * 0.75 * 0.10 : 0) + folie * 10;
    m3 = Math.min(m3, gas);
    zet("bespaar-m3", getalFmt.format(m3) + " m\u00b3");
    zet("bespaar-euro", euro.format(m3 * gasprijs));
  }

  /* ---------- Rekentool laadpaal terugverdientijd ---------- */
  function berekenLaad(form) {
    var km = Math.max(0, waarde(form, "km"));
    var verbruik = Math.max(0, waarde(form, "verbruik"));
    var thuis = waarde(form, "thuis");
    var publiek = waarde(form, "publiek");
    var ere = waarde(form, "ere");
    var prijs = Math.max(0, waarde(form, "prijs"));
    var kwh = km * verbruik / 100;
    var besparing = kwh * (publiek - thuis + ere);
    var centPerKm = new Intl.NumberFormat("nl-NL", { maximumFractionDigits: 1 }).format((thuis - ere) * verbruik);
    zet("laad-kwh", getalFmt.format(kwh) + " kWh");
    zet("laad-besparing", euro.format(besparing));
    zet("laad-km", centPerKm + " cent");
    zet("laad-terug", besparing > 0 ? jaarFmt.format(prijs / besparing) + " jaar" : "nooit");
  }

  function koppel(id, functie) {
    var form = document.getElementById(id);
    if (!form) return;
    form.addEventListener("input", function () { functie(form); });
    form.addEventListener("change", function () { functie(form); });
    form.addEventListener("submit", function (e) { e.preventDefault(); functie(form); });
    functie(form);
  }

  var batterijForm = document.getElementById("tool-batterij");
  if (batterijForm && batterijForm.elements["soort"]) {
    batterijForm.elements["soort"].addEventListener("change", function () { kiesVoorbeeld(batterijForm); });
  }
  koppel("tool-batterij", berekenBatterij);
  koppel("tool-salderen", berekenSalderen);
  koppel("tool-isde", berekenIsde);
  koppel("tool-airco", berekenAirco);
  koppel("tool-zon", berekenZon);
  koppel("tool-bespaar", berekenBespaar);
  koppel("tool-laad", berekenLaad);
})();
