/* Kerstpopup Batterijenwarmte.online - stopt vanzelf op 1 januari 2027 om 00.00 uur.
   Plaatsen: <script src="/kerst/popup.js" defer></script> vlak voor </body> op de homepage. */
(function () {
  var EINDE = Date.parse('2027-01-01T00:00:00+01:00'), SLEUTEL = 'bwkerst2026';
  if (Date.now() >= EINDE || location.hash || !window.HTMLDialogElement) return;
  try { if (localStorage.getItem(SLEUTEL)) return; } catch (e) { return; }

  var css = document.createElement('style');
  css.textContent =
    '.bwk{box-sizing:border-box;width:min(820px,calc(100vw - 28px));max-height:calc(100vh - 28px);max-height:calc(100dvh - 28px);margin:auto;padding:0;border:0;border-radius:22px;overflow:auto;background:#fff;color:#154d33;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;box-shadow:0 28px 80px rgba(4,30,22,.45)}' +
    '.bwk *{box-sizing:border-box}' +
    '.bwk::backdrop{background:rgba(6,30,24,.72)}' +
    '.bwk-in{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:center}' +
    '.bwk video{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;background:#0b2523}' +
    '.bwk-t{padding:30px 32px}' +
    '.bwk-t img{display:block;width:250px;max-width:100%;height:auto;margin:0 0 18px}' +
    '.bwk h2{margin:0 0 12px;font-size:29px;line-height:1.15;font-weight:700;letter-spacing:-.01em;color:#154d33;text-wrap:balance}' +
    '.bwk p b{display:inline-block;margin-top:8px;color:#154d33}.bwk p{margin:0 0 22px;font-size:16px;line-height:1.55;color:#3f4c46}' +
    '.bwk button{display:block;width:100%;min-height:48px;padding:0 18px;border-radius:10px;font:700 16px/1.2 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;cursor:pointer}' +
    '.bwk .geluid{border:0;background:#f2a516;color:#1d2521}.bwk .geluid:hover{background:#ffbb3d}' +
    '.bwk .dicht{margin-top:10px;border:1px solid #1f6f4a;background:#fff;color:#1f6f4a}.bwk .dicht:hover{background:#e8f3ec}' +
    '.bwk p.info{margin:16px 0 0;font-size:13.5px;line-height:1.45;color:#5c6862}.bwk p.info a{color:#1f6f4a;text-decoration:underline;text-underline-offset:2px}' +
    '.bwk button:focus-visible{outline:3px solid #154d33;outline-offset:3px}' +
    '@media(max-width:640px){.bwk{width:min(400px,calc(100vw - 28px))}.bwk-in{grid-template-columns:minmax(0,1fr)}.bwk video{aspect-ratio:auto;height:44vh;height:44dvh;object-position:50% 30%;object-fit:contain}.bwk-t{padding:18px 20px 20px;text-align:center}.bwk-t img{display:none}.bwk h2{font-size:23px;margin-bottom:8px}.bwk p{font-size:15px;line-height:1.45;margin-bottom:14px}.bwk button{min-height:46px}.bwk p.info{margin:12px 0 0;font-size:13px}.bwk video{height:38vh;height:38dvh}}';
  document.head.appendChild(css);

  var d = document.createElement('dialog');
  d.className = 'bwk';
  d.setAttribute('aria-labelledby', 'bwk-titel');
  d.innerHTML =
    '<div class="bwk-in"><video playsinline muted loop preload="none" poster="/kerst/poster.jpg" aria-label="Kerstvideo van Batterijenwarmte.online"><source src="/kerst/kerstvideo.mp4" type="video/mp4"></video>' +
    '<div class="bwk-t"><img src="/kerst/logo.png" width="900" height="130" alt="Batterijenwarmte.online">' +
    '<h2 id="bwk-titel">Fijne kerstdagen en een zonnig 2027</h2>' +
    '<p>Bedankt voor je bezoek in 2026. Ik wens jou en iedereen die je lief is warme feestdagen en een gezond nieuw jaar.<br><b>Michel</b></p>' +
    '<button type="button" class="geluid">Speel af met geluid</button>' +
    '<button type="button" class="dicht">Verder naar de website</button><p class="info">Alle uitleg en rekentools vind je gratis op de site. Ik verdien aan affiliatelinks, jij betaalt niets extra. <a href="/over.html#verdienmodel">Zo werkt dat</a>.</p></div></div>';
  document.body.appendChild(d);

  var v = d.querySelector('video'), g = d.querySelector('.geluid'), vast = '';
  v.muted = true;
  function speel() { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  function label() { g.textContent = v.muted || v.paused ? 'Speel af met geluid' : 'Geluid uit'; }
  g.addEventListener('click', function () {
    if (v.muted || v.paused) { v.muted = false; v.volume = 1; v.loop = false; v.currentTime = 0; speel(); }
    else v.muted = true;
    label();
  });
  ['volumechange', 'play', 'pause', 'ended'].forEach(function (e) { v.addEventListener(e, label); });
  d.querySelector('.dicht').addEventListener('click', function () { d.close(); });
  d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
  d.addEventListener('close', function () { v.pause(); document.documentElement.style.overflow = vast; });

  setTimeout(function () {
    if (document.querySelector('dialog[open]')) return;
    vast = document.documentElement.style.overflow;
    document.documentElement.style.overflow = 'hidden';
    d.showModal();
    if (!matchMedia('(prefers-reduced-motion:reduce)').matches) speel();
    try { localStorage.setItem(SLEUTEL, '1'); } catch (e) {}
  }, 1200);
})();
