// @ts-nocheck — Leaflet is loaded at runtime from cdnjs.
// Dada stockist map — Leaflet + OpenStreetMap edition (no API key, works on any static host).
// Replaces the Manus Google Maps proxy loader. Same markup, same behaviour.
const LEAFLET_JS = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js";
const LEAFLET_CSS = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css";

function loadLeaflet() {
  const w = window;
  if (w.L?.map) return Promise.resolve(w.L);
  return new Promise((resolve, reject) => {
    const timer = window.setTimeout(() => reject(new Error("Map loading timed out")), 20000);
    if (!document.querySelector(`link[href="${LEAFLET_CSS}"]`)) {
      const css = document.createElement("link");
      css.rel = "stylesheet";
      css.href = LEAFLET_CSS;
      document.head.append(css);
    }
    const style = document.createElement("style");
    style.textContent = `
.stockist-map-canvas .leaflet-tile-pane{filter:grayscale(1) sepia(.18) contrast(.92) brightness(1.04)}
.stockist-map-canvas{background:#e3e7df;font-family:var(--body)}
.stockist-map-canvas .leaflet-popup-content-wrapper{border-radius:0;background:var(--paper,#f3f2ec);box-shadow:0 8px 30px rgba(23,25,21,.18);border:1px solid var(--line,#d3d4ca)}
.stockist-map-canvas .leaflet-popup-tip{background:var(--paper,#f3f2ec)}
.stockist-map-canvas .leaflet-popup-content{margin:14px 16px}
.stockist-map-canvas .leaflet-control-zoom a{border-radius:0;color:var(--ink,#171915)}
.stockist-map-canvas .leaflet-control-attribution{font-size:9px;background:rgba(243,242,236,.85)}
.dada-pin{background:none;border:0}
.stockist-map-canvas .map-popup-actions a{color:var(--ink,#171915)}`;
    document.head.append(style);
    const script = document.createElement("script");
    script.src = LEAFLET_JS;
    script.async = true;
    script.crossOrigin = "anonymous";
    script.onload = () => {
      window.clearTimeout(timer);
      w.L?.map ? resolve(w.L) : reject(new Error("Map library unavailable"));
    };
    script.onerror = () => {
      window.clearTimeout(timer);
      reject(new Error("Map is unavailable"));
    };
    document.head.append(script);
  });
}

export function setupStockistDirectory() {
  const canvas = document.querySelector("#stockist-map");
  const status = document.querySelector("#map-status");
  const fitButton = document.querySelector("#map-fit");
  const search = document.querySelector("#stockist-search");
  const cards = [...document.querySelectorAll("[data-stockist]")];
  const locations = JSON.parse(document.querySelector("#stockist-map-data")?.textContent || "[]");
  let region = "all";
  let map;
  let L;
  const markers = new Map();

  const visibleLocations = () =>
    locations.filter((loc) => cards.some((card) => card.dataset.stockistId === loc.id && !card.hidden));

  function fitVisible() {
    if (!map || !L) return;
    const visible = visibleLocations();
    if (!visible.length) return;
    if (visible.length === 1) {
      map.setView([visible[0].latitude, visible[0].longitude], 14);
      return;
    }
    map.fitBounds(L.latLngBounds(visible.map((loc) => [loc.latitude, loc.longitude])), { padding: [60, 60] });
  }

  function applyFilters() {
    const query = search?.value.trim().toLowerCase() || "";
    let count = 0;
    cards.forEach((card) => {
      const match =
        (card.dataset.name || "").includes(query) &&
        (region === "all" || card.dataset.stockistRegion === region);
      card.hidden = !match;
      if (match) count++;
      const marker = markers.get(card.dataset.stockistId || "");
      if (marker && map) {
        if (match) marker.addTo(map);
        else marker.remove();
      }
    });
    const counter = document.querySelector("#stockist-count");
    if (counter) counter.textContent = `${count} ${count === 1 ? "STOCKIST LOCATION" : "STOCKIST LOCATIONS"}`;
    const empty = document.querySelector(".stockist-empty");
    if (empty) empty.hidden = count !== 0;
    map?.closePopup();
    if (map && status) {
      status.hidden = count !== 0;
      status.textContent = "No map locations match. Try another name or choose All locations.";
    }
    if (fitButton) fitButton.disabled = !map || count === 0;
    fitVisible();
  }

  search?.addEventListener("input", applyFilters);
  document.querySelectorAll("[data-region]").forEach((button) =>
    button.addEventListener("click", () => {
      region = button.dataset.region || "all";
      document
        .querySelectorAll("[data-region]")
        .forEach((other) => other.setAttribute("aria-pressed", String(other === button)));
      applyFilters();
    }),
  );
  fitButton?.addEventListener("click", fitVisible);

  function link(text, href, external = true) {
    const a = document.createElement("a");
    a.textContent = text;
    a.href = href;
    if (external) {
      a.target = "_blank";
      a.rel = "noopener noreferrer";
    }
    return a;
  }

  function openPopup(loc) {
    const marker = markers.get(loc.id);
    if (!map || !marker) return;
    const box = document.createElement("div");
    box.className = "map-popup";
    const label = document.createElement("p");
    label.className = "mono";
    label.textContent = `DADA MAP LISTING / ${String(loc.number).padStart(2, "0")}`;
    const title = document.createElement("h3");
    title.textContent = loc.name;
    const where = document.createElement("p");
    where.textContent = loc.locationText;
    const actions = document.createElement("div");
    actions.className = "map-popup-actions";
    if (loc.menuUrl) actions.append(link("DADA MENU ↗", loc.menuUrl));
    const details = link("STORE DETAILS ↓", `#store-${loc.id}`, false);
    details.addEventListener("click", () =>
      document.querySelector(`#store-${loc.id}`)?.focus({ preventScroll: true }),
    );
    actions.append(link("VIEW PLACE ↗", loc.placeUrl), link("DIRECTIONS ↗", loc.directionsUrl), details);
    box.append(label, title, where, actions);
    marker.bindPopup(box, { maxWidth: 300, minWidth: 220 }).openPopup();
  }

  async function init() {
    if (!canvas) return;
    try {
      L = await loadLeaflet();
      map = L.map(canvas, {
        center: [40.8, -73.6],
        zoom: 9,
        scrollWheelZoom: false,
        zoomControl: true,
      });
      L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>',
      }).addTo(map);
      // Cooperative gestures: wheel-zoom only after the map is clicked/focused.
      map.on("focus click", () => map.scrollWheelZoom.enable());
      map.on("blur mouseout", () => map.scrollWheelZoom.disable());

      locations.forEach((loc) => {
        const size = loc.number >= 100 ? 11 : 14;
        const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="42" height="50" viewBox="0 0 42 50"><path d="M21 49C21 49 2 30 2 21a19 19 0 1 1 38 0c0 9-19 28-19 28z" fill="#171915" stroke="#f3f2ec" stroke-width="2"/><circle cx="21" cy="21" r="14" fill="#d8ee65"/><text x="21" y="26" text-anchor="middle" font-family="Arial,sans-serif" font-size="${size}" font-weight="700" fill="#171915">${loc.number}</text></svg>`;
        const icon = L.divIcon({ html: svg, className: "dada-pin", iconSize: [42, 50], iconAnchor: [21, 49], popupAnchor: [0, -44] });
        const marker = L.marker([loc.latitude, loc.longitude], {
          icon,
          title: `${loc.number}. ${loc.name} — ${loc.locationText}`,
          alt: `${loc.number}. ${loc.name}`,
          keyboard: true,
        }).addTo(map);
        marker.on("click", () => openPopup(loc));
        markers.set(loc.id, marker);
      });

      document.querySelectorAll("[data-show-on-map]").forEach((button) => {
        button.disabled = false;
        button.addEventListener("click", () => {
          const loc = locations.find((item) => item.id === button.dataset.showOnMap);
          if (!loc || !map) return;
          const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
          document
            .querySelector("#stockist-map-panel")
            ?.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
          map.setView([loc.latitude, loc.longitude], 14);
          openPopup(loc);
          canvas.focus({ preventScroll: true });
        });
      });
      canvas.setAttribute("aria-busy", "false");
      applyFilters();
    } catch {
      canvas.setAttribute("aria-busy", "false");
      if (status) {
        status.hidden = false;
        status.textContent =
          "The interactive map is unavailable right now. Use the retailer addresses and directions below.";
      }
    }
  }

  applyFilters();
  init();
}

