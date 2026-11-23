(() => {
  'use strict';
  const root = document.documentElement;

  // Theme toggle. Explicit choice is stored; "system" is the absence of a choice.
  const toggle = document.getElementById('theme-toggle');
  if (toggle) {
    const systemDark = window.matchMedia('(prefers-color-scheme: dark)');
    const current = () => root.dataset.theme || (systemDark.matches ? 'dark' : 'light');
    const label = () => { toggle.setAttribute('aria-label', current() === 'dark' ? 'Switch to the light theme' : 'Switch to the dark theme'); };
    toggle.addEventListener('click', () => {
      const next = current() === 'dark' ? 'light' : 'dark';
      root.dataset.theme = next;
      try { localStorage.setItem('theme', next); } catch (e) { /* ignore */ }
      label();
    });
    label();
  }

  // Header border once the page has scrolled.
  const header = document.querySelector('.site-header');
  if (header) {
    const update = () => header.classList.toggle('scrolled', window.scrollY > 8);
    update();
    window.addEventListener('scroll', update, { passive: true });
  }

  // Close the mobile menu after a choice.
  const menu = document.querySelector('details.menu');
  if (menu) menu.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => { menu.open = false; }));
})();
