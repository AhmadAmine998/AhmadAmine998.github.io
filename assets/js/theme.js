(() => {
  'use strict';
  // Runs in <head>, before paint, so the stored theme applies without a flash. The toggle itself is wired in site.js.
  document.documentElement.classList.add('js');
  try {
    const stored = localStorage.getItem('theme');
    if (stored === 'dark' || stored === 'light') document.documentElement.dataset.theme = stored;
  } catch (e) { /* storage unavailable: follow the system theme */ }
})();
