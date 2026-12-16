(() => {
  "use strict";

  const deck = document.getElementById("sc-deck");
  const slides = Array.from(deck.querySelectorAll(".sc-slide"));
  const counter = document.getElementById("sc-counter");
  const W = Number(deck.dataset.width);
  const H = Number(deck.dataset.height);
  const exportMode = new URLSearchParams(location.search).has("export");
  document.body.classList.toggle("sc-export", exportMode);
  let current = 0;

    function fit() {
    if (exportMode) {
      deck.style.transform = "none";
      return;
    }
    const scale = Math.min(window.innerWidth / W, window.innerHeight / H);
    deck.style.transform = "scale(" + scale + ")";
  }

  function show(index) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((el, i) => el.classList.toggle("active", i === current));
    counter.textContent = (current + 1) + " / " + slides.length;
    try {
      history.replaceState(null, "", location.pathname + location.search + "#" + (current + 1));
    } catch (e) {}
  }

  function fromHash() {
    const n = parseInt(location.hash.slice(1), 10);
    return Number.isFinite(n) ? n - 1 : 0;
  }

  const grid = document.getElementById("sc-grid");
  const THUMB_W = 320;

  function openGrid() {
    grid.innerHTML = "";
    slides.forEach((slide, i) => {
      const thumb = document.createElement("div");
      thumb.className = "sc-thumb" + (i === current ? " current" : "");
      thumb.style.width = THUMB_W + "px";
      thumb.style.height = Math.round(THUMB_W * H / W) + "px";
      const clone = slide.cloneNode(true);
      clone.classList.add("active");
      clone.style.cssText = "inset:auto;top:0;left:0;width:" + W + "px;height:" + H +
        "px;transform-origin:0 0;transform:scale(" + (THUMB_W / W) + ")";
      thumb.appendChild(clone);
      thumb.addEventListener("click", () => { closeGrid(); show(i); });
      grid.appendChild(thumb);
    });
    document.body.classList.add("sc-grid");
  }
  function closeGrid() { document.body.classList.remove("sc-grid"); }
  function toggleGrid() {
    if (document.body.classList.contains("sc-grid")) closeGrid(); else openGrid();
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
      case "g": toggleGrid(); break;
      case "m": document.body.classList.toggle("sc-guides"); break;
      case "Escape": closeGrid(); break;
    }
  });
  window.addEventListener("resize", fit);
  window.addEventListener("hashchange", () => show(fromHash()));

  fit();
  show(fromHash());

  function generatedStyles() {
    return Array.from(document.querySelectorAll("style")).filter((s) =>
      s.getAttribute("type") !== "text/tailwindcss" && !s.hasAttribute("data-slidecoder"));
  }
  const nextFrame = () => new Promise((r) => requestAnimationFrame(r));
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  async function waitUntilReady() {
    if (document.querySelector("script[data-tailwind-cdn]")) {
      const start = performance.now();
      while (performance.now() - start < 8000) {
        if (generatedStyles().some((s) => s.textContent.length > 200)) break;
        await sleep(50);
      }
    }
    await Promise.all(Array.from(document.fonts).map((f) => f.load().catch(() => {})));
    await document.fonts.ready;
    await Promise.all(Array.from(document.images).map((img) => img.decode().catch(() => {})));
    await nextFrame();
    await nextFrame();
    window.__SLIDECODER_READY__ = true;
  }
  waitUntilReady();

  window.__sc = { show: show, count: slides.length };
})();