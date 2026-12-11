/* Light/dark mode (Banks, 2026-12-11). Loaded in <head> without defer so the
   right theme is set before first paint; the CSP allows only same-site
   scripts, so this cannot be an inline snippet in base.html.
   Opens matching the visitor's system setting; the header toggle overrides
   it and the choice is remembered in localStorage. */
(function () {
  var KEY = 'bcn-theme';
  var root = document.documentElement;
  var media = window.matchMedia('(prefers-color-scheme: dark)');

  function stored() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function apply(dark) {
    root.classList.toggle('dark', dark);
    var meta = document.getElementById('theme-color');
    if (meta) meta.setAttribute('content', dark ? '#0b2c4a' : '#1f7b44');
    document.querySelectorAll('[data-theme-toggle]').forEach(function (btn) {
      btn.setAttribute('aria-pressed', dark ? 'true' : 'false');
    });
  }

  var choice = stored();
  apply(choice ? choice === 'dark' : media.matches);

  /* Follow later system changes until the visitor picks for themselves. */
  media.addEventListener('change', function (event) {
    if (!stored()) apply(event.matches);
  });

  document.addEventListener('DOMContentLoaded', function () {
    apply(root.classList.contains('dark'));
    document.querySelectorAll('[data-theme-toggle]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var dark = !root.classList.contains('dark');
        try { localStorage.setItem(KEY, dark ? 'dark' : 'light'); } catch (e) {}
        apply(dark);
      });
    });
  });
})();
