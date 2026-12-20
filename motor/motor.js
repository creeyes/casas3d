/* =====================================================================
   MOTOR · motor.js
   Lee window.CASA (lo escribe construir.py) y da vida a la página:
   vídeo controlado por scroll, textos, galería, visor de planos, mapa,
   idiomas y formulario. No hace falta tocarlo para cada casa.
   ===================================================================== */
(() => {
  const C = window.CASA || {};
  const movil = Math.min(screen.width, innerWidth) < 760;

  /* ------------------------------------------------------------------
     1. Tramos de vídeo: secuencias de fotogramas que siguen al scroll
     ------------------------------------------------------------------ */
  const cargador = document.getElementById('cargador');
  const barra = cargador && cargador.querySelector('.barra i');
  let listo = !cargador;
  const quitarCargador = () => { if (!listo) { listo = true; cargador.classList.add('fuera'); } };
  setTimeout(quitarCargador, 9000);

  const ruta = (id, i, set) => `frames/${id}/${set}_${String(i + 1).padStart(3, '0')}.jpg`;

  const tramos = [...document.querySelectorAll('.scrub')].map((sec, n) => {
    const id = sec.dataset.tramo, info = (C.tramos || {})[id] || { n: 0, movil: false };
    sec.style.height = (sec.dataset.alto || 450) + 'vh';
    const cv = sec.querySelector('canvas');
    return {
      sec, cv, ctx: cv.getContext('2d'), id, n: info.n, set: movil && info.movil ? 'm' : 'd',
      imgs: new Array(info.n), pedidos: false, cargados: 0, primero: n === 0,
      caps: [...sec.querySelectorAll('.cap')], portada: sec.querySelector('.portada'), pista: sec.querySelector('.pista'),
      barra: sec.querySelector('.progreso i'), veloI: sec.querySelector('.velo.lado:not(.r)'), veloD: sec.querySelector('.velo.lado.r'),
      cur: -1, visto: '', ultP: -1,
    };
  });

  function pedir(t) {
    if (t.pedidos || !t.n) return; t.pedidos = true;
    // orden: fotogramas repartidos primero (32, 16, 8…) para poder navegar enseguida
    const orden = [], visto = new Set();
    for (let paso = 32; paso >= 1; paso >>= 1)
      for (let i = 0; i < t.n; i += paso) if (!visto.has(i)) { visto.add(i); orden.push(i); }
    const necesarios = Math.ceil(t.n * 0.35);
    orden.forEach(i => {
      const im = new Image(); im.decoding = 'async'; im.src = ruta(t.id, i, t.set);
      im.onload = im.onerror = () => {
        im.ok = im.naturalWidth > 0; t.imgs[i] = im; t.cargados++; sucio = true;
        if (t.primero && !listo) {
          if (barra) barra.style.width = Math.min(100, t.cargados / necesarios * 100) + '%';
          if (t.cargados >= necesarios) quitarCargador();
        }
      };
    });
  }
  // el primer tramo se pide ya; el resto cuando se acercan
  if (tramos[0]) pedir(tramos[0]); else quitarCargador();
  const ioT = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { const t = tramos.find(x => x.sec === e.target); if (t) pedir(t); }
  }), { rootMargin: '150% 0px' });
  tramos.forEach(t => ioT.observe(t.sec));

  const cercano = (t, i) => {
    for (let d = 0; d < t.n; d++) {
      if (t.imgs[i - d] && t.imgs[i - d].ok) return t.imgs[i - d];
      if (t.imgs[i + d] && t.imgs[i + d].ok) return t.imgs[i + d];
    }
    return null;
  };

  const zoomVideo = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--zoom-video')) || 0;
  function medir() {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    tramos.forEach(t => { t.cv.width = Math.round(t.cv.clientWidth * dpr); t.cv.height = Math.round(t.cv.clientHeight * dpr); t.visto = ''; });
    sucio = true;
  }
  function pintar(t, f, p) {
    const im = cercano(t, Math.round(f)); if (!im) return;
    const W = t.cv.width, H = t.cv.height, z = 1 + p * zoomVideo;
    const s = Math.max(W / im.naturalWidth, H / im.naturalHeight) * z, w = im.naturalWidth * s, h = im.naturalHeight * s;
    t.ctx.drawImage(im, (W - w) / 2, (H - h) / 2, w, h);
  }

  let sucio = true;
  function bucle() {
    for (const t of tramos) {
      const r = t.sec.getBoundingClientRect();
      if (r.bottom < -50 || r.top > innerHeight + 50) continue;
      const p = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight)));
      const obj = (t.n - 1) * p;
      if (t.cur < 0) t.cur = obj;
      t.cur += (obj - t.cur) * 0.14;                 // suavizado
      if (Math.abs(obj - t.cur) < 0.01) t.cur = obj;
      const clave = Math.round(t.cur) + ':' + p.toFixed(3);
      if (clave !== t.visto || sucio) { pintar(t, t.cur, p); t.visto = clave; }

      if (p !== t.ultP) {
        t.ultP = p;
        if (t.portada) t.portada.style.opacity = Math.max(0, 1 - p / (+t.portada.dataset.hasta || 0.12));
        if (t.pista) t.pista.style.opacity = Math.max(0, 1 - p / 0.06);
        let lado = null;
        t.caps.forEach(c => {
          const on = p >= +c.dataset.desde && p < +c.dataset.hasta;
          c.classList.toggle('on', on); if (on) lado = c.classList.contains('der') ? 'd' : 'i';
        });
        if (t.veloI) t.veloI.style.opacity = lado === 'i' ? 1 : 0;
        if (t.veloD) t.veloD.style.opacity = lado === 'd' ? 1 : 0;
        if (t.barra) t.barra.style.height = p * 100 + '%';
      }
    }
    sucio = false;
    requestAnimationFrame(bucle);
  }
  addEventListener('resize', medir);
  medir(); requestAnimationFrame(bucle);

  /* ------------------------------------------------------------------
     2. Navegación, apariciones y parallax
     ------------------------------------------------------------------ */
  const nav = document.getElementById('nav');
  addEventListener('scroll', () => nav && nav.classList.toggle('solido', scrollY > innerHeight * 0.6), { passive: true });

  const ioR = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); ioR.unobserve(e.target); } }), { threshold: 0.15 });
  document.querySelectorAll('.rv').forEach((el, i) => { el.style.transitionDelay = (i % 4) * 0.08 + 's'; ioR.observe(el); });

  const par = [...document.querySelectorAll('[data-par]')];
  addEventListener('scroll', () => par.forEach(im => {
    const r = im.parentElement.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) return;
    im.style.transform = `translateY(${(r.top + r.height / 2 - innerHeight / 2) / innerHeight * -6}%)`;
  }), { passive: true });

  /* ------------------------------------------------------------------
     3. Galería
     ------------------------------------------------------------------ */
  document.querySelectorAll('.slider').forEach(sl => {
    const diapos = [...sl.querySelectorAll('.diapo')], puntos = sl.querySelector('.puntos');
    let cur = 0, reloj;
    const ver = i => {
      cur = (i + diapos.length) % diapos.length;
      diapos.forEach((d, k) => d.classList.toggle('on', k === cur));
      [...puntos.children].forEach((d, k) => d.classList.toggle('on', k === cur));
      clearInterval(reloj); reloj = setInterval(() => ver(cur + 1), 6000);
    };
    diapos.forEach((_, i) => { const b = document.createElement('button'); b.setAttribute('aria-label', String(i + 1)); b.onclick = () => ver(i); puntos.append(b); });
    sl.querySelector('.ant').onclick = () => ver(cur - 1);
    sl.querySelector('.sig').onclick = () => ver(cur + 1);
    let x0 = null;
    sl.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
    sl.addEventListener('touchend', e => { if (x0 == null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) ver(cur + (dx < 0 ? 1 : -1)); x0 = null; });
    ver(0);
  });

  /* ------------------------------------------------------------------
     4. Visor de planos
     ------------------------------------------------------------------ */
  const visor = document.getElementById('visor');
  if (visor) {
    document.querySelectorAll('[data-visor]').forEach(el => el.onclick = () => { visor.querySelector('img').src = el.dataset.visor; visor.classList.add('on'); });
    visor.onclick = () => visor.classList.remove('on');
    addEventListener('keydown', e => { if (e.key === 'Escape') visor.classList.remove('on'); });
  }

  /* ------------------------------------------------------------------
     5. Mapa (Leaflet + OpenStreetMap, se carga solo al acercarse)
     ------------------------------------------------------------------ */
  const cajaMapa = document.getElementById('mapa');
  if (cajaMapa && C.mapa) {
    const ioM = new IntersectionObserver(es => { if (es[0].isIntersecting) { ioM.disconnect(); cargarMapa(); } }, { rootMargin: '100% 0px' });
    ioM.observe(cajaMapa);
  }
  function cargarMapa() {
    const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'; document.head.append(css);
    const js = document.createElement('script'); js.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';
    js.onload = () => {
      const M = C.mapa, L = window.L;
      const map = L.map(cajaMapa, { scrollWheelZoom: false, zoomControl: true, attributionControl: true }).setView(M.centro, M.zoom || 12);
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 18, attribution: '© OpenStreetMap' }).addTo(map);
      if (M.exacto) L.marker(M.centro, { icon: L.divIcon({ className: '', html: '<div class="pin-casa"></div>', iconSize: [18, 18] }) }).addTo(map);
      else L.circle(M.centro, { radius: M.radio || 500, color: getComputedStyle(document.documentElement).getPropertyValue('--acento').trim(), weight: 1.5, fillOpacity: .18 }).addTo(map);
      const capas = (M.puntos || []).map(p => L.marker([p.lat, p.lon], { icon: L.divIcon({ className: '', html: '<div class="pin-punto"></div>', iconSize: [10, 10] }) })
        .bindTooltip(p.nombre, { className: 'etq', direction: 'top', offset: [0, -6] }).addTo(map));
      document.querySelectorAll('.dist li[data-i]').forEach(li => li.onclick = () => { const m = capas[+li.dataset.i]; map.flyTo(m.getLatLng(), 14); m.openTooltip(); });
      // encuadre: solo los puntos cercanos (los lejanos, como el aeropuerto, quedan en la lista)
      const cerca = capas.filter(c => map.distance(c.getLatLng(), M.centro) < (M.encuadre_km || 20) * 1000);
      if (cerca.length) map.fitBounds(L.featureGroup(cerca).getBounds().extend(M.centro).pad(0.2));
    };
    document.head.append(js);
  }

  /* ------------------------------------------------------------------
     6. Idiomas
     ------------------------------------------------------------------ */
  const I = C.i18n || {}, base = {};
  document.querySelectorAll('[data-t]').forEach(el => { base[el.dataset.t] = el.innerHTML; });
  document.querySelectorAll('[data-tp]').forEach(el => { base['p:' + el.dataset.tp] = el.placeholder; });
  function idioma(l) {
    const d = l === C.idioma ? null : I[l];
    document.querySelectorAll('[data-t]').forEach(el => { el.innerHTML = (d && d[el.dataset.t]) || base[el.dataset.t]; });
    document.querySelectorAll('[data-tp]').forEach(el => { el.placeholder = (d && d['p:' + el.dataset.tp]) || base['p:' + el.dataset.tp]; });
    document.documentElement.lang = l;
    document.querySelectorAll('.idiomas button').forEach(b => b.classList.toggle('on', b.dataset.l === l));
    try { localStorage.setItem('idioma', l); } catch (e) {}
  }
  document.querySelectorAll('.idiomas button').forEach(b => b.onclick = () => idioma(b.dataset.l));
  try { const g = localStorage.getItem('idioma'); if (g && (C.idiomas || []).includes(g) && g !== C.idioma) idioma(g); } catch (e) {}

  /* ------------------------------------------------------------------
     7. Formulario: demo, Formspree o webhook (n8n, Make…)
     ------------------------------------------------------------------ */
  const form = document.getElementById('form');
  if (form) form.addEventListener('submit', async e => {
    e.preventDefault();
    const F = C.formulario || { tipo: 'demo' }, datos = new FormData(form);
    if (datos.get('web')) return;                                  // trampa para bots
    datos.delete('web'); datos.append('casa', C.slug || ''); datos.append('pagina', location.href); datos.append('idioma', document.documentElement.lang);
    const btn = form.querySelector('button'); btn.disabled = true;
    try {
      if (F.tipo === 'formspree') {
        const r = await fetch(F.url, { method: 'POST', body: datos, headers: { Accept: 'application/json' } });
        if (!r.ok) throw new Error(r.status);
      } else if (F.tipo === 'webhook') {
        // formato de formulario normal: n8n lo recibe sin configurar CORS
        await fetch(F.url, { method: 'POST', mode: 'no-cors', body: new URLSearchParams(datos) });
      }
      form.style.display = 'none'; document.getElementById('ok').style.display = 'block';
    } catch (err) {
      btn.disabled = false; document.getElementById('error').style.display = 'block';
    }
  });
})();
