// Dada strain archive — measuring-loupe hover for strain photos in the list view.
// A round glass with a metal bezel follows the cursor over a card photo and shows a
// sharp, fisheye-magnified view of the full-resolution image (WebGL; 2D fallback).
// Pointer devices only. The lens never takes clicks, so the card link works as before.
(() => {
  const hoverQuery = window.matchMedia("(hover: hover) and (pointer: fine)");
  const motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  const SELECTOR = ".strain-grid .card-photo";

  const MAG = 1.7; // base magnification of the displayed photo
  const BULGE = 0.36; // barrel distortion: centre ≈ MAG / (1 - BULGE), edges compressed
  const FRINGE = 0.018; // chromatic fringe at the rim of the glass
  const GLASS = 0.79; // glass radius as a share of the bezel radius
  const MAX_DPR = 2;

  let lens = null, body = null, canvas = null, rimText = null, renderer = null;
  let active = null; // { photo, img, card }
  let visible = false;
  let mouseX = 0, mouseY = 0, posX = 0, posY = 0, size = 0;
  let raf = 0, lastT = 0, snapNext = true;
  let enabled = false;

  // ---------- DOM ----------
  function build() {
    lens = document.createElement("div");
    lens.className = "dx-loupe";
    lens.setAttribute("aria-hidden", "true");
    const ticks = [];
    for (let i = 0; i < 120; i++) {
      const a = (i / 120) * Math.PI * 2;
      const long = i % 10 === 0, mid = i % 5 === 0;
      const r1 = 99, r2 = long ? 93.2 : mid ? 94.6 : 95.9;
      const c = Math.cos(a), s = Math.sin(a);
      ticks.push(`M${(100 + c * r1).toFixed(2)} ${(100 + s * r1).toFixed(2)}L${(100 + c * r2).toFixed(2)} ${(100 + s * r2).toFixed(2)}`);
    }
    lens.innerHTML = `
      <div class="dx-loupe-body">
        <div class="dx-loupe-glass"><canvas></canvas><span class="dx-loupe-shade"></span><span class="dx-loupe-glint"></span></div>
        <svg class="dx-loupe-rim" viewBox="0 0 200 200">
          <defs>
            <radialGradient id="dxl-metal" cx="100" cy="100" r="100" gradientUnits="userSpaceOnUse">
              <stop offset=".78" stop-color="#5f605d"/><stop offset=".815" stop-color="#8b8c89"/><stop offset=".86" stop-color="#a9aaa7"/>
              <stop offset=".93" stop-color="#9d9e9b"/><stop offset=".975" stop-color="#b9bab7"/><stop offset="1" stop-color="#777875"/>
            </radialGradient>
            <linearGradient id="dxl-light" x1=".2" y1="0" x2=".8" y2="1">
              <stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".2"/>
            </linearGradient>
            <linearGradient id="dxl-lip" x1=".2" y1="1" x2=".8" y2="0">
              <stop offset="0" stop-color="#e4e4e1"/><stop offset=".45" stop-color="#8d8e8b"/><stop offset="1" stop-color="#3f403d"/>
            </linearGradient>
            <path id="dxl-arc" d="M100 100m-87.4 0a87.4 87.4 0 1 1 174.8 0a87.4 87.4 0 1 1 -174.8 0"/>
          </defs>
          ${["url(#dxl-metal)", "url(#dxl-light)"].map((fill) => `<path fill="${fill}" fill-rule="evenodd" d="M100 0.6a99.4 99.4 0 1 1 0 198.8a99.4 99.4 0 1 1 0-198.8zM100 ${100 - GLASS * 100 - 1}a${GLASS * 100 + 1} ${GLASS * 100 + 1} 0 1 0 0 ${2 * (GLASS * 100 + 1)}a${GLASS * 100 + 1} ${GLASS * 100 + 1} 0 1 0 0-${2 * (GLASS * 100 + 1)}z"/>`).join("")}
          <circle cx="100" cy="100" r="99" fill="none" stroke="rgba(255,255,255,.35)" stroke-width=".6"/>
          <path d="${ticks.join("")}" stroke="#f1f1ee" stroke-width=".55" stroke-linecap="round" opacity=".9"/>
          <circle cx="100" cy="100" r="91.6" fill="none" stroke="rgba(23,25,21,.22)" stroke-width=".5"/>
          <text class="dx-loupe-text" fill="#f3f2ec"><textPath href="#dxl-arc" startOffset="0" lengthAdjust="spacing" textLength="548"></textPath></text>
          <circle cx="100" cy="100" r="${GLASS * 100 + 1.6}" fill="none" stroke="url(#dxl-lip)" stroke-width="3.2"/>
          <circle cx="100" cy="100" r="${GLASS * 100}" fill="none" stroke="rgba(23,25,21,.55)" stroke-width=".7"/>
          <circle cx="100" cy="100" r="${GLASS * 100 + 3.1}" fill="none" stroke="rgba(23,25,21,.35)" stroke-width=".5"/>
          <circle cx="100" cy="4.2" r="1.5" fill="#f3f2ec" opacity=".85"/>
        </svg>
      </div>`;
    body = lens.firstElementChild;
    canvas = lens.querySelector("canvas");
    rimText = lens.querySelector("textPath");
    document.body.append(lens);
    renderer = makeGL(canvas) || make2D(canvas);
  }

  // ---------- Renderers ----------
  function makeGL(cv) {
    let gl;
    try { gl = cv.getContext("webgl", { premultipliedAlpha: true, antialias: false, alpha: true }); } catch { gl = null; }
    if (!gl) return null;
    const vs = `attribute vec2 a;varying vec2 p;void main(){p=a;gl_Position=vec4(a,0.,1.);}`;
    const fs = `precision highp float;varying vec2 p;
      uniform sampler2D t;uniform vec2 c;uniform vec2 h;uniform vec4 m;uniform vec3 photo;uniform vec3 paper;uniform vec3 edge;uniform vec2 px;uniform float k;uniform float f;
      vec3 look(vec2 q,float kk){
        float r2=dot(q,q);vec2 b=c+q*(1.-kk+kk*r2)*h;
        if(b.x<0.||b.y<0.||b.x>1.||b.y>1.)return paper;
        vec2 d=min(b,1.-b);
        if(d.x<px.x||d.y<px.y)return edge;
        return texture2D(t,b*m.xy+m.zw).rgb*photo;
      }
      void main(){
        vec2 q=vec2(p.x,-p.y);float r=length(q);
        if(r>1.){gl_FragColor=vec4(0.);return;}
        float w=smoothstep(.55,1.,r)*f;
        vec3 col=vec3(look(q,k+w).r,look(q,k).g,look(q,k-w).b);
        float a=1.-smoothstep(.985,1.,r);
        gl_FragColor=vec4(col*a,a);
      }`;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null; };
    const v = sh(gl.VERTEX_SHADER, vs), fr = sh(gl.FRAGMENT_SHADER, fs);
    if (!v || !fr) return null;
    const prog = gl.createProgram();
    gl.attachShader(prog, v); gl.attachShader(prog, fr); gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
    gl.useProgram(prog);
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const aLoc = gl.getAttribLocation(prog, "a");
    gl.enableVertexAttribArray(aLoc);
    gl.vertexAttribPointer(aLoc, 2, gl.FLOAT, false, 0, 0);
    const tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    const u = {};
    for (const n of ["c", "h", "m", "photo", "paper", "edge", "px", "k", "f"]) u[n] = gl.getUniformLocation(prog, n);
    let loaded = null;
    return {
      setImage(img) {
        if (loaded === img) return true;
        try {
          gl.bindTexture(gl.TEXTURE_2D, tex);
          gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
          loaded = img;
          return true;
        } catch { loaded = null; return false; }
      },
      draw(s) {
        gl.viewport(0, 0, cv.width, cv.height);
        gl.uniform2f(u.c, s.cx, s.cy);
        gl.uniform2f(u.h, s.hx, s.hy);
        gl.uniform4f(u.m, s.mx, s.my, s.ox, s.oy);
        gl.uniform3fv(u.photo, s.photo);
        gl.uniform3fv(u.paper, s.paper);
        gl.uniform3fv(u.edge, s.edge);
        gl.uniform2f(u.px, s.px, s.py);
        gl.uniform1f(u.k, BULGE);
        gl.uniform1f(u.f, FRINGE);
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      },
      forget(img) { if (loaded === img) loaded = null; },
    };
  }

  // Plain magnifier (no distortion) for browsers without WebGL.
  function make2D(cv) {
    const ctx = cv.getContext("2d");
    let image = null;
    const css = (rgb) => `rgb(${rgb.map((x) => Math.round(x * 255)).join(",")})`;
    return {
      setImage(img) { image = img; return true; },
      draw(s) {
        const W = cv.width, H = cv.height, mag = W / 2 / (s.hx * s.bw); // canvas px per box px
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.fillStyle = css(s.paper);
        ctx.fillRect(0, 0, W, H);
        ctx.setTransform(mag, 0, 0, mag, W / 2 - s.cx * s.bw * mag, H / 2 - s.cy * s.bh * mag);
        ctx.fillStyle = css(s.photo);
        ctx.fillRect(0, 0, s.bw, s.bh);
        ctx.save();
        ctx.beginPath(); ctx.rect(0, 0, s.bw, s.bh); ctx.clip();
        ctx.globalCompositeOperation = "multiply";
        ctx.drawImage(image, -s.ox / s.mx * s.bw, -s.oy / s.my * s.bh, s.bw / s.mx, s.bh / s.my);
        ctx.restore();
        ctx.strokeStyle = css(s.edge); ctx.lineWidth = 1;
        ctx.strokeRect(0.5, 0.5, s.bw - 1, s.bh - 1);
      },
      forget() {},
    };
  }

  // ---------- Colours ----------
  const probe = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  function rgb(color, fallback) {
    if (!probe || !color) return fallback;
    probe.clearRect(0, 0, 1, 1);
    probe.fillStyle = "#000"; probe.fillStyle = color;
    probe.fillRect(0, 0, 1, 1);
    const d = probe.getImageData(0, 0, 1, 1).data;
    return d[3] ? [d[0] / 255, d[1] / 255, d[2] / 255] : fallback;
  }
  let paper = [0.953, 0.949, 0.925];

  // ---------- State ----------
  function usable(photo) {
    if (!photo) return null;
    const img = photo.querySelector(":scope > img");
    if (!img || !img.complete || !img.naturalWidth) return null;
    if (!photo.getClientRects().length) return null; // hidden (gallery mode, filtered out)
    return img;
  }

  function activate(photo, img) {
    if (active && active.photo === photo) return;
    if (active) active.photo.classList.remove("dx-loupe-on");
    if (!renderer.setImage(img)) { active = null; hide(); return; }
    const card = photo.closest(".strain-card");
    const code = photo.querySelector(".card-code")?.textContent.trim() || "";
    const name = (card?.dataset.name || "").toUpperCase();
    rimText.textContent = ["Dada Exotics", "10× Measuring Loupe", [code, name].filter(Boolean).join(" · "), "The Permanent Collection", "Strain Archive", ""].join("  /  ");
    const cs = getComputedStyle(photo);
    active = {
      photo, img,
      photoRGB: rgb(cs.backgroundColor, [0.91, 0.918, 0.918]),
      edgeRGB: rgb(cs.borderTopColor, [0.878, 0.886, 0.851]),
    };
    photo.classList.add("dx-loupe-on");
    if (!visible) snapNext = true;
    show();
  }

  function deactivate() {
    if (active) active.photo.classList.remove("dx-loupe-on");
    active = null;
    hide();
  }

  function show() {
    if (visible) return;
    visible = true;
    lens.classList.add("is-on");
  }
  function hide() {
    if (!visible) return;
    visible = false;
    lens.classList.remove("is-on");
  }

  function measure() {
    const r = active.img.getBoundingClientRect();
    return r.width && r.height ? r : null;
  }

  function sizeLens(r) {
    const d = Math.round(Math.max(190, Math.min(330, r.width * 1.02)));
    if (d === size) return;
    size = d;
    lens.style.width = lens.style.height = d + "px";
    const g = Math.round(d * GLASS);
    const dpr = Math.min(MAX_DPR, window.devicePixelRatio || 1);
    canvas.width = canvas.height = Math.round(g * dpr);
  }

  // Where is the pointer? Called on move, scroll and resize.
  function track() {
    const el = document.elementFromPoint(mouseX, mouseY);
    const photo = el && el.closest ? el.closest(SELECTOR) : null;
    const img = usable(photo);
    if (!img) { if (active) deactivate(); return; }
    activate(photo, img);
    schedule();
  }

  function schedule() {
    if (!raf) raf = requestAnimationFrame(frame);
  }

  function frame(t) {
    raf = 0;
    const dt = lastT ? Math.min(64, t - lastT) : 16;
    lastT = t;
    if (!active) { lastT = 0; return; }
    if (!active.photo.isConnected || !usable(active.photo)) { deactivate(); lastT = 0; return; }
    const r = measure();
    if (!r) { deactivate(); return; }
    sizeLens(r);

    // Keep the lens centre on the photo even if the pointer sits on its border.
    const tx = Math.min(r.right, Math.max(r.left, mouseX));
    const ty = Math.min(r.bottom, Math.max(r.top, mouseY));
    if (snapNext || motionQuery.matches) { posX = tx; posY = ty; snapNext = false; }
    else {
      const a = 1 - Math.exp(-dt / 55);
      posX += (tx - posX) * a; posY += (ty - posY) * a;
      if (Math.abs(tx - posX) < 0.05 && Math.abs(ty - posY) < 0.05) { posX = tx; posY = ty; }
    }
    lens.style.transform = `translate3d(${(posX - size / 2).toFixed(2)}px,${(posY - size / 2).toFixed(2)}px,0)`;

    // Map lens → photo box → image (object-fit: cover, centred).
    const img = active.img;
    const glassR = (size * GLASS) / 2;
    const bw = r.width, bh = r.height, nw = img.naturalWidth, nh = img.naturalHeight;
    const sc = Math.max(bw / nw, bh / nh), dw = nw * sc, dh = nh * sc;
    const dpr = canvas.width / (glassR * 2);
    renderer.draw({
      cx: (posX - r.left) / bw, cy: (posY - r.top) / bh,
      hx: glassR / MAG / bw, hy: glassR / MAG / bh,
      mx: bw / dw, my: bh / dh, ox: (dw - bw) / 2 / dw, oy: (dh - bh) / 2 / dh,
      photo: active.photoRGB, paper, edge: active.edgeRGB,
      px: 1 / bw, py: 1 / bh, bw, bh, dpr,
    });

    if (posX !== tx || posY !== ty) schedule();
    else lastT = 0;
  }

  // ---------- Events ----------
  function onMove(e) {
    if (e.pointerType === "touch") { if (active) deactivate(); return; }
    mouseX = e.clientX; mouseY = e.clientY;
    const photo = e.target && e.target.closest ? e.target.closest(SELECTOR) : null;
    if (!photo) { if (active) deactivate(); return; }
    const img = usable(photo);
    if (!img) { if (active) deactivate(); return; }
    activate(photo, img);
    schedule();
  }
  function onScrollOrResize() {
    if (!active && !visible) {
      // the page may have scrolled a photo under a resting cursor
      if (mouseX || mouseY) track();
      return;
    }
    track();
  }
  const onLeave = (e) => { if (!e.relatedTarget) deactivate(); };
  const onHidden = () => { if (document.hidden) deactivate(); };

  function enable() {
    if (enabled) return;
    enabled = true;
    if (!lens) build();
    paper = rgb(getComputedStyle(document.documentElement).getPropertyValue("--paper").trim(), paper);
    document.addEventListener("pointermove", onMove, { passive: true });
    document.addEventListener("pointerdown", onMove, { passive: true });
    window.addEventListener("scroll", onScrollOrResize, { passive: true });
    window.addEventListener("resize", onScrollOrResize, { passive: true });
    document.documentElement.addEventListener("mouseleave", deactivate);
    document.addEventListener("mouseout", onLeave);
    window.addEventListener("blur", deactivate);
    document.addEventListener("visibilitychange", onHidden);
  }
  function disable() {
    if (!enabled) return;
    enabled = false;
    deactivate();
    document.removeEventListener("pointermove", onMove);
    document.removeEventListener("pointerdown", onMove);
    window.removeEventListener("scroll", onScrollOrResize);
    window.removeEventListener("resize", onScrollOrResize);
    document.documentElement.removeEventListener("mouseleave", deactivate);
    document.removeEventListener("mouseout", onLeave);
    window.removeEventListener("blur", deactivate);
    document.removeEventListener("visibilitychange", onHidden);
  }

  const sync = () => (hoverQuery.matches ? enable() : disable());
  hoverQuery.addEventListener?.("change", sync);
  sync();
})();
