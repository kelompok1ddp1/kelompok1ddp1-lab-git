/* Guided tour "Demo Web" Piko. Vanilla JS ringan, tanpa library eksternal.
 * Konfigurasi (langkah, gambar Piko, CSS) disuntikkan oleh ui/tour.py pada __PIKO_CONFIG__.
 *
 * Keamanan data: overlay memblokir semua klik pada UI asli. Tur hanya menekan tombol menu
 * navigasi (nav_*) lewat kode; tidak pernah menekan Simpan / Hapus / Reset. Status tersimpan
 * di localStorage["piko_tour_done"].
 */
(function () {
  var CFG = __PIKO_CONFIG__;
  var W = window, D = document;

  if (W.__pikoTour) {
    if (W.__pikoTour.version === CFG.version) { return; }
    try { W.__pikoTour.destroy(); } catch (e) {}
  }

  var STORE_KEY = 'piko_tour_done';
  var reduceMotion = !!(W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var state = { active: false, idx: 0, steps: [], page: null, raf: 0, lastKey: '', needScroll: false, modal: null, returnFocus: null };
  var els = {};
  var memDone = false;

  var ICONS = {
    play: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="7 4 20 12 7 20 7 4"/></svg>',
    close: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>',
    pointer: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#7B4AA5" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.037 4.688a.495.495 0 0 1 .651-.651l16 6.5a.5.5 0 0 1-.063.947l-6.124 1.58a2 2 0 0 0-1.438 1.435l-1.579 6.126a.5.5 0 0 1-.947.063z"/></svg>'
  };

  /* ---------- util ---------- */
  function isMobile() { return W.innerWidth <= 768; }
  function getDone() {
    try { return W.localStorage.getItem(STORE_KEY) === '1'; } catch (e) { return memDone; }
  }
  function setDone(v) {
    memDone = v;
    try { if (v) { W.localStorage.setItem(STORE_KEY, '1'); } else { W.localStorage.removeItem(STORE_KEY); } } catch (e) {}
  }
  function esc(s) { var d = D.createElement('div'); d.textContent = s == null ? '' : String(s); return d.innerHTML; }
  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  function img(pose) { return CFG.images[pose] || CFG.images.steady || ''; }

  function findEl(sel) {
    var el = D.querySelector(sel);
    if (!el) { return null; }
    var r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) { return null; }
    if (r.right <= 0 || r.bottom <= 0 || r.left >= W.innerWidth + 2000) { return null; }
    return el;
  }

  function scrollParent(el) {
    var p = el.parentElement;
    while (p && p !== D.body && p !== D.documentElement) {
      var oy = W.getComputedStyle(p).overflowY;
      if ((oy === 'auto' || oy === 'scroll') && p.scrollHeight > p.clientHeight + 4) { return p; }
      p = p.parentElement;
    }
    return D.scrollingElement || D.documentElement;
  }

  function scrollToEl(el) {
    var r = el.getBoundingClientRect();
    var vh = W.innerHeight;
    var desired = isMobile() ? 72 : (r.height < vh * 0.5 ? 96 : 36);
    var delta = r.top - desired;
    if (Math.abs(delta) > 4) {
      scrollParent(el).scrollBy({ top: delta, behavior: reduceMotion ? 'auto' : 'smooth' });
    }
  }

  /* ---------- DOM ---------- */
  function build() {
    if (!D.getElementById('piko-tour-style')) {
      var st = D.createElement('style');
      st.id = 'piko-tour-style';
      st.textContent = CFG.css;
      D.head.appendChild(st);
    }
    var old = D.getElementById('piko-tour-root');
    if (old) { old.remove(); }

    var root = D.createElement('div');
    root.id = 'piko-tour-root';
    root.innerHTML =
      '<button type="button" class="pk-tour-fab" aria-label="Mulai demo web Piko">' + ICONS.play + '<span>Demo Web</span></button>' +
      '<div class="pk-tour-blocker" aria-hidden="true"></div>' +
      '<div class="pk-tour-spot" aria-hidden="true"></div>' +
      '<div class="pk-tour-tip" role="dialog" aria-modal="true" aria-labelledby="pk-tour-title" aria-describedby="pk-tour-text" tabindex="-1">' +
        '<span class="pk-tour-arrow"></span>' +
        '<div class="pk-tour-head">' +
          '<img class="pk-tour-guide" alt="Piko, pemandu tur" src="">' +
          '<div class="pk-tour-meta"><span class="pk-tour-count" aria-live="polite"></span>' +
            '<div class="pk-tour-progress" role="progressbar" aria-valuemin="0" aria-valuemax="100"><span></span></div></div>' +
          '<button type="button" class="pk-tour-close" data-act="close" aria-label="Tutup tur">' + ICONS.close + '</button>' +
        '</div>' +
        '<h2 id="pk-tour-title"></h2>' +
        '<p class="pk-tour-text" id="pk-tour-text"></p>' +
        '<div class="pk-tour-action">' + ICONS.pointer + '<span class="pk-tour-action-text"></span></div>' +
        '<div class="pk-tour-foot">' +
          '<button type="button" class="pk-btn ghost" data-act="skip">Lewati</button>' +
          '<span class="pk-spacer"></span>' +
          '<button type="button" class="pk-btn" data-act="back">Kembali</button>' +
          '<button type="button" class="pk-btn primary" data-act="next">Lanjut</button>' +
        '</div>' +
      '</div>' +
      '<div class="pk-tour-modal" role="presentation"><div class="pk-tour-card" role="dialog" aria-modal="true" aria-labelledby="pk-modal-title" aria-describedby="pk-modal-text" tabindex="-1"></div></div>';
    D.body.appendChild(root);

    els.root = root;
    els.fab = root.querySelector('.pk-tour-fab');
    els.blocker = root.querySelector('.pk-tour-blocker');
    els.spot = root.querySelector('.pk-tour-spot');
    els.tip = root.querySelector('.pk-tour-tip');
    els.arrow = root.querySelector('.pk-tour-arrow');
    els.guide = root.querySelector('.pk-tour-guide');
    els.count = root.querySelector('.pk-tour-count');
    els.progress = root.querySelector('.pk-tour-progress');
    els.bar = root.querySelector('.pk-tour-progress span');
    els.title = root.querySelector('#pk-tour-title');
    els.text = root.querySelector('#pk-tour-text');
    els.action = root.querySelector('.pk-tour-action-text');
    els.back = root.querySelector('[data-act="back"]');
    els.next = root.querySelector('[data-act="next"]');
    els.modal = root.querySelector('.pk-tour-modal');
    els.card = root.querySelector('.pk-tour-card');

    root.addEventListener('click', onClick);
  }

  /* ---------- navigasi halaman (hanya menu nav_*) ---------- */
  function goPage(page) {
    var btn = D.querySelector('.st-key-nav_' + page + ' button');
    if (btn) { btn.click(); return; }
    // Mobile: sidebar tertutup. Coba buka, klik menu, lalu tutup lagi (best effort).
    var opener = D.querySelector('[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button, [data-testid="collapsedControl"] button');
    if (opener) {
      opener.click();
      setTimeout(function () {
        var b = D.querySelector('.st-key-nav_' + page + ' button');
        if (b) { b.click(); }
        setTimeout(function () {
          var closer = D.querySelector('[data-testid="stSidebarCollapseButton"] button, [data-testid="stSidebarCollapseButton"]');
          if (closer && isMobile()) { closer.click(); }
        }, 250);
      }, 450);
    }
  }

  /* ---------- tur ---------- */
  function buildSteps() {
    return CFG.steps.filter(function (s) { return !(s.skipOnMobile && isMobile()); });
  }

  function startTour() {
    closeModal();
    state.steps = buildSteps();
    state.idx = 0;
    state.page = null;
    state.active = true;
    state.returnFocus = D.activeElement;
    els.fab.classList.add('is-hidden');
    els.blocker.classList.add('is-open');
    els.tip.classList.add('is-open');
    showStep(0);
    if (!state.raf) { state.raf = W.requestAnimationFrame(loop); }
  }

  function showStep(i) {
    var step = state.steps[i];
    if (!step) { return; }
    state.idx = i;
    state.lastKey = '';
    state.needScroll = true;

    els.guide.src = img(step.pose);
    els.count.textContent = 'Langkah ' + (i + 1) + ' dari ' + state.steps.length;
    els.progress.setAttribute('aria-valuenow', String(Math.round(((i + 1) / state.steps.length) * 100)));
    els.progress.setAttribute('aria-label', 'Langkah ' + (i + 1) + ' dari ' + state.steps.length);
    els.bar.style.transform = 'scaleX(' + ((i + 1) / state.steps.length) + ')';
    els.title.textContent = step.title;
    els.text.textContent = step.text;
    els.action.textContent = step.action;
    els.back.disabled = i === 0;
    els.next.textContent = i === state.steps.length - 1 ? 'Selesai' : 'Lanjut';

    if (!reduceMotion) {
      els.spot.classList.add('is-moving');
      clearTimeout(showStep._t);
      showStep._t = setTimeout(function () { els.spot.classList.remove('is-moving'); }, 420);
    }

    if (step.page && step.page !== state.page) {
      state.page = step.page;
      goPage(step.page);
    }
    try { els.next.focus({ preventScroll: true }); } catch (e) {}
  }

  function next() {
    if (state.idx >= state.steps.length - 1) { endTour(false); openModal('done'); return; }
    showStep(state.idx + 1);
  }
  function back() { if (state.idx > 0) { showStep(state.idx - 1); } }

  function endTour(markDone) {
    state.active = false;
    els.blocker.classList.remove('is-open', 'is-dim');
    els.spot.classList.remove('is-open');
    els.tip.classList.remove('is-open', 'is-sheet', 'is-top', 'is-bottom', 'is-left', 'is-right');
    els.fab.classList.remove('is-hidden');
    if (markDone) { setDone(true); }
    var rf = state.returnFocus;
    if (rf && rf.focus) { try { rf.focus({ preventScroll: true }); } catch (e) {} }
  }

  /* ---------- posisi spotlight & tooltip ---------- */
  function placeCenter() {
    els.spot.classList.remove('is-open');
    els.blocker.classList.add('is-dim');
    els.tip.classList.remove('is-top', 'is-bottom', 'is-left', 'is-right');
    if (isMobile()) { els.tip.classList.add('is-sheet'); els.tip.style.left = els.tip.style.top = ''; return; }
    els.tip.classList.remove('is-sheet');
    var tw = els.tip.offsetWidth, th = els.tip.offsetHeight;
    els.tip.style.left = Math.round((W.innerWidth - tw) / 2) + 'px';
    els.tip.style.top = Math.round((W.innerHeight - th) / 2) + 'px';
  }

  function placeSpot(r) {
    var pad = 8;
    els.blocker.classList.remove('is-dim');
    els.spot.style.top = Math.round(r.top - pad) + 'px';
    els.spot.style.left = Math.round(r.left - pad) + 'px';
    els.spot.style.width = Math.round(r.width + pad * 2) + 'px';
    els.spot.style.height = Math.round(r.height + pad * 2) + 'px';
    els.spot.classList.add('is-open');
  }

  function placeTip(r, step) {
    var tip = els.tip;
    tip.classList.remove('is-top', 'is-bottom', 'is-left', 'is-right');
    if (isMobile()) { tip.classList.add('is-sheet'); tip.style.left = tip.style.top = ''; return; }
    tip.classList.remove('is-sheet');

    var vw = W.innerWidth, vh = W.innerHeight, m = 12, gap = 18;
    var tw = tip.offsetWidth, th = tip.offsetHeight;
    var space = { bottom: vh - r.bottom, top: r.top, right: vw - r.right, left: r.left };
    var fits = {
      bottom: space.bottom >= th + gap + m,
      top: space.top >= th + gap + m,
      right: space.right >= tw + gap + m,
      left: space.left >= tw + gap + m
    };
    var order = ['bottom', 'top', 'right', 'left'];
    if (step.placement && step.placement !== 'auto') { order.unshift(step.placement); }
    var place = null, i;
    for (i = 0; i < order.length; i++) { if (fits[order[i]]) { place = order[i]; break; } }

    var left, top;
    if (!place) {
      // Target besar: tooltip menempel di sudut kanan-bawah layar.
      left = vw - tw - m; top = vh - th - m;
    } else if (place === 'bottom') {
      top = r.bottom + gap; left = r.left + r.width / 2 - tw / 2;
    } else if (place === 'top') {
      top = r.top - gap - th; left = r.left + r.width / 2 - tw / 2;
    } else if (place === 'right') {
      left = r.right + gap; top = r.top + r.height / 2 - th / 2;
    } else {
      left = r.left - gap - tw; top = r.top + r.height / 2 - th / 2;
    }
    left = clamp(left, m, vw - tw - m);
    top = clamp(top, m, vh - th - m);
    tip.style.left = Math.round(left) + 'px';
    tip.style.top = Math.round(top) + 'px';

    if (place) {
      tip.classList.add('is-' + place);
      if (place === 'bottom' || place === 'top') {
        els.arrow.style.top = els.arrow.style.bottom = '';
        els.arrow.style.left = Math.round(clamp(r.left + r.width / 2 - left, 28, tw - 28) - 8) + 'px';
      } else {
        els.arrow.style.left = els.arrow.style.right = '';
        els.arrow.style.top = Math.round(clamp(r.top + r.height / 2 - top, 28, th - 28) - 8) + 'px';
      }
    }
  }

  function loop() {
    state.raf = W.requestAnimationFrame(loop);
    if (!state.active) { return; }
    var step = state.steps[state.idx];
    if (!step) { return; }
    var el = findEl(step.target);
    if (!el) {
      var ck = 'none|' + W.innerWidth + 'x' + W.innerHeight + '|' + els.tip.offsetHeight;
      if (ck !== state.lastKey) { state.lastKey = ck; placeCenter(); }
      return;
    }
    if (state.needScroll) { state.needScroll = false; scrollToEl(el); state.lastKey = ''; }
    var r = el.getBoundingClientRect();
    var key = [Math.round(r.top), Math.round(r.left), Math.round(r.width), Math.round(r.height), W.innerWidth, W.innerHeight, els.tip.offsetHeight].join(',');
    if (key === state.lastKey) { return; }
    state.lastKey = key;
    placeSpot(r);
    placeTip(r, step);
  }

  /* ---------- modal (sapaan & selesai) ---------- */
  function openModal(kind) {
    state.modal = kind;
    state.returnFocus = D.activeElement;
    var html;
    if (kind === 'welcome') {
      html =
        '<img alt="Piko melambai menyapa" src="' + esc(img('waiting')) + '">' +
        '<h2 id="pk-modal-title">Halo, aku Piko!</h2>' +
        '<p class="pk-tour-text" id="pk-modal-text">Aku akan menemanimu mencatat tidur, air minum, olahraga, dan kafein. Mau kenalan dengan fitur-fiturnya lewat demo singkat? Datamu tidak akan berubah.</p>' +
        '<div class="pk-tour-foot"><button type="button" class="pk-btn" data-act="modal-skip">Lewati</button>' +
        '<button type="button" class="pk-btn primary" data-act="modal-start">Mulai Demo</button></div>';
    } else {
      html =
        '<img alt="Piko melompat gembira" src="' + esc(img('celebrate')) + '">' +
        '<h2 id="pk-modal-title">Demo selesai!</h2>' +
        '<p class="pk-tour-text" id="pk-modal-text">Kamu sudah kenal semua fitur Piko. Mulai dari check-in singkat hari ini, ya. Kalau lupa, tekan tombol Demo Web kapan saja.</p>' +
        '<div class="pk-tour-foot"><button type="button" class="pk-btn primary" data-act="modal-done">Mulai Pakai</button></div>';
    }
    els.card.innerHTML = html;
    els.modal.classList.add('is-open');
    els.fab.classList.add('is-hidden');
    var primary = els.card.querySelector('.primary');
    if (primary) { try { primary.focus({ preventScroll: true }); } catch (e) {} }
  }

  function closeModal() {
    if (!state.modal) { return; }
    state.modal = null;
    els.modal.classList.remove('is-open');
    if (!state.active) { els.fab.classList.remove('is-hidden'); }
  }

  /* ---------- events ---------- */
  function onClick(e) {
    var t = e.target;
    while (t && t !== els.root && !(t.getAttribute && (t.getAttribute('data-act') || t === els.fab))) { t = t.parentNode; }
    if (!t || t === els.root) { return; }
    if (t === els.fab) { startTour(); return; }
    var act = t.getAttribute('data-act');
    if (act === 'next') { next(); }
    else if (act === 'back') { back(); }
    else if (act === 'skip' || act === 'close') { endTour(true); }
    else if (act === 'modal-start') { startTour(); }
    else if (act === 'modal-skip') { setDone(true); closeModal(); }
    else if (act === 'modal-done') { setDone(true); closeModal(); goPage('dashboard'); }
  }

  function trapTab(e, container) {
    var f = container.querySelectorAll('button:not([disabled])');
    if (!f.length) { return; }
    var first = f[0], last = f[f.length - 1];
    if (!container.contains(D.activeElement)) { e.preventDefault(); first.focus(); return; }
    if (e.shiftKey && D.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && D.activeElement === last) { e.preventDefault(); first.focus(); }
  }

  function onKey(e) {
    var inModal = !!state.modal;
    if (!state.active && !inModal) { return; }
    var k = e.key;
    var onButton = e.target && e.target.tagName === 'BUTTON' && els.root.contains(e.target);
    if (k === 'Escape') {
      e.preventDefault(); e.stopPropagation();
      if (inModal) { if (state.modal === 'welcome') { setDone(true); } closeModal(); } else { endTour(true); }
    } else if (k === 'Tab') {
      trapTab(e, inModal ? els.card : els.tip);
    } else if (!inModal && (k === 'ArrowRight' || (k === 'Enter' && !onButton))) {
      e.preventDefault(); e.stopPropagation(); next();
    } else if (!inModal && k === 'ArrowLeft') {
      e.preventDefault(); e.stopPropagation(); back();
    }
  }

  /* ---------- init ---------- */
  function init() {
    build();
    D.addEventListener('keydown', onKey, true);

    var params = new URLSearchParams(W.location.search);
    var q = params.get('tour');
    if (q === 'reset') { setDone(false); }

    W.__pikoTour = {
      version: CFG.version,
      start: startTour,
      reset: function () { setDone(false); openModal('welcome'); },
      isDone: getDone,
      destroy: function () {
        D.removeEventListener('keydown', onKey, true);
        if (state.raf) { W.cancelAnimationFrame(state.raf); state.raf = 0; }
        if (els.root) { els.root.remove(); }
      }
    };

    if (q === 'start') { setTimeout(startTour, 900); }
    else if (!getDone()) { setTimeout(function () { if (!state.active && !state.modal) { openModal('welcome'); } }, 900); }
  }

  if (D.body) { init(); } else { D.addEventListener('DOMContentLoaded', init); }
})();
