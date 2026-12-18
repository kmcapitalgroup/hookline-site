/* Hookline — site. Aucune dépendance. Les adresses viennent de assets/config.js. */
(function () {
  'use strict';

  var doc = document.documentElement;
  var lang = doc.lang === 'en' ? 'en' : 'fr';
  var T = {};
  try { T = JSON.parse(document.getElementById('i18n').textContent); } catch (e) {}
  var CFG = window.HOOKLINE_CONFIG || {};
  var API_BASE = (CFG.API_BASE || 'https://kmcpg.net').replace(/\/+$/, '');
  var PRODUCT_URL = CFG.PRODUCT_URL || API_BASE + '/produits/hookline';
  var MOCK = (new URLSearchParams(location.search).get('mock') || '').toLowerCase();
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var nf = new Intl.NumberFormat(lang === 'fr' ? 'fr-FR' : 'en-US');

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function fmt(str, vals) { return String(str || '').replace(/\{(\w+)\}/g, function (_, k) { return vals[k] != null ? vals[k] : ''; }); }

  /* Choix de langue retenu (évite la redirection automatique vers l'anglais) */
  $$('[data-lang]').forEach(function (a) {
    a.addEventListener('click', function () { try { localStorage.setItem('hookline-lang', a.dataset.lang); } catch (e) {} });
  });

  /* Les liens vers les licences payantes suivent la config */
  $$('[data-product]').forEach(function (a) { a.href = PRODUCT_URL; });

  /* Titre karaoké : deux passages, puis texte blanc fixe */
  var kara = $('.kara');
  if (kara) {
    var words = $$('span', kara);
    var last = words[words.length - 1];
    if (reduced || !last) kara.classList.add('done');
    else {
      last.addEventListener('animationend', function () { kara.classList.add('done'); });
    }
  }

  /* Vidéos : bouton lecture/pause, lecture seulement à l'écran, rien d'automatique si mouvement réduit */
  $$('.vid-toggle').forEach(function (btn) {
    var v = document.getElementById(btn.dataset.video);
    if (!v) return;
    v.dataset.user = '';
    function sync() {
      var paused = v.paused;
      btn.classList.toggle('paused', paused);
      btn.setAttribute('aria-label', paused ? (T.play || btn.dataset.play) : (T.pause || btn.dataset.pause));
    }
    v.addEventListener('play', sync); v.addEventListener('pause', sync);
    btn.addEventListener('click', function () {
      if (v.paused) { v.dataset.user = 'play'; v.play().catch(function () {}); }
      else { v.dataset.user = 'pause'; v.pause(); }
    });
    if (reduced) { v.removeAttribute('autoplay'); v.pause(); }
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { if (!reduced && v.dataset.user !== 'pause') v.play().catch(function () {}); }
          else if (!v.paused) v.pause();
        });
      }, { threshold: 0.25 }).observe(v);
    }
    sync();
  });

  /* Film : « Regarder avec le son » repart du début, son activé, commandes du navigateur */
  $$('[data-film-sound]').forEach(function (btn) {
    var v = document.getElementById(btn.dataset.video);
    if (!v) return;
    btn.addEventListener('click', function () {
      v.dataset.user = 'play';
      v.muted = false; v.loop = false; v.controls = true;
      try { v.currentTime = 0; } catch (e) {}
      v.play().catch(function () {});
      btn.hidden = true;
      var tg = v.parentNode.querySelector('.vid-toggle'); if (tg) tg.hidden = true;
      v.focus();
    });
  });

  /* Klap répète des phrases de retours à la voix */
  var bubble = $('.klap-say .bubble');
  var said = $$('.said li');
  if (!reduced && (T.klapLines || []).length) {
    var k = 0;
    setInterval(function () {
      if (document.hidden) return;
      k = (k + 1) % T.klapLines.length;
      if (bubble) {
        bubble.classList.add('swap');
        setTimeout(function () { bubble.textContent = T.klapLines[k]; bubble.classList.remove('swap'); }, 250);
      }
      said.forEach(function (li, i) { li.classList.toggle('lit', i === k); });
    }, 2600);
  }

  /* Barre de lecture : la page se lit comme une timeline */
  var sections = $$('main > section[id]');
  var segBox = $('.scrub-segs');
  var segs = [];
  if (segBox) {
    sections.forEach(function (s) {
      var i = document.createElement('i');
      i.style.setProperty('--seg', getComputedStyle(s).getPropertyValue('--tc') || '#3a3a44');
      segBox.appendChild(i); segs.push(i);
    });
  }
  var tc = $('.scrub-tc'), nav = $('.nav'), tlHead = $('.tl'), heroScreen = $('.hero-demo .screen');
  var navLinks = $$('.nav-links a');
  var TOTAL = 75; // secondes « jouées » par toute la page
  var scrubTimer, ticking = false;
  function layoutSegs() {
    var h = document.documentElement.scrollHeight;
    sections.forEach(function (s, i) { if (segs[i]) segs[i].style.flex = String(s.offsetHeight / h); });
  }
  function onScroll() {
    ticking = false;
    var max = document.documentElement.scrollHeight - innerHeight;
    var p = max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0;
    doc.style.setProperty('--p', p.toFixed(4));
    if (tlHead) tlHead.style.setProperty('--p', p.toFixed(4));
    if (heroScreen && !reduced) heroScreen.style.setProperty('--flat', Math.min(1, scrollY / 360).toFixed(3));
    var t = p * TOTAL, ff = Math.floor((t % 1) * 30);
    if (tc) tc.textContent = '00:' + String(Math.floor(t / 60)).padStart(2, '0') + ':' + String(Math.floor(t % 60)).padStart(2, '0') + ':' + String(ff).padStart(2, '0');
    var mid = scrollY + innerHeight * 0.35, active = null;
    sections.forEach(function (s, i) {
      var on = s.offsetTop <= mid;
      if (segs[i]) segs[i].classList.toggle('on', on);
      if (on) active = s.id;
    });
    navLinks.forEach(function (a) { a.setAttribute('aria-current', a.getAttribute('href') === '#' + active ? 'true' : 'false'); });
  }
  addEventListener('scroll', function () {
    if (nav) {
      nav.classList.add('scrubbing');
      clearTimeout(scrubTimer);
      scrubTimer = setTimeout(function () { nav.classList.remove('scrubbing'); }, 900);
    }
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  addEventListener('resize', function () { layoutSegs(); onScroll(); });
  addEventListener('load', function () { layoutSegs(); onScroll(); });
  layoutSegs(); onScroll();

  /* Visite de l'éditeur : onglets accessibles (flèches, Début, Fin) */
  var tabs = $$('.tour-tabs [role="tab"]');
  var tourImg = document.getElementById('tour-img');
  var panel = document.getElementById('tp');
  function select(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
    });
    if (panel) panel.setAttribute('aria-labelledby', tab.id);
    if (focus) tab.focus();
    if (!tourImg || tourImg.getAttribute('src') === tab.dataset.src) return;
    var next = new Image();
    tourImg.classList.add('swap');
    next.onload = function () { tourImg.src = tab.dataset.src; tourImg.alt = tab.dataset.alt; tourImg.classList.remove('swap'); };
    next.src = tab.dataset.src;
  }
  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function () { select(tab); });
    tab.addEventListener('keydown', function (e) {
      var n = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (n == null) return;
      e.preventDefault();
      select(tabs[(n + tabs.length) % tabs.length], true);
    });
  });

  /* Entrée des captures en volet */
  var cuts = $$('.cutin');
  if (reduced || !('IntersectionObserver' in window)) cuts.forEach(function (c) { c.classList.add('in'); });
  else {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -12% 0px' });
    cuts.forEach(function (c) { io.observe(c); });
  }

  /* ---------- API kmcpg.net (avec mode démo ?mock=open|full|error) ---------- */
  function timeoutFetch(url, opts, ms) {
    var ctrl = 'AbortController' in window ? new AbortController() : null;
    var t = ctrl && setTimeout(function () { ctrl.abort(); }, ms || 10000);
    if (ctrl) opts.signal = ctrl.signal;
    return fetch(url, opts).finally(function () { clearTimeout(t); });
  }
  function delay(ms, v) { return new Promise(function (r) { setTimeout(function () { r(v); }, ms); }); }
  function fakeResponse(status, body) { return { status: status, ok: status >= 200 && status < 300, json: function () { return Promise.resolve(body); } }; }

  function getProduct() {
    if (MOCK === 'open') return delay(400, { free_quota: 300, free_remaining: 117 });
    if (MOCK === 'full') return delay(400, { free_quota: 300, free_remaining: 0 });
    if (MOCK === 'error') return delay(400).then(function () { throw new Error('mock'); });
    return timeoutFetch(API_BASE + '/api/v1/products/hookline', { headers: { Accept: 'application/json' } }, 8000)
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
  }

  function postDownload(body) {
    if (MOCK === 'error') return delay(700).then(function () { throw new Error('mock'); });
    if (MOCK === 'full') return delay(700, fakeResponse(409, { reason: 'free_quota_reached', message: '' }));
    if (MOCK === 'open') {
      if (body.platform === 'win') return delay(700, fakeResponse(404, { reason: 'platform_unavailable' }));
      return delay(900, fakeResponse(200, { download_url: null, platform: 'mac', version: '1.0.0-alpha', filename: 'Hookline.dmg', expires_at: null, license_sent: true, mock: true }));
    }
    return timeoutFetch(API_BASE + '/api/v1/products/hookline/download', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(body)
    }, 15000);
  }

  /* Compteur des licences Fondateur */
  var slotBoxes = $$('[data-slots]');
  var box = $('.dl-box');
  function renderSlots(state, quota, remaining) {
    slotBoxes.forEach(function (el) {
      el.dataset.state = state;
      var text = $('[data-slots-text]', el), fill = $('[data-slots-fill]', el), sub = $('[data-slots-sub]', el), bar = $('[data-slots-progress]', el);
      var taken = quota != null && remaining != null ? Math.max(0, quota - remaining) : null;
      var pct = state === 'full' ? 100 : taken != null && quota > 0 ? Math.min(100, (taken / quota) * 100) : 0;
      if (state === 'open') text.textContent = fmt(remaining === 1 ? T.slotsLeft.one : T.slotsLeft.other, { n: nf.format(remaining), q: nf.format(quota) });
      else if (state === 'full') text.textContent = T.slotsFull;
      else if (state === 'unlimited') text.textContent = T.slotsUnlimited;
      else text.textContent = T.slotsFallback;
      if (fill) requestAnimationFrame(function () { fill.style.width = pct.toFixed(1) + '%'; });
      if (bar) { bar.setAttribute('aria-valuenow', String(Math.round(pct))); bar.setAttribute('aria-valuetext', taken != null ? nf.format(taken) + ' / ' + nf.format(quota) : ''); }
      if (sub && state === 'full') sub.textContent = T.slotsSubFull;
      else if (sub && taken != null && state !== 'unlimited') sub.textContent = fmt(T.slotsSub, { t: nf.format(taken) + ' / ' + nf.format(quota) });
    });
  }
  function showFull() {
    $$('[data-cta-free]').forEach(function (a) {
      if (a.dataset.ctaFree !== 'nav') { a.textContent = T.ctaFull; return; }
      var label = $('[data-cta-label]', a);
      if (label) label.textContent = T.ctaFullNav; else a.textContent = T.ctaFullNav;
      renderNavCount(null, null);
    });
    if (!box) return;
    box.dataset.state = 'full';
    $('.dl-success', box).hidden = true;
    var full = $('.dl-full', box);
    full.hidden = false;
    return full;
  }
  /* Compteur en direct dans le bouton du haut à droite : « restantes / total », relu toutes les 60 s. */
  function renderNavCount(quota, remaining) {
    $$('[data-nav-count]').forEach(function (el) {
      if (quota == null || remaining == null || remaining <= 0) { el.hidden = true; el.textContent = ''; return; }
      el.textContent = nf.format(remaining) + '/' + nf.format(quota);
      el.title = fmt(remaining === 1 ? T.slotsLeft.one : T.slotsLeft.other, { n: nf.format(remaining), q: nf.format(quota) });
      el.hidden = false;
    });
  }
  var isFull = false;
  function refreshSlots() {
    if (isFull) return;
    getProduct().then(function (d) {
      var q = d && d.free_quota, r = d && d.free_remaining;
      if (q == null || r == null) { renderSlots('unlimited', null, null); renderNavCount(null, null); }
      else if (r <= 0) { isFull = true; renderSlots('full', q, 0); showFull(); }
      else { renderSlots('open', q, r); renderNavCount(q, r); }
    }).catch(function () { renderSlots('unknown', null, null); renderNavCount(null, null); });
  }
  refreshSlots();
  if (!MOCK) setInterval(function () { if (!document.hidden) refreshSlots(); }, 60000);

  /* Formulaire : licence gratuite + téléchargement */
  var form = document.getElementById('dl-form');
  if (form) {
    var status = $('[data-status]', form);
    var submit = $('button[type="submit"]', form);
    var email = form.elements.email;

    // Système détecté : Windows si le navigateur le dit, macOS sinon.
    var uaPlat = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || navigator.userAgent || '';
    if (/win/i.test(uaPlat)) { var w = form.querySelector('input[name="platform"][value="win"]'); if (w) w.checked = true; }

    function setErr(name, msg) {
      var el = form.querySelector('[data-err="' + name + '"]');
      if (el) el.textContent = msg || '';
      var input = form.elements[name];
      if (input && input.setAttribute && !input.length) input.setAttribute('aria-invalid', msg ? 'true' : 'false');
    }
    function clearErrs() { ['email', 'platform', 'consent'].forEach(function (n) { setErr(n, ''); }); setStatus(''); }
    function setStatus(msg, bad) { status.textContent = msg || ''; status.classList.toggle('bad', !!bad); }
    function busy(on) { submit.disabled = on; submit.setAttribute('aria-busy', String(on)); }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      clearErrs();
      var platEl = form.querySelector('input[name="platform"]:checked');
      var body = {
        email: (email.value || '').trim(),
        platform: platEl ? platEl.value : '',
        lang: lang,
        consent: form.elements.consent.checked,
        website: form.elements.website.value || ''
      };
      var first = null;
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(body.email)) { setErr('email', T.errEmail); first = first || email; }
      if (!body.platform) { setErr('platform', T.errPlatform); }
      if (!body.consent) { setErr('consent', T.errConsent); first = first || form.elements.consent; }
      if (first) { first.focus(); return; }

      busy(true); setStatus(T.sending);
      postDownload(body).then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (d) { return { s: r.status, d: d || {} }; });
      }).then(function (res) {
        busy(false); setStatus('');
        var s = res.s, d = res.d;
        if (s === 200 || s === 201) return success(d);
        if (s === 409) { isFull = true; renderSlots('full', null, null); var f = showFull(); if (f) f.focus(); return; }
        if (s === 404) { setErr('platform', T.errWinSoon); return; }
        if (s === 422) {
          var errs = d.errors || {}, shown = false;
          Object.keys(errs).forEach(function (k) {
            var msg = [].concat(errs[k])[0];
            if (['email', 'platform', 'consent'].indexOf(k) >= 0) { setErr(k, msg); shown = true; }
          });
          if (!shown) setStatus(d.message || T.errServer, true);
          return;
        }
        if (s === 429) { setStatus(T.errRate, true); return; }
        setStatus(T.errServer, true);
      }).catch(function () { busy(false); setStatus(T.errNetwork, true); });
    });

    function success(d) {
      box.dataset.state = 'done';
      var ok = $('.dl-success', box);
      ok.hidden = false;
      // Le fichier vient uniquement du serveur des licences (kmcpg.net) : tout autre lien est ignoré.
      var url = null;
      try {
        var u = new URL(String(d.download_url || ''));
        var base = new URL(API_BASE).hostname.replace(/^www\./, '');
        if (u.protocol === 'https:' && (u.hostname === base || u.hostname.slice(-base.length - 1) === '.' + base)) url = u.href;
      } catch (e) {}
      var fileLine = $('[data-ok-file]', ok), link = $('[data-ok-link]', ok);
      if (d.filename) fileLine.textContent = fmt(T.okFile, { file: d.filename, v: d.version || '' }).replace(' ()', '');
      if (d.license_sent === false && T.okNoMail) fileLine.textContent += ' ' + T.okNoMail;
      if (url) {
        link.href = url;
        location.href = url; // téléchargement direct : la réponse est une pièce jointe, la page reste affichée
      } else {
        link.parentNode.hidden = true;
        if (d.mock) fileLine.textContent += ' ' + T.okMock;
      }
      ok.focus();
    }
  }

  var y = $('[data-year]');
  if (y) y.textContent = String(Math.max(2026, new Date().getFullYear()));
})();
