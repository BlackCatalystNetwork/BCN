/* Display preferences. Local to this origin; no account data or network requests.
   Keep this file identical in the website and career app. */
(function () {
  'use strict';
  var KEY = 'bcn-display-v1';
  var root = document.documentElement;
  var media = window.matchMedia('(prefers-color-scheme: dark)');
  var defaults = { theme: 'system', text: 'standard', contrast: false, motion: false };
  function normalize(value) {
    value = value && typeof value === 'object' ? value : {};
    return {
      theme: ['system', 'light', 'dark'].includes(value.theme) ? value.theme : defaults.theme,
      text: ['standard', 'large', 'extra'].includes(value.text) ? value.text : defaults.text,
      contrast: value.contrast === true,
      motion: value.motion === true
    };
  }
  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (raw) return normalize(JSON.parse(raw));
      var previous = localStorage.getItem('bcn-theme');
      if (previous === 'light' || previous === 'dark') return normalize({ theme: previous });
    } catch (error) { /* unavailable storage: use default for this page */ }
    return normalize(defaults);
  }
  var prefs = load();
  function apply() {
    var dark = prefs.theme === 'dark' || (prefs.theme === 'system' && media.matches);
    root.classList.toggle('dark', dark);
    root.dataset.textSize = prefs.text;
    root.dataset.highContrast = String(prefs.contrast);
    root.dataset.reduceMotion = String(prefs.motion);
    var meta = document.getElementById('theme-color');
    if (meta) meta.setAttribute('content', dark ? '#0b2c4a' : '#1f7b44');
    document.querySelectorAll('[data-theme-toggle]').forEach(function (button) {
      button.setAttribute('aria-pressed', String(dark));
      button.setAttribute('aria-label', 'Dark mode');
    });
    document.querySelectorAll('[data-display-field]').forEach(function (control) {
      var field = control.dataset.displayField;
      if (control.type === 'checkbox') control.checked = prefs[field];
      else control.value = prefs[field];
    });
  }
  function save() {
    try {
      localStorage.setItem(KEY, JSON.stringify(prefs));
      localStorage.removeItem('bcn-theme');
    } catch (error) { /* preferences still apply for this page */ }
    apply();
  }
  apply();
  var systemChanged = function () { if (prefs.theme === 'system') apply(); };
  if (media.addEventListener) media.addEventListener('change', systemChanged);
  else if (media.addListener) media.addListener(systemChanged);
  window.addEventListener('storage', function (event) {
    if (event.key === KEY || event.key === null) { prefs = load(); apply(); }
  });
  document.addEventListener('DOMContentLoaded', function () {
    apply();
    document.querySelectorAll('[data-display-fields]').forEach(function (fieldSet) { fieldSet.disabled = false; });
    document.querySelectorAll('[data-display-field]').forEach(function (control) {
      control.addEventListener('change', function () {
        var field = control.dataset.displayField;
        var next = Object.assign({}, prefs);
        next[field] = control.type === 'checkbox' ? control.checked : control.value;
        prefs = normalize(next);
        save();
      });
    });
    document.querySelectorAll('[data-display-reset]').forEach(function (button) {
      button.addEventListener('click', function () { prefs = normalize(defaults); save(); });
    });
    document.querySelectorAll('[data-theme-toggle]').forEach(function (button) {
      button.addEventListener('click', function () {
        prefs.theme = root.classList.contains('dark') ? 'light' : 'dark';
        save();
      });
    });
    var panel = document.getElementById('display-preferences');
    if (panel) {
      document.querySelectorAll('[data-open-display]').forEach(function (link) {
        link.addEventListener('click', function (event) {
          event.preventDefault();
          var menu = link.closest('details');
          if (menu) menu.open = false;
          panel.open = true;
          panel.querySelector('summary').focus();
          panel.scrollIntoView({ block: 'start', behavior: 'auto' });
        });
      });
      if (window.location.hash === '#display-preferences') panel.open = true;
    }
  });
})();
