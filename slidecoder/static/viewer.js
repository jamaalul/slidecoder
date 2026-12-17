(() => {
  "use strict";

  const deck = document.getElementById("sc-deck");
  const slides = Array.from(deck.querySelectorAll(".sc-slide"));
  const counter = document.getElementById("sc-counter");
  const fsBtn = document.getElementById("sc-fs");
  const W = Number(deck.dataset.width);
  const H = Number(deck.dataset.height);
  const exportMode = new URLSearchParams(location.search).has("export");
  document.body.classList.toggle("sc-export", exportMode);
  let current = 0;
  let idleTimer = null;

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

  function isFullscreen() {
    return Boolean(document.fullscreenElement || document.webkitFullscreenElement);
  }

  function scheduleIdle() {
    clearTimeout(idleTimer);
    document.body.classList.remove("sc-idle");
    if (document.body.classList.contains("sc-present")) {
      idleTimer = setTimeout(() => document.body.classList.add("sc-idle"), 2000);
    }
  }

  function syncFullscreen() {
    const active = isFullscreen();
    document.body.classList.toggle("sc-present", active);
    if (active) {
      closeGrid();
      scheduleIdle();
    } else {
      clearTimeout(idleTimer);
      document.body.classList.remove("sc-idle");
    }
    fit();
  }

  function toggleFullscreen() {
    if (exportMode) return;
    if (isFullscreen()) {
      const exit = document.exitFullscreen || document.webkitExitFullscreen;
      if (exit) Promise.resolve(exit.call(document)).catch(() => {});
    } else {
      const root = document.documentElement;
      const req = root.requestFullscreen || root.webkitRequestFullscreen;
      if (req) Promise.resolve(req.call(root)).catch(() => {});
    }
  }

  if (fsBtn) {
    fsBtn.addEventListener("click", toggleFullscreen);
  }
  document.addEventListener("fullscreenchange", syncFullscreen);
  document.addEventListener("webkitfullscreenchange", syncFullscreen);
  document.addEventListener("mousemove", () => {
    if (document.body.classList.contains("sc-present")) scheduleIdle();
  });

  document.addEventListener("keydown", (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.target && (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable)) return;
    switch (e.key) {
      case "ArrowRight": case "PageDown": case " ":
        e.preventDefault(); show(current + 1); break;
      case "ArrowLeft": case "PageUp":
        e.preventDefault(); show(current - 1); break;
      case "Home": show(0); break;
      case "End": show(slides.length - 1); break;
      case "f": case "F":
        e.preventDefault(); toggleFullscreen(); break;
      case "g": case "G": toggleGrid(); break;
      case "m": case "M": document.body.classList.toggle("sc-guides"); break;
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

  window.__sc = { show: show, count: slides.length, toggleFullscreen: toggleFullscreen };
})();