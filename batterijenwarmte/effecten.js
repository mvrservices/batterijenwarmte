/* Effecten Batterijenwarmte.online: 3D-kantelen, verschijnen bij scrollen, aftellen. */
(function () {
  "use strict";
  var rustig = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var muis = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  // Header schaduw bij scrollen
  var kop = document.querySelector(".site-header");
  function scrol() { if (kop) kop.classList.toggle("gescrold", window.scrollY > 8); }
  window.addEventListener("scroll", scrol, { passive: true }); scrol();

  // Verschijnen bij scrollen
  var items = document.querySelectorAll(".reveal");
  if (!rustig && "IntersectionObserver" in window && items.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("zichtbaar"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -40px 0px" });
    items.forEach(function (el, i) {
      el.style.transitionDelay = (i % 4) * 70 + "ms";
      io.observe(el);
    });
  } else {
    items.forEach(function (el) { el.classList.add("zichtbaar"); });
  }

  // 3D-kantelen met de muis
  if (muis && !rustig) {
    document.querySelectorAll(".kantel").forEach(function (el) {
      var max = parseFloat(el.getAttribute("data-diepte") || "7");
      el.addEventListener("pointermove", function (ev) {
        var r = el.getBoundingClientRect();
        var x = (ev.clientX - r.left) / r.width - 0.5;
        var y = (ev.clientY - r.top) / r.height - 0.5;
        el.style.transform = "perspective(900px) rotateX(" + (-y * max).toFixed(2) + "deg) rotateY(" + (x * max).toFixed(2) + "deg) translateY(-4px)";
      });
      el.addEventListener("pointerleave", function () { el.style.transform = ""; });
    });
  }

  // Aftellen tot 1 januari 2027
  var dagen = document.getElementById("dagen-tot");
  if (dagen) {
    var nu = new Date();
    var vandaag = new Date(nu.getFullYear(), nu.getMonth(), nu.getDate());
    var doel = new Date(2027, 0, 1);
    var n = Math.round((doel - vandaag) / 86400000);
    var banner = dagen.closest(".aftel");
    if (n > 0) { dagen.textContent = n; }
    else if (banner) { banner.style.display = "none"; }
  }

  // Uitkomsten van rekentools laten oplichten bij wijziging
  if (!rustig && "MutationObserver" in window) {
    document.querySelectorAll(".getal .waarde").forEach(function (w) {
      var vorige = w.textContent;
      new MutationObserver(function () {
        if (w.textContent === vorige) return;
        vorige = w.textContent;
        w.classList.remove("pulse"); void w.offsetWidth; w.classList.add("pulse");
      }).observe(w, { childList: true, characterData: true, subtree: true });
    });
  }
})();
