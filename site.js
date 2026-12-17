/* 面试刷题板 · 页面交互
   仅使用本地数据与原生 API，无外部请求。 */
(function () {
  'use strict';
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- scroll progress ---------- */
  var progress = $('#scroll-progress');
  var tick = false;
  function drawProgress() {
    tick = false;
    if (!progress) return;
    var h = document.documentElement.scrollHeight - window.innerHeight;
    var p = h > 0 ? Math.min(1, Math.max(0, window.scrollY / h)) : 0;
    progress.style.transform = 'scaleX(' + p.toFixed(4) + ')';
  }
  function onScroll() {
    if (!tick) { tick = true; window.requestAnimationFrame(drawProgress); }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  drawProgress();

  /* ---------- reveal on scroll ---------- */
  var reveals = $$('.reveal');
  function revealAll() { reveals.forEach(function (el) { el.classList.add('in-view'); }); }
  if (reduceMotion || !('IntersectionObserver' in window)) {
    revealAll();
  } else {
    var revealObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in-view');
          revealObs.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -6% 0px' });
    reveals.forEach(function (el) { revealObs.observe(el); });
    /* 已经在首屏的块立即显示，避免首屏空白 */
    window.requestAnimationFrame(function () {
      reveals.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.top < window.innerHeight * 0.92 && r.bottom > 0) el.classList.add('in-view');
      });
    });
  }

  /* ---------- hero counters ---------- */
  function animateCount(el) {
    var target = parseInt(el.getAttribute('data-count'), 10) || 0;
    if (reduceMotion || target === 0) { el.textContent = String(target); return; }
    var start = null, dur = 650;
    function step(ts) {
      if (start === null) start = ts;
      var p = Math.min(1, (ts - start) / dur);
      var eased = 1 - Math.pow(1 - p, 3);
      el.textContent = String(Math.round(target * eased));
      if (p < 1) window.requestAnimationFrame(step); else el.textContent = String(target);
    }
    window.requestAnimationFrame(step);
  }
  var statBlock = $('.hero-stats');
  if (statBlock && 'IntersectionObserver' in window && !reduceMotion) {
    var countObs = new IntersectionObserver(function (entries) {
      if (entries[0].isIntersecting) {
        $$('[data-count]', statBlock).forEach(animateCount);
        countObs.disconnect();
      }
    }, { threshold: 0.35 });
    countObs.observe(statBlock);
  }

  /* ---------- mobile menu ---------- */
  var menuBtn = $('#menu-btn'), menu = $('#mobile-menu');
  function setMenu(open) {
    if (!menuBtn || !menu) return;
    menu.hidden = !open;
    menu.classList.toggle('open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.textContent = open ? '关闭' : '菜单';
  }
  if (menuBtn && menu) {
    menuBtn.addEventListener('click', function () { setMenu(menu.hidden); });
    $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !menu.hidden) { setMenu(false); menuBtn.focus(); }
    });
    document.addEventListener('click', function (e) {
      if (!menu.hidden && !e.target.closest('#site-nav')) setMenu(false);
    });
    window.addEventListener('resize', function () { if (window.innerWidth > 960 && !menu.hidden) setMenu(false); });
  }

  /* ---------- nav active link ---------- */
  var navLinks = $$('.nav-links a');
  var sectionIds = ['tool', 'modes', 'bank', 'brief', 'github', 'design', 'proof'];
  var sections = sectionIds.map(function (id) { return document.getElementById(id); }).filter(Boolean);
  function setActive(id) {
    navLinks.forEach(function (a) {
      var on = a.getAttribute('href') === '#' + id;
      a.classList.toggle('active', on);
      if (on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
    });
  }
  if ('IntersectionObserver' in window && sections.length) {
    var navObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) { if (entry.isIntersecting) setActive(entry.target.id); });
    }, { rootMargin: '-42% 0px -52% 0px', threshold: 0 });
    sections.forEach(function (s) { navObs.observe(s); });
  }

  /* ---------- hero pointer tilt + spotlight ---------- */
  var heroStage = $('.hero-stage'), heroTilt = $('#hero-tilt'), heroSlide = $('#hero-slide');
  var finePointer = window.matchMedia && window.matchMedia('(pointer: fine)').matches;
  if (heroStage && heroTilt && heroSlide && finePointer && !reduceMotion) {
    var raf = null, pending = null;
    heroStage.addEventListener('pointermove', function (e) {
      pending = e;
      if (raf) return;
      raf = window.requestAnimationFrame(function () {
        raf = null;
        var ev = pending; if (!ev) return;
        var r = heroStage.getBoundingClientRect();
        var px = Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width));
        var py = Math.min(1, Math.max(0, (ev.clientY - r.top) / r.height));
        heroSlide.style.setProperty('--mx', (px * 100).toFixed(1) + '%');
        heroSlide.style.setProperty('--my', (py * 100).toFixed(1) + '%');
        var rx = (0.5 - py) * 4.5, ry = (px - 0.5) * 5.5;
        heroTilt.style.transitionDuration = '140ms';
        heroTilt.style.transform = 'rotateX(' + rx.toFixed(2) + 'deg) rotateY(' + ry.toFixed(2) + 'deg)';
      });
    });
    heroStage.addEventListener('pointerleave', function () {
      heroTilt.style.transitionDuration = '';
      heroTilt.style.transform = '';
      heroSlide.style.removeProperty('--mx');
      heroSlide.style.removeProperty('--my');
    });
  }

  /* ---------- tab helper ---------- */
  function wireTabs(tabSelector, panelAttr, activate) {
    var tabs = $$(tabSelector);
    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { activate(tab); });
      tab.addEventListener('keydown', function (e) {
        var j = null;
        if (e.key === 'ArrowRight') j = (i + 1) % tabs.length;
        else if (e.key === 'ArrowLeft') j = (i - 1 + tabs.length) % tabs.length;
        else if (e.key === 'Home') j = 0;
        else if (e.key === 'End') j = tabs.length - 1;
        if (j != null) { e.preventDefault(); tabs[j].focus(); activate(tabs[j]); }
      });
    });
  }
  function showTab(tabs, tab) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      var panel = document.getElementById(t.getAttribute('aria-controls'));
      if (panel) panel.hidden = !on;
    });
  }

  /* ---------- mode tabs ---------- */
  var modeTabs = $$('.mode-tabs [role="tab"]');
  if (modeTabs.length) {
    wireTabs('.mode-tabs [role="tab"]', 'mode', function (tab) { showTab(modeTabs, tab); });
  }

  /* ---------- proof tabs ---------- */
  var proofTabs = $$('.proof-tabs [role="tab"]');
  var proofPanelIds = ['verify', 'principles', 'scale', 'risks', 'models', 'rounds'];
  function openProof(id) {
    var tab = proofTabs.filter(function (t) { return t.getAttribute('data-proof-tab') === id; })[0];
    if (tab) showTab(proofTabs, tab);
  }
  if (proofTabs.length) {
    wireTabs('.proof-tabs [role="tab"]', 'proof', function (tab) { showTab(proofTabs, tab); });
    function syncHash() {
      var h = (location.hash || '').replace('#', '');
      if (proofPanelIds.indexOf(h) < 0) return;
      var panel = document.getElementById(h);
      var wasHidden = panel && panel.hidden;
      openProof(h);
      if (wasHidden) window.requestAnimationFrame(function () { if (panel) panel.scrollIntoView({ block: 'start' }); });
    }
    syncHash();
    window.addEventListener('hashchange', syncHash);
  }

  /* ---------- repo filters ---------- */
  var repoButtons = $$('[data-repo-filter]');
  var repoRows = $$('#repo-list .repo-row');
  var repoCount = $('#repo-count');
  function applyRepoFilter(value) {
    var shown = 0;
    repoRows.forEach(function (row) {
      var on = value === 'all' || row.getAttribute('data-status') === value;
      row.hidden = !on;
      if (on) shown++;
    });
    repoButtons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-repo-filter') === value)); });
    if (repoCount) repoCount.textContent = '显示 ' + shown + ' / ' + repoRows.length;
  }
  repoButtons.forEach(function (btn) {
    btn.addEventListener('click', function () { applyRepoFilter(btn.getAttribute('data-repo-filter')); });
  });

  /* ---------- design filters ---------- */
  var designButtons = $$('[data-design-filter]');
  var designTiles = $$('#design-grid .design-tile');
  var designCount = $('#design-count');
  var designEmpty = $('#design-empty');
  function applyDesignFilter(value) {
    var shown = 0;
    designTiles.forEach(function (tile) {
      var on = value === 'all' || tile.getAttribute('data-cat') === value;
      tile.hidden = !on;
      if (on) shown++;
    });
    designButtons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-design-filter') === value)); });
    if (designCount) designCount.textContent = '显示 ' + shown + ' / ' + designTiles.length;
    if (designEmpty) designEmpty.hidden = shown !== 0;
  }
  designButtons.forEach(function (btn) {
    btn.addEventListener('click', function () { applyDesignFilter(btn.getAttribute('data-design-filter')); });
  });
})();
