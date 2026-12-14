// Preparation checklist on the before-you-arrive page (SEO remediation, Banks 2026-12-14).
// Ticks are kept in this browser only (localStorage): nothing is sent to BCN, no account, no tracking.
// Without this script the checklist still reads and ticks by hand, and the plain-text copy is on the page.
(function () {
  var box = document.querySelector('[data-checklist]');
  if (!box) return;
  var KEY = 'bcn-before-you-arrive-checklist';
  var items = Array.prototype.slice.call(box.querySelectorAll('[data-checklist-item]'));
  var progress = box.querySelector('[data-checklist-progress]');
  var copyBtn = box.querySelector('[data-checklist-copy]');
  var status = box.querySelector('[data-checklist-status]');
  var plainText = box.querySelector('[data-checklist-text]');

  function load() {
    try { return JSON.parse(window.localStorage.getItem(KEY)) || {}; } catch (e) { return {}; }
  }
  function save(state) {
    try { window.localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* private mode: ticks last for this visit */ }
  }
  function showProgress() {
    var done = items.filter(function (i) { return i.checked; }).length;
    progress.textContent = done + ' of ' + items.length + ' done';
    progress.classList.remove('hidden');
  }

  var state = load();
  items.forEach(function (item) {
    item.checked = !!state[item.id];
    item.addEventListener('change', function () {
      state[item.id] = item.checked;
      save(state);
      showProgress();
    });
  });
  showProgress();

  // Copy with the visitor's own ticks filled in, from the plain text already on the page
  copyBtn.classList.remove('hidden');
  copyBtn.classList.add('inline-flex');
  copyBtn.addEventListener('click', function () {
    var lines = plainText.textContent.split('\n');
    var n = 0;
    var text = lines.map(function (line) {
      if (line.indexOf('[ ]') === 0) {
        var item = items[n++];
        return (item && item.checked ? '[x]' : '[ ]') + line.slice(3);
      }
      return line;
    }).join('\n');
    var done = function () {
      status.textContent = 'Checklist copied';
      setTimeout(function () { status.textContent = ''; }, 3000);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, function () { window.prompt('Copy your checklist:', text); });
    } else {
      window.prompt('Copy your checklist:', text);
    }
  });
})();
