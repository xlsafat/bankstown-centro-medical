/* Bankstown Centro Medical Practice — site behaviour (no dependencies) */
(function () {
  'use strict';

  /* ------------------------------------------------------------
     OPENING HOURS — edit here if the hours change.
     Days: 0 = Sunday ... 6 = Saturday. Times are 24h "HH:MM",
     always in Sydney time no matter where the visitor is.
     (Also update the hours text in the HTML pages.)
     ------------------------------------------------------------ */
  var HOURS = {
    clinic: {
      0: ['09:00', '21:00'],
      1: ['09:00', '23:00'],
      2: ['09:00', '23:00'],
      3: ['09:00', '23:00'],
      4: ['09:00', '23:00'],
      5: ['09:00', '23:00'],
      6: ['09:00', '21:00']
    },
    afterHours: {
      0: ['09:00', '21:00'],
      1: ['18:00', '23:00'],
      2: ['18:00', '23:00'],
      3: ['18:00', '23:00'],
      4: ['18:00', '23:00'],
      5: ['18:00', '23:00'],
      6: ['12:00', '21:00']
    }
  };
  var DAY_NAMES = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

  var root = document.documentElement;
  function store(key, val) {
    try { if (val === undefined) return localStorage.getItem(key); if (val === null) localStorage.removeItem(key); else localStorage.setItem(key, val); } catch (e) { return null; }
  }

  /* ---------- Theme toggle (follows the device until the visitor chooses) ---------- */
  var themeBtns = document.querySelectorAll('[data-theme-toggle]');
  function currentTheme() {
    var t = root.getAttribute('data-theme');
    if (t) return t;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  function syncThemeBtns() {
    var dark = currentTheme() === 'dark';
    themeBtns.forEach(function (b) {
      b.setAttribute('aria-pressed', dark ? 'true' : 'false');
      b.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
    });
  }
  themeBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      var next = currentTheme() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      store('bcmp-theme', next);
      syncThemeBtns();
    });
  });
  syncThemeBtns();

  /* ---------- Larger text toggle ---------- */
  var textBtns = document.querySelectorAll('[data-text-toggle]');
  function syncTextBtns() {
    var large = root.getAttribute('data-text') === 'large';
    textBtns.forEach(function (b) { b.setAttribute('aria-pressed', large ? 'true' : 'false'); });
  }
  textBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      var large = root.getAttribute('data-text') !== 'large';
      if (large) root.setAttribute('data-text', 'large'); else root.removeAttribute('data-text');
      store('bcmp-text', large ? 'large' : null);
      syncTextBtns();
    });
  });
  syncTextBtns();

  /* ---------- Mobile menu ---------- */
  var menuBtn = document.querySelector('.menu-toggle');
  var header = document.querySelector('.site-header');
  if (menuBtn && header) {
    menuBtn.addEventListener('click', function () {
      var open = header.classList.toggle('menu-open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && header.classList.contains('menu-open')) {
        header.classList.remove('menu-open');
        menuBtn.setAttribute('aria-expanded', 'false');
        menuBtn.focus();
      }
    });
  }

  /* ---------- Sydney time helpers ---------- */
  function sydneyNow() {
    try {
      var parts = new Intl.DateTimeFormat('en-AU', {
        timeZone: 'Australia/Sydney', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
      }).formatToParts(new Date());
      var map = {};
      parts.forEach(function (p) { map[p.type] = p.value; });
      var day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(map.weekday);
      return { day: day, mins: parseInt(map.hour, 10) * 60 + parseInt(map.minute, 10) };
    } catch (e) {
      var d = new Date();
      return { day: d.getDay(), mins: d.getHours() * 60 + d.getMinutes() };
    }
  }
  function toMins(s) { var p = s.split(':'); return +p[0] * 60 + +p[1]; }
  function fmt(s) {
    var m = toMins(s), h = Math.floor(m / 60), mm = m % 60;
    var ap = h >= 12 ? 'pm' : 'am';
    h = h % 12 || 12;
    return h + (mm ? ':' + (mm < 10 ? '0' : '') + mm : '') + ' ' + ap;
  }
  function inRange(r, mins) { return r && mins >= toMins(r[0]) && mins < toMins(r[1]); }

  function nextOpening(now, table) {
    table = table || HOURS.clinic;
    for (var i = 0; i < 8; i++) {
      var d = (now.day + i) % 7;
      var r = table[d];
      if (!r) continue;
      if (i === 0 && now.mins >= toMins(r[0])) continue;
      var when = i === 0 ? 'today' : i === 1 ? 'tomorrow' : DAY_NAMES[d];
      return 'Opens ' + when + ' at ' + fmt(r[0]);
    }
    return '';
  }

  /* Main clinic status (most pages) */
  function computeStatus() {
    var now = sydneyNow();
    var c = HOURS.clinic[now.day];
    if (inRange(c, now.mins)) {
      return { cls: 'is-open', label: 'Open now', detail: 'Clinic open until ' + fmt(c[1]) + ' today' };
    }
    return { cls: 'is-closed', label: 'Closed now', detail: nextOpening(now) };
  }

  /* After-hours service status (After Hours page, data-scope="ah") */
  function computeAhStatus() {
    var now = sydneyNow();
    var a = HOURS.afterHours[now.day];
    if (inRange(a, now.mins)) {
      return { cls: 'is-open', label: 'After-hours doctor available now', detail: 'Running until ' + fmt(a[1]) + ' tonight' };
    }
    return { cls: 'is-closed', label: 'After-hours service closed', detail: nextOpening(now, HOURS.afterHours).replace('Opens', 'Next session') };
  }

  function renderStatus() {
    var main = computeStatus(), ah = computeAhStatus();
    document.querySelectorAll('[data-status-pill]').forEach(function (el) {
      var s = el.getAttribute('data-scope') === 'ah' ? ah : main;
      el.classList.remove('is-open', 'is-after', 'is-closed');
      el.classList.add(s.cls);
      var label = el.querySelector('[data-status-label]');
      if (label) label.textContent = s.label;
    });
    document.querySelectorAll('[data-status-detail]').forEach(function (el) {
      el.textContent = (el.getAttribute('data-scope') === 'ah' ? ah : main).detail;
    });
  }
  if (document.querySelector('[data-status-pill]')) {
    renderStatus();
    setInterval(renderStatus, 60 * 1000);
  }

  /* Highlight today's row in any hours table */
  var today = sydneyNow().day;
  document.querySelectorAll('[data-days]').forEach(function (row) {
    var days = row.getAttribute('data-days').split(',').map(Number);
    if (days.indexOf(today) !== -1) row.classList.add('is-today');
  });

  /* ---------- Services filter + search ---------- */
  var svcList = document.querySelector('[data-svc-list]');
  if (svcList) {
    var chips = document.querySelectorAll('[data-filter]');
    var search = document.querySelector('[data-svc-search]');
    var empty = document.querySelector('[data-svc-empty]');
    var cards = svcList.querySelectorAll('.svc-card');
    var groups = svcList.querySelectorAll('[data-group]');
    var active = 'all';

    function apply() {
      var q = (search && search.value || '').trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (card) {
        var okCat = active === 'all' || card.getAttribute('data-cat') === active;
        var okText = !q || card.textContent.toLowerCase().indexOf(q) !== -1;
        card.hidden = !(okCat && okText);
        if (!card.hidden) shown++;
      });
      groups.forEach(function (g) {
        var any = g.querySelector('.svc-card:not([hidden])');
        g.hidden = !any;
      });
      if (empty) empty.hidden = shown !== 0;
    }
    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        active = chip.getAttribute('data-filter');
        chips.forEach(function (c) { c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); });
        apply();
      });
    });
    if (search) search.addEventListener('input', apply);
    var hash = (location.hash || '').replace('#', '');
    chips.forEach(function (c) { if (c.getAttribute('data-filter') === hash) c.click(); });
  }

  /* ---------- Booking chooser popup ----------
     Any link with data-book opens a dialog to pick HotDoc, HealthEngine or phone.
     Without JS (or old browsers) the link simply goes to HotDoc. */
  var bookDlg = document.getElementById('book-dialog');
  if (bookDlg && typeof bookDlg.showModal === 'function') {
    var lastTrigger = null;
    function closeBook() { bookDlg.close(); }
    document.querySelectorAll('[data-book]').forEach(function (a) {
      a.setAttribute('aria-haspopup', 'dialog');
      a.addEventListener('click', function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.button === 1) return;
        e.preventDefault();
        lastTrigger = a;
        if (header) { header.classList.remove('menu-open'); if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false'); }
        bookDlg.showModal();
        document.body.classList.add('bd-lock');
      });
    });
    bookDlg.addEventListener('close', function () {
      document.body.classList.remove('bd-lock');
      if (lastTrigger) lastTrigger.focus();
    });
    bookDlg.querySelectorAll('[data-book-close]').forEach(function (b) { b.addEventListener('click', closeBook); });
    bookDlg.addEventListener('click', function (e) { if (e.target === bookDlg) closeBook(); });
    bookDlg.querySelectorAll('.bd-option').forEach(function (o) { o.addEventListener('click', function () { setTimeout(closeBook, 50); }); });
  }

  /* ---------- Videos: play only when on screen, respect reduced motion ---------- */
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var saveData = navigator.connection && navigator.connection.saveData;
  document.querySelectorAll('[data-autoplay-video]').forEach(function (v) {
    var wrap = v.parentElement;
    var btn = wrap.querySelector('[data-video-toggle]');
    var userPaused = reduceMotion || saveData;
    function loadSrc() {
      v.querySelectorAll('source[data-src]').forEach(function (src) { src.src = src.getAttribute('data-src'); src.removeAttribute('data-src'); });
      v.load();
    }
    function sync() {
      if (!btn) return;
      btn.setAttribute('aria-pressed', v.paused ? 'true' : 'false');
      btn.setAttribute('aria-label', v.paused ? 'Play video' : 'Pause video');
    }
    function tryPlay() { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
    v.addEventListener('play', sync);
    v.addEventListener('pause', sync);
    if (userPaused) { v.removeAttribute('autoplay'); v.pause(); }
    if (btn) btn.addEventListener('click', function () {
      if (v.hasAttribute('data-lazy-video')) { v.removeAttribute('data-lazy-video'); loadSrc(); }
      if (v.paused) { userPaused = false; tryPlay(); } else { userPaused = true; v.pause(); }
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) {
            if (v.hasAttribute('data-lazy-video') && !userPaused) { v.removeAttribute('data-lazy-video'); loadSrc(); }
            if (!userPaused) tryPlay();
          } else if (!v.paused) { v.pause(); }
        });
      }, { threshold: 0.25 }).observe(v);
    } else if (!userPaused) {
      if (v.hasAttribute('data-lazy-video')) loadSrc();
      tryPlay();
    }
    sync();
  });

  /* ---------- Scroll reveal (homepage) ---------- */
  if (document.querySelector('.hero') && 'IntersectionObserver' in window && !reduceMotion) {
    var targets = document.querySelectorAll('main .section-head, main .section .split > div:not([data-reveal]), main .grid > .card, main .quick-tile, main .badge-row, main .band, main .faq-item, main details, main .stat, main .marquee-wrap');
    targets.forEach(function (el) {
      if (!el.hasAttribute('data-reveal')) el.setAttribute('data-reveal', '');
      var sibs = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
      if (el.matches('.card, .quick-tile, details, .faq-item, .stat')) el.style.setProperty('--d', (Math.min(sibs, 6) * 0.08) + 's');
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        var el = e.target;
        el.classList.add('is-in');
        io.unobserve(el);
        /* once revealed, hand the element back to its normal hover styles */
        setTimeout(function () { el.removeAttribute('data-reveal'); el.classList.remove('is-in'); el.style.removeProperty('--d'); }, 1300);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    document.querySelectorAll('[data-reveal]').forEach(function (el) { io.observe(el); });
  } else {
    document.querySelectorAll('[data-reveal]').forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------- Count-up numbers ---------- */
  var counters = document.querySelectorAll('[data-count]');
  if (counters.length && 'IntersectionObserver' in window && !reduceMotion) {
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        cio.unobserve(e.target);
        var el = e.target, end = +el.getAttribute('data-count'), suf = el.getAttribute('data-suffix') || '', t0 = null;
        function step(t) {
          if (!t0) t0 = t;
          var k = Math.min((t - t0) / 1400, 1), eased = 1 - Math.pow(1 - k, 3);
          el.textContent = Math.round(end * eased) + suf;
          if (k < 1) requestAnimationFrame(step);
        }
        el.textContent = '0' + suf;
        requestAnimationFrame(step);
      });
    }, { threshold: 0.6 });
    counters.forEach(function (c) { cio.observe(c); });
  }

  /* ---------- Card spotlight follows the mouse ---------- */
  if (window.matchMedia && window.matchMedia('(hover: hover)').matches) {
    document.addEventListener('pointermove', function (e) {
      var card = e.target.closest && e.target.closest('.section .card');
      if (!card) return;
      var r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }

  /* ---------- Footer year ---------- */
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
