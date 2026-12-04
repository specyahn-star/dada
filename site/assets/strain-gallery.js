// Dada strain archive — List / Gallery toggle and 3D jewel-case gallery.
// Reads the strain cards already on the page, so search, filters and sort carry over.
(() => {
  const section = document.querySelector(".catalog-section");
  const grid = section?.querySelector(".strain-grid");
  if (!section || !grid) return;

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const STORE_KEY = "dada-strain-view";
  const params = new URLSearchParams(location.search);
  let view = params.get("view") === "gallery" ? "gallery" : "list";
  try {
    if (!params.has("view") && localStorage.getItem(STORE_KEY) === "gallery") view = "gallery";
  } catch {}

  // ---------- Toggle ----------
  const icons = {
    list: '<svg viewBox="0 0 12 12" aria-hidden="true"><rect x="0" y="0" width="5" height="5" fill="currentColor"/><rect x="7" y="0" width="5" height="5" fill="currentColor"/><rect x="0" y="7" width="5" height="5" fill="currentColor"/><rect x="7" y="7" width="5" height="5" fill="currentColor"/></svg>',
    gallery: '<svg viewBox="0 0 12 12" aria-hidden="true"><rect x="1" y="2" width="8" height="8" fill="none" stroke="currentColor" stroke-width="1.2" transform="skewY(-12) translate(0 2)"/><rect x="3" y="1" width="8" height="8" fill="none" stroke="currentColor" stroke-width="1.2" transform="skewY(-12) translate(0 2)"/></svg>',
  };
  const toggle = document.createElement("div");
  toggle.className = "view-toggle";
  toggle.setAttribute("role", "group");
  toggle.setAttribute("aria-label", "Archive view");
  toggle.innerHTML =
    `<button type="button" data-view="list" aria-pressed="false">${icons.list}LIST</button>` +
    `<button type="button" data-view="gallery" aria-pressed="false">${icons.gallery}GALLERY</button>`;
  (section.querySelector(".search-sort") || section.querySelector("[data-filter-toolbar]"))?.append(toggle);

  // ---------- Stage ----------
  const stage = document.createElement("div");
  stage.className = "strain-gallery";
  stage.hidden = true;
  stage.tabIndex = 0;
  stage.setAttribute("role", "region");
  stage.setAttribute("aria-roledescription", "3D gallery");
  stage.setAttribute("aria-label", "Strain gallery. Use arrow keys to browse, Enter to open.");
  stage.innerHTML = `
    <div class="sg-world"><div class="sg-scene"></div></div>
    <div class="sg-hud sg-hud-tl">THE PERMANENT COLLECTION / GALLERY</div>
    <div class="sg-hud sg-hud-tr"><span class="sg-count">01 / 52</span></div>
    <div class="sg-hud sg-hud-bl"><span class="sg-focus-code"></span><span class="sg-focus-name"></span><span class="sg-focus-gen"></span></div>
    <div class="sg-hud sg-hud-br">SCROLL OR DRAG ↔ · CLICK TO OPEN</div>
    <button type="button" class="sg-nav sg-prev" aria-label="Previous strain">←</button>
    <button type="button" class="sg-nav sg-next" aria-label="Next strain">→</button>
    <div class="sg-modes" role="group" aria-label="Gallery layout">
      <button type="button" data-layout="skewed" aria-pressed="true">Skewed</button>
      <button type="button" data-layout="wave" aria-pressed="false">Wave</button>
      <button type="button" data-layout="shelf" aria-pressed="false">Shelf</button>
      <button type="button" data-layout="arc" aria-pressed="false">Arc</button>
    </div>
    <button type="button" class="sg-back">← Back</button>
    <div class="sg-info" aria-live="polite">
      <p class="sg-kicker"></p><h3></h3><p class="sg-gen"></p><div class="sg-tags"></div>
      <a class="sg-link" href="#">VIEW FULL PROFILE <span aria-hidden="true">↗</span></a>
      <p class="sg-hint">DRAG TO TURN THE CASE · CLICK IT TO OPEN OR CLOSE</p>
    </div>`;
  grid.before(stage);
  const scene = stage.querySelector(".sg-scene");
  const countEl = stage.querySelector(".sg-count");
  const focusCode = stage.querySelector(".sg-focus-code");
  const focusName = stage.querySelector(".sg-focus-name");
  const focusGen = stage.querySelector(".sg-focus-gen");
  const info = stage.querySelector(".sg-info");

  // ---------- Data from cards ----------
  const cases = new Map(); // href -> {el, data}
  function readCard(card) {
    const link = card.querySelector("h3 a") || card.querySelector("a");
    const img = card.querySelector(".card-photo img, img");
    const meta = [...card.querySelectorAll(".card-meta span")].map((s) => s.textContent.trim());
    return {
      href: link?.getAttribute("href") || "#",
      name: card.dataset.name || link?.textContent.trim() || "",
      code: card.querySelector(".card-code")?.textContent.trim() || "",
      img: img?.getAttribute("src") || "",
      genetics: card.querySelector(".card-genetics")?.textContent.trim() || "",
      collection: meta[0] || "",
      format: meta[1] || "",
      flavors: [...card.querySelectorAll(".flavor-tags span")].map((s) => s.textContent.trim()),
      card,
    };
  }
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

  function buildCase(d) {
    const el = document.createElement("div");
    el.className = "jc";
    el.tabIndex = -1;
    el.setAttribute("role", "button");
    el.setAttribute("aria-label", `Open ${d.name}`);
    const bg = d.img ? `background-image:url('${d.img.replace(/'/g, "%27")}')` : "";
    el.innerHTML = `<div class="jc-body">
      <div class="jc-f jc-tray"></div>
      <div class="jc-f jc-insert"><i style="${bg}"></i><b>${esc(d.name)}</b><small>${esc(d.code)}</small></div>
      <div class="jc-disc"><div class="jc-spin"><div class="jc-da" style="${bg}"><em>${esc(d.code || "DADA")}</em></div><div class="jc-db"></div></div></div>
      <div class="jc-f jc-lid"></div>
      <div class="jc-f jc-spine"><span><i style="${bg}"></i><b>${esc(d.name)}</b><small>${esc(d.code)}</small></span></div>
      <div class="jc-f jc-right"></div><div class="jc-f jc-top"></div><div class="jc-f jc-bottom"></div>
    </div>`;
    el.style.display = "none";
    scene.append(el);
    return el;
  }

  let items = []; // ordered, filtered [{el,data}]
  function sync() {
    const cards = [...grid.querySelectorAll("[data-catalog-item]")];
    const next = [];
    cards.forEach((card) => {
      const d = readCard(card);
      let entry = cases.get(d.href);
      if (!entry) {
        entry = { data: d, el: buildCase(d) };
        cases.set(d.href, entry);
      }
      if (!card.hidden) next.push(entry);
    });
    const keepHref = items[Math.round(t)]?.data.href;
    cases.forEach((e) => {
      if (!next.includes(e)) e.el.style.display = "none";
    });
    items = next;
    items.forEach((e, i) => {
      e.index = i;
    });
    const keep = items.findIndex((e) => e.data.href === keepHref);
    target = t = keep >= 0 ? keep : Math.min(t, Math.max(0, items.length - 1));
    if (selected && !items.includes(selected)) closeDetail(true);
    dirty = true;
  }

  // ---------- Layouts ----------
  // Each returns [x, y, z, rotateX, rotateY, rotateZ] for offset d (index − scroll position).
  const layouts = {
    skewed(d, u) {
      return [d * 62 * u, -d * 54 * u, -d * 110 * u, 10, -26, -2, 10];
    },
    wave(d, u) {
      const s = Math.sin(d * 0.55);
      return [(d * 58 + s * 70) * u, d * 66 * u, (-Math.abs(d) * 18 + s * 30) * u, 54, 10 + Math.cos(d * 0.55) * 12, -38 + s * 16, 11];
    },
    shelf(d, u) {
      const a = Math.min(Math.abs(d), 7);
      const x = Math.sign(d) * (a * 34 + a * a * 2.4 + Math.max(0, Math.abs(d) - 7) * 60) * u;
      const ry = 90 - Math.max(-62, Math.min(62, d * 11));
      return [x, 0, (-a * a * 7 + 40) * u, 0, ry, 0, 13];
    },
    arc(d, u) {
      return [d * 250 * u, (d * d * 16 - 20) * u, (-Math.abs(d) * 170 + 120) * u, 8, -d * 16 - 8, d * 4 - 6, 5];
    },
  };
  const offsets = { skewed: [-110, 110], wave: [-150, -190], shelf: [-40, 0], arc: [-60, 10] };
  let layout = "skewed";
  const rad = Math.PI / 180;
  const facingBack = (rx, ry) => Math.cos(rx * rad) * Math.cos(ry * rad) < 0;

  // ---------- State & render ----------
  let t = 0, target = 0, velocity = 0, dirty = true, raf = 0;
  let selected = null, detailRX = -10, detailRY = 24;
  let unit = 1, stageW = 1000, stageH = 700;

  function measure() {
    const r = stage.getBoundingClientRect();
    stageW = r.width || 1000;
    stageH = r.height || 700;
    unit = parseFloat(getComputedStyle(stage).getPropertyValue("--w")) / 230 || 1;
    dirty = true;
  }

  const fmt = (n) => String(n).padStart(2, "0");
  let lastFocus = -1;
  function render() {
    const fn = layouts[layout];
    items.forEach((e) => {
      if (e === selected) return;
      const d = e.index - t;
      const [x0, y0, z, rx, ry, rz, range] = fn(d, unit);
      const [ox, oy] = offsets[layout];
      const x = x0 + ox * unit, y = y0 + oy * unit;
      e.el.classList.toggle("is-flipped", facingBack(rx, ry));
      const ad = Math.abs(d);
      if (ad > range && !stage.classList.contains("is-morphing")) {
        e.el.style.display = "none";
        return;
      }
      e.el.style.display = "";
      const o = Math.max(0, Math.min(1, range - ad + 0.2, d < -2 && layout === "skewed" ? 1 + (d + 2) / 3 : 1));
      e.el.style.opacity = String(o);
      e.el.style.transform = `translate3d(${x}px,${y}px,${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg)`;
      e.el.style.zIndex = String(1000 - Math.round(ad * 10));
    });
    if (selected) placeSelected();
    const fi = Math.max(0, Math.min(items.length - 1, Math.round(t)));
    if (fi !== lastFocus && items[fi]) {
      lastFocus = fi;
      const d = items[fi].data;
      countEl.textContent = `${fmt(fi + 1)} / ${fmt(items.length)}`;
      focusCode.textContent = `${d.code} / ${d.collection.toUpperCase()}`;
      focusName.textContent = d.name;
      focusGen.textContent = d.genetics;
    }
    if (!items.length) {
      countEl.textContent = "00 / 00";
      focusName.textContent = "No strains match";
      focusCode.textContent = focusGen.textContent = "";
    }
  }

  function placeSelected() {
    const mobile = stageW < 760;
    const x = mobile ? 0 : -stageW * 0.13;
    const y = mobile ? -stageH * 0.2 : -stageH * 0.03;
    const z = mobile ? 60 : 150;
    selected.el.style.display = "";
    selected.el.style.opacity = "1";
    selected.el.style.zIndex = "2000";
    selected.el.classList.toggle("is-flipped", facingBack(detailRX, detailRY));
    selected.el.style.transform = `translate3d(${x}px,${y}px,${z}px) rotateX(${detailRX}deg) rotateY(${detailRY}deg)`;
  }

  function tick() {
    raf = 0;
    if (!dragging && !selected) {
      if (Math.abs(velocity) > 0.001) {
        target += velocity;
        velocity *= 0.92;
      }
      target = Math.max(0, Math.min(items.length - 1, target));
    }
    const diff = target - t;
    if (Math.abs(diff) > 0.0005) {
      t += diff * (reduceMotion ? 1 : 0.14);
      dirty = true;
    } else if (t !== target) {
      t = target;
      dirty = true;
    }
    if (dirty) {
      dirty = false;
      render();
    }
    if (!stage.hidden && (Math.abs(target - t) > 0.0005 || Math.abs(velocity) > 0.001 || dirty)) loop();
  }
  const loop = () => {
    if (!raf) raf = requestAnimationFrame(tick);
  };
  const kick = () => {
    dirty = true;
    loop();
  };

  let snapTimer = 0;
  function settle() {
    clearTimeout(snapTimer);
    snapTimer = setTimeout(() => {
      if (!dragging && !selected) {
        velocity = 0;
        target = Math.round(Math.max(0, Math.min(items.length - 1, target)));
        loop();
      }
    }, 160);
  }

  function morph() {
    stage.classList.add("is-morphing");
    clearTimeout(morph.timer);
    morph.timer = setTimeout(() => {
      stage.classList.remove("is-morphing");
      kick();
    }, 950);
  }

  // ---------- Detail ----------
  function openDetail(entry) {
    if (!entry || selected) return;
    selected = entry;
    target = t = entry.index;
    detailRX = -10;
    detailRY = 24;
    const d = entry.data;
    info.querySelector(".sg-kicker").textContent = `${d.code} / ${d.collection.toUpperCase()} / ${d.format}`;
    info.querySelector("h3").textContent = d.name;
    info.querySelector(".sg-gen").textContent = d.genetics;
    info.querySelector(".sg-tags").innerHTML = d.flavors.map((f) => `<span>${esc(f)}</span>`).join("");
    info.querySelector(".sg-link").setAttribute("href", d.href);
    entry.el.classList.add("is-selected");
    stage.classList.add("is-detail");
    render();
    clearTimeout(openDetail.timer);
    openDetail.timer = setTimeout(() => {
      if (selected === entry) {
        entry.el.classList.add("is-open");
        detailRY = 10;
        detailRX = -6;
        placeSelected();
      }
    }, reduceMotion ? 10 : 700);
    stage.querySelector(".sg-back").focus({ preventScroll: true });
  }

  function closeDetail(instant) {
    if (!selected) return;
    const entry = selected;
    clearTimeout(openDetail.timer);
    entry.el.classList.remove("is-open");
    const finish = () => {
      morph();
      entry.el.classList.remove("is-selected");
      stage.classList.remove("is-detail");
      if (selected === entry) selected = null;
      kick();
      stage.focus({ preventScroll: true });
    };
    if (instant || reduceMotion) finish();
    else setTimeout(finish, 420);
  }

  // ---------- Input ----------
  let dragging = false, moved = 0, lastX = 0, lastY = 0, lastTime = 0, downEntry = null, pointerId = null;
  const entryFromEvent = (ev) => {
    const el = ev.target.closest?.(".jc");
    if (!el) return null;
    for (const e of items) if (e.el === el) return e;
    return null;
  };

  stage.addEventListener("pointerdown", (ev) => {
    if (ev.button !== 0 || ev.target.closest("button, a, .sg-info")) return;
    dragging = true;
    moved = 0;
    lastX = ev.clientX;
    lastY = ev.clientY;
    lastTime = performance.now();
    velocity = 0;
    downEntry = entryFromEvent(ev);
    pointerId = ev.pointerId;
  });
  window.addEventListener("pointermove", (ev) => {
    if (!dragging || ev.pointerId !== pointerId) return;
    const dx = ev.clientX - lastX;
    const dy = ev.clientY - lastY;
    moved += Math.abs(dx) + Math.abs(dy);
    if (moved > 6) {
      if (!stage.classList.contains("is-grabbing")) {
        stage.classList.add("is-grabbing");
        try {
          stage.setPointerCapture(ev.pointerId);
        } catch {}
      }
      if (selected) {
        stage.classList.add("is-rotating");
        detailRY += dx * 0.45;
        detailRX = Math.max(-70, Math.min(70, detailRX - dy * 0.35));
        placeSelected();
      } else {
        const now = performance.now();
        const step = (-dx / (170 * unit));
        target += step;
        t += step;
        velocity = (step / Math.max(1, now - lastTime)) * 16;
        lastTime = now;
        dirty = true;
        loop();
      }
    }
    lastX = ev.clientX;
    lastY = ev.clientY;
  });
  const endDrag = (ev) => {
    if (!dragging || (ev && ev.pointerId !== pointerId)) return;
    dragging = false;
    stage.classList.remove("is-grabbing", "is-rotating");
    if (moved <= 6) {
      if (selected) {
        if (downEntry === selected) selected.el.classList.toggle("is-open");
      } else if (downEntry) openDetail(downEntry);
    } else if (!selected) {
      loop();
      settle();
    }
    downEntry = null;
  };
  window.addEventListener("pointerup", endDrag);
  window.addEventListener("pointercancel", endDrag);

  stage.addEventListener(
    "wheel",
    (ev) => {
      if (selected || !items.length) return;
      const delta = Math.abs(ev.deltaX) > Math.abs(ev.deltaY) ? ev.deltaX : ev.deltaY;
      const atStart = target <= 0.001 && delta < 0;
      const atEnd = target >= items.length - 1.001 && delta > 0;
      if (atStart || atEnd) return; // let the page scroll past the gallery
      ev.preventDefault();
      const scale = ev.deltaMode === 1 ? 0.12 : 0.0042;
      target = Math.max(0, Math.min(items.length - 1, target + delta * scale));
      velocity = 0;
      loop();
      settle();
    },
    { passive: false },
  );

  stage.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && selected) {
      ev.preventDefault();
      closeDetail();
      return;
    }
    if (selected || ev.target.closest("a, .sg-modes, .sg-back")) return;
    const k = ev.key;
    if (["ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp"].includes(k)) {
      ev.preventDefault();
      const dir = k === "ArrowRight" || k === "ArrowDown" ? 1 : -1;
      target = Math.max(0, Math.min(items.length - 1, Math.round(target) + dir));
      loop();
    } else if ((k === "Enter" || k === " ") && ev.target === stage) {
      ev.preventDefault();
      openDetail(items[Math.round(t)]);
    }
  });

  const step = (dir) => {
    target = Math.max(0, Math.min(items.length - 1, Math.round(target) + dir));
    velocity = 0;
    loop();
  };
  stage.querySelector(".sg-prev").addEventListener("click", () => step(-1));
  stage.querySelector(".sg-next").addEventListener("click", () => step(1));
  stage.querySelector(".sg-back").addEventListener("click", () => closeDetail());
  stage.querySelectorAll("[data-layout]").forEach((btn) =>
    btn.addEventListener("click", () => {
      if (btn.dataset.layout === layout) return;
      layout = btn.dataset.layout;
      stage.querySelectorAll("[data-layout]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      morph();
      kick();
    }),
  );

  // ---------- View switching ----------
  function setView(v, remember) {
    view = v;
    toggle.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === v)));
    const gallery = v === "gallery";
    section.classList.toggle("is-gallery", gallery);
    stage.hidden = !gallery;
    if (remember) {
      try {
        localStorage.setItem(STORE_KEY, v);
      } catch {}
    }
    if (gallery) {
      measure();
      sync();
      lastFocus = -1;
      morph();
      kick();
    } else if (selected) closeDetail(true);
  }
  toggle.addEventListener("click", (ev) => {
    const b = ev.target.closest("button[data-view]");
    if (b) setView(b.dataset.view, true);
  });

  // Keep in step with search / filters / sort.
  let syncTimer = 0;
  new MutationObserver(() => {
    if (stage.hidden) return;
    clearTimeout(syncTimer);
    syncTimer = setTimeout(() => {
      sync();
      lastFocus = -1;
      kick();
    }, 40);
  }).observe(grid, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden"] });

  window.addEventListener("resize", () => {
    if (!stage.hidden) {
      measure();
      kick();
    }
  });

  const start = () => setView(view, false);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
