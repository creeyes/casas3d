(() => {
  "use strict";

  // ---------------------------------------------------------------------------
  // 1. Lenis Smooth Scroll
  // ---------------------------------------------------------------------------
  let lenis = null;
  if (typeof window.Lenis === "function") {
    lenis = new window.Lenis({
      lerp: 0.09,
      wheelMultiplier: 1,
    });
  }

  document.querySelectorAll('a[href^="#"]').forEach((link) => {
    link.addEventListener("click", (e) => {
      const href = link.getAttribute("href");
      if (!href || href === "#") return;
      const target = document.querySelector(href);
      if (!target) return;
      e.preventDefault();
      if (lenis) {
        lenis.scrollTo(target, { duration: 1.4 });
      } else {
        target.scrollIntoView({ behavior: "smooth" });
      }
    });
  });

  // ---------------------------------------------------------------------------
  // 2. Photo Gallery Carousel
  // ---------------------------------------------------------------------------
  const carTrack = document.getElementById("carTrack");
  const carPrev = document.getElementById("carPrev");
  const carNext = document.getElementById("carNext");
  const carDots = document.getElementById("carDots");

  if (carTrack && carPrev && carNext && carDots) {
    const slides = Array.from(carTrack.children);
    let carIndex = 0;

    const dots = slides.map((_, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "car-dot" + (idx === 0 ? " is-active" : "");
      btn.setAttribute("role", "tab");
      btn.setAttribute("aria-label", `Ir a la imagen ${idx + 1}`);
      btn.addEventListener("click", () => goToSlide(idx));
      carDots.appendChild(btn);
      return btn;
    });

    function goToSlide(idx) {
      carIndex = (idx + slides.length) % slides.length;
      carTrack.style.transform = `translateX(-${carIndex * 100}%)`;
      dots.forEach((d, i) => {
        d.classList.toggle("is-active", i === carIndex);
        d.setAttribute("aria-selected", i === carIndex ? "true" : "false");
      });
    }

    carPrev.addEventListener("click", () => goToSlide(carIndex - 1));
    carNext.addEventListener("click", () => goToSlide(carIndex + 1));

    // Touch swipe support
    let touchStartX = 0;
    let touchDeltaX = 0;
    carTrack.addEventListener(
      "touchstart",
      (e) => {
        touchStartX = e.touches[0].clientX;
        touchDeltaX = 0;
      },
      { passive: true }
    );
    carTrack.addEventListener(
      "touchmove",
      (e) => {
        touchDeltaX = e.touches[0].clientX - touchStartX;
      },
      { passive: true }
    );
    carTrack.addEventListener("touchend", () => {
      if (Math.abs(touchDeltaX) > 45) {
        goToSlide(touchDeltaX < 0 ? carIndex + 1 : carIndex - 1);
      }
    });
  }

  // ---------------------------------------------------------------------------
  // 3. Scroll-Scrubbed Canvas Walkthrough Engine
  // ---------------------------------------------------------------------------
  const FOLLOW = 22;
  const MAX_FETCHES = 3;
  const MAX_DECODES = 3;

  // Use the available portrait frame tier ("p") across all viewports
  // with object-fit: cover cropping so every screen renders crisp frames.
  let currentTier = "p";
  const HI_CACHE = () => 18;
  const LO_CACHE = 24;
  const AHEAD = () => 160;

  let activeFetches = 0;
  let manifestData = null;
  let chosenFmt = "webp";
  let mimeType = "image/webp";

  // Detect AVIF decoding support via tiny 1x1 AVIF blob
  async function detectFormat() {
    // 1x1 transparent AVIF
    const avifBase64 =
      "AAAAIGZ0eXBhdmlmAAAAAGF2aWZtaWYxbWlhZk1BMUIAAADybWV0YQAAAAAAAAAoaGRscgAAAAAAAAAAcGljdAAAAAAAAAAAAAAAAGxpYmF2aWYAAAAADnBpdG0AAAAAAAABAAAAImlsb2MAAAAAREAAAQABAAAAAAEOAAEAAAAAAAAAIwAAACNpaW5mAAAAAAABAAAAFWluZmUCAAAAAAEAAGF2MDEAAAAAamlwcnAAAABLaXBjbwAAABNjb2xybmNseAABAA0ABoAAAAAMYXYxQ4EgAgAAAAAUaXNwZQAAAAAAAAABAAAAAQAAABBwaXhpAAAAAAMICAgAAAAXaXBtYQAAAAAAAAABAAEEAQKDBAAAACttZGF0EgAKCBgANogQEAwgMg8f8D///8WfhwB8+ErK42A=";
    try {
      const bin = atob(avifBase64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const blob = new Blob([bytes], { type: "image/avif" });
      if (typeof createImageBitmap === "function") {
        const bmp = await createImageBitmap(blob);
        bmp.close();
        return { fmt: "avif", mime: "image/avif" };
      }
    } catch (_) {
      // Fall back to webp
    }
    return { fmt: "webp", mime: "image/webp" };
  }

  function decodeBlob(blob) {
    if (typeof createImageBitmap === "function") {
      return createImageBitmap(blob).catch(() => decodeWithImage(blob));
    }
    return decodeWithImage(blob);
  }

  function decodeWithImage(blob) {
    return new Promise((resolve, reject) => {
      const url = URL.createObjectURL(blob);
      const img = new Image();
      img.onload = () => {
        URL.revokeObjectURL(url);
        resolve(img);
      };
      img.onerror = (err) => {
        URL.revokeObjectURL(url);
        reject(err);
      };
      img.src = url;
    });
  }

  function closeFrame(img) {
    if (img && typeof img.close === "function") {
      try {
        img.close();
      } catch (_) {}
    }
  }

  // Build lookup table for a pack ({ file, idx, len })
  function createPackState(packDef) {
    const offsets = new Uint32Array(packDef.len.length);
    let pos = 0;
    const frameToLocal = new Map();
    for (let i = 0; i < packDef.len.length; i++) {
      offsets[i] = pos;
      pos += packDef.len[i];
      frameToLocal.set(packDef.idx[i], i);
    }
    return {
      file: packDef.file,
      idx: packDef.idx,
      len: packDef.len,
      offsets,
      frameToLocal,
      minFrame: packDef.idx[0],
      maxFrame: packDef.idx[packDef.idx.length - 1],
      buffer: null,
      loading: false,
      loaded: false,
      failed: false,
    };
  }

  // Setup section state
  const sectionEls = [
    { id: "s1", el: document.getElementById("scrub1"), canvas: document.getElementById("canvas1") },
    { id: "s2", el: document.getElementById("scrub2"), canvas: document.getElementById("canvas2") },
    { id: "s3", el: document.getElementById("scrub3"), canvas: document.getElementById("canvas3") },
  ];

  const overlaysBySection = { s1: [], s2: [], s3: [] };
  document.querySelectorAll(".overlay[data-video]").forEach((el) => {
    const secId = el.dataset.video;
    if (overlaysBySection[secId]) {
      overlaysBySection[secId].push({
        el,
        from: parseFloat(el.dataset.from || "0"),
        to: parseFloat(el.dataset.to || "1"),
        isHero: el.classList.contains("hero-overlay"),
      });
    }
  });

  const sections = sectionEls.map(({ id, el, canvas }) => ({
    id,
    el,
    canvas,
    ctx: canvas.getContext("2d", { alpha: false }),
    overlays: overlaysBySection[id] || [],
    n: 1,
    w: 1280,
    h: 958,
    lo: null,
    hi: [],
    loCache: new Map(),
    hiCache: new Map(),
    decoding: new Set(),
    activeDecodes: 0,
    progress: 0,
    target: 0,
    current: 0,
    lastDrawnKey: null,
    ready: false,
  }));

  function initSectionsForTier(tier) {
    currentTier = tier;
    const tierData = manifestData[chosenFmt][tier];
    for (const sec of sections) {
      // Clear previous caches
      for (const img of sec.loCache.values()) closeFrame(img);
      for (const img of sec.hiCache.values()) closeFrame(img);
      sec.loCache.clear();
      sec.hiCache.clear();
      sec.decoding.clear();
      sec.lastDrawnKey = null;

      const sd = tierData[sec.id];
      sec.n = sd.n;
      sec.w = sd.w;
      sec.h = sd.h;
      sec.lo = createPackState(sd.lo);
      sec.hi = sd.hi.map(createPackState);
    }
  }

  function fetchPack(pack) {
    if (!pack || pack.loaded || pack.loading || pack.failed) return;
    if (activeFetches >= MAX_FETCHES) return;
    pack.loading = true;
    activeFetches++;
    fetch(pack.file)
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.arrayBuffer();
      })
      .then((buf) => {
        pack.buffer = buf;
        pack.loaded = true;
      })
      .catch(() => {
        pack.failed = true;
      })
      .finally(() => {
        pack.loading = false;
        activeFetches--;
      });
  }

  function findHiPack(sec, frameIdx) {
    for (const pack of sec.hi) {
      if (frameIdx >= pack.minFrame && frameIdx <= pack.maxFrame) {
        return pack;
      }
    }
    return null;
  }

  function findNearestLoFrame(pack, targetFrame) {
    if (!pack || !pack.idx.length) return -1;
    // Binary search nearest frame in pack.idx
    const arr = pack.idx;
    let lo = 0;
    let hi = arr.length - 1;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (arr[mid] < targetFrame) lo = mid + 1;
      else hi = mid;
    }
    if (lo > 0 && Math.abs(arr[lo - 1] - targetFrame) < Math.abs(arr[lo] - targetFrame)) {
      return arr[lo - 1];
    }
    return arr[lo];
  }

  function evictCache(cache, maxSize, currentFrame) {
    while (cache.size > maxSize) {
      let worstKey = null;
      let worstDist = -1;
      for (const k of cache.keys()) {
        const dist = Math.abs(k - currentFrame);
        if (dist > worstDist) {
          worstDist = dist;
          worstKey = k;
        }
      }
      if (worstKey === null) break;
      closeFrame(cache.get(worstKey));
      cache.delete(worstKey);
    }
  }

  function requestDecode(sec, pack, frameIdx, isHi) {
    if (!pack || !pack.loaded || !pack.buffer) return;
    const cache = isHi ? sec.hiCache : sec.loCache;
    if (cache.has(frameIdx)) return;
    const key = (isHi ? "h:" : "l:") + frameIdx;
    if (sec.decoding.has(key)) return;
    if (sec.activeDecodes >= MAX_DECODES) return;

    const localIdx = pack.frameToLocal.get(frameIdx);
    if (localIdx === undefined) return;

    const start = pack.offsets[localIdx];
    const len = pack.len[localIdx];
    const blob = new Blob([pack.buffer.slice(start, start + len)], { type: mimeType });

    sec.decoding.add(key);
    sec.activeDecodes++;

    decodeBlob(blob)
      .then((img) => {
        cache.set(frameIdx, img);
        evictCache(cache, isHi ? HI_CACHE() : LO_CACHE, sec.current);
      })
      .catch(() => {})
      .finally(() => {
        sec.decoding.delete(key);
        sec.activeDecodes--;
      });
  }

  function drawCover(sec, img, drawKey) {
    if (sec.lastDrawnKey === drawKey) return;
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    if (!vw || !vh) return;

    const iw = img.naturalWidth || img.width;
    const ih = img.naturalHeight || img.height;
    if (!iw || !ih) return;

    const viewRatio = vw / vh;
    const imgRatio = iw / ih;

    let sx = 0;
    let sy = 0;
    let sw = iw;
    let sh = ih;

    if (imgRatio > viewRatio) {
      sw = Math.round(ih * viewRatio);
      sx = Math.round((iw - sw) * 0.5);
    } else {
      sh = Math.round(iw / viewRatio);
      sy = Math.round((ih - sh) * 0.5);
    }

    // Size canvas to cropped high-res dimensions
    const targetW = Math.max(1, sw);
    const targetH = Math.max(1, sh);
    if (sec.canvas.width !== targetW || sec.canvas.height !== targetH) {
      sec.canvas.width = targetW;
      sec.canvas.height = targetH;
    }

    sec.ctx.drawImage(img, sx, sy, sw, sh, 0, 0, targetW, targetH);
    sec.lastDrawnKey = drawKey;

    if (!sec.ready) {
      sec.ready = true;
      sec.canvas.classList.add("is-ready");
    }
  }

  function pickBestCachedFrame(sec, desiredFrame) {
    // 1. Exact hi-res frame
    if (sec.hiCache.has(desiredFrame)) {
      return { img: sec.hiCache.get(desiredFrame), key: `h:${desiredFrame}` };
    }
    // 2. Nearest lo-res frame
    const loFrame = findNearestLoFrame(sec.lo, desiredFrame);
    if (loFrame !== -1 && sec.loCache.has(loFrame)) {
      return { img: sec.loCache.get(loFrame), key: `l:${loFrame}` };
    }
    // 3. Closest available cached frame in hi or lo
    let bestImg = null;
    let bestKey = null;
    let bestDist = Infinity;
    for (const [k, img] of sec.hiCache.entries()) {
      const d = Math.abs(k - desiredFrame);
      if (d < bestDist) {
        bestDist = d;
        bestImg = img;
        bestKey = `h:${k}`;
      }
    }
    for (const [k, img] of sec.loCache.entries()) {
      const d = Math.abs(k - desiredFrame) + 0.5;
      if (d < bestDist) {
        bestDist = d;
        bestImg = img;
        bestKey = `l:${k}`;
      }
    }
    return bestImg ? { img: bestImg, key: bestKey } : null;
  }

  function updateSectionOverlays(sec, progress) {
    for (const ov of sec.overlays) {
      const { el, from, to, isHero } = ov;
      const fadeZone = Math.min(0.06, (to - from) * 0.25);
      let opacity = 0;

      if (isHero && from <= 0) {
        if (progress <= to - fadeZone) {
          opacity = 1;
        } else if (progress < to) {
          opacity = Math.max(0, (to - progress) / fadeZone);
        } else {
          opacity = 0;
        }
      } else if (progress >= from && progress <= to) {
        if (progress < from + fadeZone) {
          opacity = (progress - from) / fadeZone;
        } else if (progress > to - fadeZone) {
          opacity = (to - progress) / fadeZone;
        } else {
          opacity = 1;
        }
      }

      opacity = Math.max(0, Math.min(1, opacity));
      const dy = (1 - opacity) * 24;
      el.style.opacity = opacity.toFixed(3);
      el.style.setProperty("--dy", `${dy.toFixed(1)}px`);
    }
  }

  function scheduleFetches() {
    const ahead = AHEAD();
    // 1. Always ensure lo packs are loaded in order s1 -> s2 -> s3
    for (const sec of sections) {
      if (sec.lo && !sec.lo.loaded && !sec.lo.loading && !sec.lo.failed) {
        fetchPack(sec.lo);
      }
    }
    // 2. Fetch hi packs around active/nearby sections
    for (const sec of sections) {
      const rect = sec.el.getBoundingClientRect();
      const nearViewport = rect.bottom > -window.innerHeight && rect.top < window.innerHeight * 2;
      if (!nearViewport) continue;

      const cur = Math.round(sec.target);
      // Prioritize chunks closest to current target frame within AHEAD window
      const candidates = sec.hi
        .filter((p) => !p.loaded && !p.loading && !p.failed)
        .map((p) => {
          const dist =
            cur < p.minFrame ? p.minFrame - cur : cur > p.maxFrame ? cur - p.maxFrame : 0;
          return { p, dist };
        })
        .filter((x) => x.dist <= ahead)
        .sort((a, b) => a.dist - b.dist);

      for (const { p } of candidates) {
        if (activeFetches >= MAX_FETCHES) break;
        fetchPack(p);
      }
    }
  }

  function updateAll(dt) {
    const vh = window.innerHeight;
    const alpha = 1 - Math.exp(-dt * FOLLOW);

    if (manifestData) {
      scheduleFetches();
    }

    for (const sec of sections) {
      const rect = sec.el.getBoundingClientRect();
      const scrollable = Math.max(1, sec.el.offsetHeight - vh);
      const rawProgress = Math.max(0, Math.min(1, -rect.top / scrollable));
      sec.progress = rawProgress;
      sec.target = rawProgress * (sec.n - 1);

      if (Math.abs(sec.target - sec.current) < 0.001) {
        sec.current = sec.target;
      } else {
        sec.current += (sec.target - sec.current) * alpha;
      }

      const smoothedProgress = sec.n > 1 ? sec.current / (sec.n - 1) : 0;
      updateSectionOverlays(sec, smoothedProgress);

      if (!manifestData || !sec.lo) continue;

      const visible = rect.bottom > -vh * 0.5 && rect.top < vh * 1.5;
      if (!visible && sec.ready) continue;

      const desired = Math.max(0, Math.min(sec.n - 1, Math.round(sec.current)));

      // Request decode of exact hi frame and nearby frames
      const hiPack = findHiPack(sec, desired);
      if (hiPack && hiPack.loaded) {
        requestDecode(sec, hiPack, desired, true);
        // Pre-decode adjacent frames for silky scrubbing
        if (desired + 1 < sec.n) {
          const nextPack = findHiPack(sec, desired + 1);
          if (nextPack && nextPack.loaded) requestDecode(sec, nextPack, desired + 1, true);
        }
        if (desired - 1 >= 0) {
          const prevPack = findHiPack(sec, desired - 1);
          if (prevPack && prevPack.loaded) requestDecode(sec, prevPack, desired - 1, true);
        }
      }

      // Request decode of nearest lo frame as fast fallback
      if (sec.lo.loaded) {
        const loFrame = findNearestLoFrame(sec.lo, desired);
        if (loFrame !== -1) requestDecode(sec, sec.lo, loFrame, false);
      }

      const best = pickBestCachedFrame(sec, desired);
      if (best) {
        drawCover(sec, best.img, best.key);
      }
    }
  }

  // Handle resize: re-crop cover-fit canvas
  let resizeTimer = null;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      if (!manifestData) return;
      for (const sec of sections) {
        sec.lastDrawnKey = null;
      }
    }, 150);
  });

  // Paint poster immediately on canvas1 for instant first frame
  const posterImg = new Image();
  posterImg.onload = () => {
    if (!sections[0].ready) {
      drawCover(sections[0], posterImg, "poster");
    }
  };
  posterImg.src = "frames/v4/p/poster.webp";

  // Main RAF loop
  let lastTime = performance.now();
  function raf(now) {
    const dt = Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
    lastTime = now;
    if (lenis) lenis.raf(now);
    updateAll(dt);
    requestAnimationFrame(raf);
  }
  requestAnimationFrame(raf);

  // Boot: detect format & fetch manifest
  (async () => {
    const detected = await detectFormat();
    chosenFmt = detected.fmt;
    mimeType = detected.mime;
    try {
      const resp = await fetch("frames/v4/manifest.json");
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      manifestData = await resp.json();
      initSectionsForTier("p");
      // Kick off immediate first paint for Section 1
      fetchPack(sections[0].lo);
      if (sections[0].hi[0]) fetchPack(sections[0].hi[0]);
    } catch (err) {
      console.error("Error cargando manifest de frames:", err);
    }
  })();
})();
