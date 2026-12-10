// Header menus (templates/base.html) close on a tap outside them or on Escape.
// A file, not an inline script, for the Content-Security-Policy (core/middleware.py).
document.addEventListener('click', function (e) {
  document.querySelectorAll('details[data-menu][open]').forEach(function (d) { if (!d.contains(e.target)) d.open = false; });
});
document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape') document.querySelectorAll('details[data-menu][open]').forEach(function (d) { d.open = false; });
});
// Keep aria-expanded in step with each menu, so assistive tech knows its state.
// The toggle event also fires when a menu is closed from the handlers above.
document.querySelectorAll('details[data-menu]').forEach(function (d) {
  d.addEventListener('toggle', function () {
    var s = d.querySelector('summary');
    if (s) s.setAttribute('aria-expanded', d.open ? 'true' : 'false');
  });
});
