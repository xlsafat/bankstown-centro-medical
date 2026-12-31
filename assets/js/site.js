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

  var root = document.documentElement;

  /* ---------- Wording for the live parts, per page language ---------- */
  var WORDS = {
    en: {
      days: ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'],
      today: 'today', tomorrow: 'tomorrow',
      time: function (h, mm) { return (h % 12 || 12) + (mm ? ':' + mm : '') + ' ' + (h >= 12 ? 'pm' : 'am'); },
      opens: 'Opens {when} at {time}', nextSession: 'Next session {when} at {time}',
      open: 'Open now', closed: 'Closed now', openUntil: 'Clinic open until {time} today', openThenAh: 'Until {when}, then after hours until {time}', ahNow: 'After hours until {time} tonight',
      ahOpen: 'After-hours doctor available now', ahClosed: 'After-hours service closed', ahUntil: 'Running until {time} tonight',
      light: 'Switch to light mode', dark: 'Switch to dark mode', play: 'Play video', pause: 'Pause video'
    },
    ar: {
      days: ['يوم الأحد', 'يوم الاثنين', 'يوم الثلاثاء', 'يوم الأربعاء', 'يوم الخميس', 'يوم الجمعة', 'يوم السبت'],
      today: 'اليوم', tomorrow: 'غدًا',
      time: function (h, mm) { return (h % 12 || 12) + (mm ? ':' + mm : '') + ' ' + (h === 12 ? 'ظهرًا' : h > 12 ? 'مساءً' : 'صباحًا'); },
      opens: 'نفتح {when} الساعة {time}', nextSession: 'الفترة التالية {when} الساعة {time}',
      open: 'مفتوح الآن', closed: 'مغلق الآن', openUntil: 'العيادة مفتوحة اليوم حتى الساعة {time}', openThenAh: 'حتى {when}، ثم خارج ساعات الدوام حتى {time}', ahNow: 'خدمة خارج ساعات الدوام الليلة حتى {time}',
      ahOpen: 'طبيب خارج ساعات الدوام متاح الآن', ahClosed: 'خدمة خارج ساعات الدوام مغلقة', ahUntil: 'الخدمة مستمرة الليلة حتى الساعة {time}',
      light: 'التبديل إلى الوضع الفاتح', dark: 'التبديل إلى الوضع الداكن', play: 'تشغيل الفيديو', pause: 'إيقاف الفيديو مؤقتًا'
    },
    zh: {
      days: ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'],
      today: '今天', tomorrow: '明天',
      time: function (h, mm) { return (h < 12 ? '上午' : h === 12 ? '中午' : h < 18 ? '下午' : '晚上') + (h % 12 || 12) + (mm ? ':' + mm : '点'); },
      opens: '{when}{time}开门', nextSession: '下次应诊：{when}{time}',
      open: '营业中', closed: '已关门', openUntil: '诊所今天开放至{time}', openThenAh: '开放至{when}，之后非办公时间门诊至{time}', ahNow: '非办公时间门诊至{time}',
      ahOpen: '非办公时间医生正在应诊', ahClosed: '非办公时间门诊已关闭', ahUntil: '今晚应诊至{time}',
      light: '切换到浅色模式', dark: '切换到深色模式', play: '播放视频', pause: '暂停视频'
    }
  };
  var L = WORDS[(root.lang || 'en').split('-')[0]] || WORDS.en;
  function say(text, time, when) { return text.replace('{time}', time).replace('{when}', when || ''); }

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
      b.setAttribute('aria-label', dark ? L.light : L.dark);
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
    var m = toMins(s), mm = m % 60;
    return L.time(Math.floor(m / 60), mm ? (mm < 10 ? '0' : '') + mm : '');
  }
  function inRange(r, mins) { return r && mins >= toMins(r[0]) && mins < toMins(r[1]); }

  function nextOpening(now, table, text) {
    for (var i = 0; i < 8; i++) {
      var d = (now.day + i) % 7;
      var r = table[d];
      if (!r) continue;
      if (i === 0 && now.mins >= toMins(r[0])) continue;
      var when = i === 0 ? L.today : i === 1 ? L.tomorrow : L.days[d];
      return say(text, fmt(r[0]), when);
    }
    return '';
  }

  /* Main clinic status (most pages) */
  function computeStatus() {
    var now = sydneyNow();
    var c = HOURS.clinic[now.day];
    if (inRange(c, now.mins)) {
      var detail = say(L.openUntil, fmt(c[1]));
      var ah = HOURS.afterHours[now.day];
      if (ah && now.day >= 1 && now.day <= 5) { /* weekdays: normal hours, then after hours */
        detail = now.mins < toMins(ah[0]) ? say(L.openThenAh, fmt(c[1]), fmt(ah[0])) : say(L.ahNow, fmt(c[1]));
      }
      return { cls: 'is-open', label: L.open, detail: detail };
    }
    return { cls: 'is-closed', label: L.closed, detail: nextOpening(now, HOURS.clinic, L.opens) };
  }

  /* After-hours service status (After Hours page, data-scope="ah") */
  function computeAhStatus() {
    var now = sydneyNow();
    var a = HOURS.afterHours[now.day];
    if (inRange(a, now.mins)) {
      return { cls: 'is-open', label: L.ahOpen, detail: say(L.ahUntil, fmt(a[1])) };
    }
    return { cls: 'is-closed', label: L.ahClosed, detail: nextOpening(now, HOURS.afterHours, L.nextSession) };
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

  /* ---------- Welcome popup ----------
     Opens once per visit (until the browser tab is closed), on the first page seen. */
  var promo = document.getElementById('promo-dialog');
  if (promo && typeof promo.showModal === 'function') {
    var promoSeen;
    try { promoSeen = sessionStorage.getItem('bcmp-promo'); }
    catch (e) { promoSeen = document.referrer.indexOf(location.origin) === 0; }
    var closePromo = function () { promo.close(); };
    promo.addEventListener('close', function () {
      if (!bookDlg || !bookDlg.open) document.body.classList.remove('bd-lock');
    });
    promo.querySelectorAll('[data-promo-close], .promo-actions a').forEach(function (b) { b.addEventListener('click', closePromo); });
    promo.addEventListener('click', function (e) { if (e.target === promo) closePromo(); });
    if (!promoSeen) setTimeout(function () {
      if (bookDlg && bookDlg.open) return;
      if (header && header.classList.contains('menu-open')) return;
      promo.showModal();
      document.body.classList.add('bd-lock');
      try { sessionStorage.setItem('bcmp-promo', '1'); } catch (e) { /* private mode */ }
    }, 700);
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
      btn.setAttribute('aria-label', v.paused ? L.play : L.pause);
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
