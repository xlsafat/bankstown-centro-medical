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
    afterHours: {}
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

  function nextOpening(now) {
    for (var i = 0; i < 8; i++) {
      var d = (now.day + i) % 7;
      var r = HOURS.clinic[d];
      if (!r) continue;
      if (i === 0 && now.mins >= toMins(r[0])) continue;
      var when = i === 0 ? 'today' : i === 1 ? 'tomorrow' : DAY_NAMES[d];
      return 'Opens ' + when + ' at ' + fmt(r[0]);
    }
    return '';
  }

  function computeStatus() {
    var now = sydneyNow();
    var c = HOURS.clinic[now.day];
    var a = HOURS.afterHours[now.day];
    if (inRange(c, now.mins)) {
      return { cls: 'is-open', label: 'Open now', detail: 'Clinic open until ' + fmt(c[1]) + ' today' };
    }
    if (inRange(a, now.mins)) {
      return { cls: 'is-after', label: 'After-hours doctor available', detail: 'Our after-hours service runs until ' + fmt(a[1]) + ' tonight' };
    }
    var detail = nextOpening(now);
    if (a && now.mins < toMins(a[0]) && c && now.mins >= toMins(c[1])) {
      detail = 'After-hours service starts at ' + fmt(a[0]) + ' tonight';
    }
    return { cls: 'is-closed', label: 'Closed now', detail: detail };
  }

  function renderStatus() {
    var s = computeStatus();
    document.querySelectorAll('[data-status-pill]').forEach(function (el) {
      el.classList.remove('is-open', 'is-after', 'is-closed');
      el.classList.add(s.cls);
      var label = el.querySelector('[data-status-label]');
      if (label) label.textContent = s.label;
    });
    document.querySelectorAll('[data-status-detail]').forEach(function (el) { el.textContent = s.detail; });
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

  /* ---------- Footer year ---------- */
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
