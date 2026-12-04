/* Runs synchronously in <head>, before first paint, so the page never
   flashes the wrong theme. */
(function () {
  var root = document.documentElement;

  function apply(theme) {
    root.setAttribute('data-theme', theme);
  }

  var stored = null;
  try { stored = localStorage.getItem('theme'); } catch (e) { /* private mode */ }

  if (stored === 'light' || stored === 'dark') {
    apply(stored);
  } else if (window.matchMedia &&
             window.matchMedia('(prefers-color-scheme: dark)').matches) {
    apply('dark');
  } else {
    apply('light');
  }

  /* Follow the OS while the visitor has made no explicit choice. */
  if (!stored && window.matchMedia) {
    var mq = window.matchMedia('(prefers-color-scheme: dark)');
    var onChange = function (e) { apply(e.matches ? 'dark' : 'light'); };
    if (mq.addEventListener) { mq.addEventListener('change', onChange); }
    else if (mq.addListener) { mq.addListener(onChange); }
  }

  document.addEventListener('DOMContentLoaded', function () {
    var button = document.querySelector('.toggle');
    if (!button) { return; }
    button.addEventListener('click', function () {
      var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      apply(next);
      try { localStorage.setItem('theme', next); } catch (e) { /* ignore */ }
    });
  });
})();
