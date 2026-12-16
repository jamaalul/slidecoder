(() => {
  "use strict";

  const deck = document.getElementById("sc-deck");
  const slides = Array.from(deck.querySelectorAll(".sc-slide"));
  const counter = document.getElementById("sc-counter");
  const W = Number(deck.dataset.width);
  const H = Number(deck.dataset.height);
  let current = 0;

  function fit() {
    const scale = Math.min(window.innerWidth / W, window.innerHeight / H);
    deck.style.transform = "scale(" + scale + ")";
  }

  function show(index) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((el, i) => el.classList.toggle("active", i === current));
    counter.textContent = (current + 1) + " / " + slides.length;
    try {
      history.replaceState(null, "", location.pathname + location.search + "#" + (current + 1));
    } catch (e) { /* some browsers refuse on file:// - not important */ }
  }

  function fromHash() {
    const n = parseInt(location.hash.slice(1), 10);
    return Number.isFinite(n) ? n - 1 : 0;
  }

  document.addEventListener("keydown", (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    switch (e.key) {
      case "ArrowRight": case "PageDown": case " ":
        e.preventDefault(); show(current + 1); break;
      case "ArrowLeft": case "PageUp":
        e.preventDefault(); show(current - 1); break;
      case "Home": show(0); break;
      case "End": show(slides.length - 1); break;
    }
  });
  window.addEventListener("resize", fit);
  window.addEventListener("hashchange", () => show(fromHash()));

  fit();
  show(fromHash());

  window.__sc = { show: show, count: slides.length };
})();