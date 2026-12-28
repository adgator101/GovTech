/* Landing page: only the dark mode button, with the same storage key as the rest of the site. */
(function () {
  'use strict';
  var root = document.documentElement, tb = document.querySelector('.theme-btn');
  root.classList.add('js');
  if (!tb) return;
  function dark() {
    var t = root.getAttribute('data-theme');
    return t ? t === 'dark' : (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches);
  }
  tb.setAttribute('aria-pressed', dark() ? 'true' : 'false');
  tb.addEventListener('click', function () {
    var next = dark() ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    tb.setAttribute('aria-pressed', next === 'dark' ? 'true' : 'false');
    try { localStorage.setItem('gtn-theme', next); } catch (e) {}
  });
})();
