(() => {
  const root = document.documentElement;
  const themeButton = document.querySelector('.theme-toggle');
  try {
    const stored = localStorage.getItem('sunday-awine-theme');
    if (stored === 'dark' || stored === 'light') root.dataset.theme = stored;
  } catch (_) {}
  themeButton?.addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    try { localStorage.setItem('sunday-awine-theme', next); } catch (_) {}
  });

  const menu = document.querySelector('.menu-toggle');
  const nav = document.getElementById('site-nav');
  menu?.addEventListener('click', () => {
    const opened = nav.classList.toggle('open');
    menu.setAttribute('aria-expanded', String(opened));
    menu.setAttribute('aria-label', opened ? 'Close menu' : 'Open menu');
  });
  nav?.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
    nav.classList.remove('open');
    menu?.setAttribute('aria-expanded', 'false');
  }));

  // Fallback artwork remains until the optional real photograph has loaded successfully.
  const photo = document.querySelector('[data-profile-photo]');
  if (photo) {
    const candidate = new Image();
    candidate.onload = () => { photo.src = candidate.src; photo.alt = 'Sunday Awine'; };
    candidate.src = photo.getAttribute('data-profile-photo');
  }

  const search = document.querySelector('[data-search-input]');
  const filters = Array.from(document.querySelectorAll('.filter-btn'));
  const items = Array.from(document.querySelectorAll('.filter-list [data-kind]'));
  const empty = document.querySelector('.empty-message');
  if (items.length) {
    let kind = 'all';
    const run = () => {
      const query = (search?.value || '').trim().toLowerCase();
      let visible = 0;
      items.forEach(el => {
        const matches = (kind === 'all' || el.dataset.kind === kind) && (!query || (el.dataset.search || '').includes(query));
        el.hidden = !matches;
        if (matches) visible++;
      });
      if (empty) empty.hidden = visible !== 0;
    };
    filters.forEach(button => button.addEventListener('click', () => {
      kind = button.dataset.filter;
      filters.forEach(b => { const selected = b === button; b.classList.toggle('active', selected); b.setAttribute('aria-pressed', String(selected)); });
      run();
    }));
    search?.addEventListener('input', run);
    run();
  }
})();
