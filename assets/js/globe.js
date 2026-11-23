// Journey: show the globe of the entry nearest the upper third of the viewport.
(function () {
  const stack = document.querySelector('.globe-stack');
  const items = Array.from(document.querySelectorAll('.tl-item[data-globe]'));
  if (!stack || !items.length) return;
  const frames = Array.from(stack.querySelectorAll('.globe-frame'));
  const place = document.querySelector('.globe-place');
  const date = document.querySelector('.globe-date');
  let current = null;
  const activate = (li) => {
    if (li === current) return;
    current = li;
    stack.classList.add('has-active');
    frames.forEach((f) => f.classList.toggle('is-active', f.dataset.globe === li.dataset.globe));
    if (place) place.textContent = li.dataset.location;
    if (date) date.textContent = li.dataset.date;
  };
  let ticking = false;
  const pick = () => {
    ticking = false;
    const anchor = window.innerHeight * 0.35;
    let best = null, bestDistance = Infinity;
    items.forEach((li) => {
      const r = li.getBoundingClientRect();
      const d = r.top <= anchor && r.bottom >= anchor ? 0 : Math.min(Math.abs(r.top - anchor), Math.abs(r.bottom - anchor));
      if (d < bestDistance) { bestDistance = d; best = li; }
    });
    if (best) activate(best);
  };
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(pick); } };
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  pick();
})();
