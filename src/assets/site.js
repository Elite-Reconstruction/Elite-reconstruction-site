{
  const burger = document.getElementById('burger');
  const drawer = document.getElementById('drawer');
  if (burger && drawer) {
    burger.addEventListener('click', () => {
      const open = drawer.classList.toggle('open');
      burger.setAttribute('aria-expanded', String(open));
    });
  }

  // Before/after sliders
  document.querySelectorAll('.ba input[type=range]').forEach(r => {
    r.addEventListener('input', () => r.parentElement.style.setProperty('--pos', r.value + '%'));
  });

  // Gallery filters (#water, #fire … in the address preselects one)
  const chips = document.querySelectorAll('.filters button');
  if (chips.length) {
    const items = document.querySelectorAll('.gal .gitem');
    const empty = document.querySelector('.gempty');
    const apply = f => {
      let shown = 0;
      chips.forEach(c => c.setAttribute('aria-pressed', String(c.dataset.filter === f)));
      items.forEach(it => { const ok = f === 'all' || it.dataset.svc === f; it.hidden = !ok; if (ok) shown++; });
      if (empty) empty.hidden = shown > 0;
    };
    chips.forEach(c => c.addEventListener('click', () => apply(c.dataset.filter)));
    const want = location.hash.slice(1);
    if ([...chips].some(c => c.dataset.filter === want)) apply(want);
  }

  // Lightbox for single photos
  const lb = document.getElementById('lb');
  if (lb && lb.showModal) {
    const img = document.getElementById('lbimg'), cap = document.getElementById('lbcap');
    document.querySelectorAll('.gsingle').forEach(b => b.addEventListener('click', () => {
      img.src = b.dataset.full; img.alt = b.dataset.cap; cap.textContent = b.dataset.cap; lb.showModal();
    }));
    document.getElementById('lbclose').addEventListener('click', () => lb.close());
    lb.addEventListener('click', ev => { if (ev.target === lb) lb.close(); });
  }

  const preview = document.documentElement.hasAttribute('data-preview');

  document.querySelectorAll('form.lead').forEach(f => {
    f.addEventListener('submit', e => {
      const err = f.querySelector('.err');
      const name = f.elements['name'].value.trim();
      const phone = f.elements['phone'].value.replace(/\D/g, '');
      f.querySelectorAll('.fld').forEach(l => l.classList.remove('bad'));
      const bad = [];
      if (!name) bad.push(f.elements['name']);
      if (phone.length < 10) bad.push(f.elements['phone']);
      if (bad.length) {
        e.preventDefault();
        bad.forEach(i => i.closest('.fld').classList.add('bad'));
        err.textContent = 'Please add your name and a 10-digit phone number.';
        bad[0].focus();
        return;
      }
      if (preview) {
        // Preview has no form backend: go straight to the thank-you page.
        e.preventDefault();
        location.href = f.dataset.thanks;
      }
      // On Netlify the form posts normally and Netlify emails the lead.
    });
  });
}

// 3-stage gallery items: Before / During / After buttons
document.querySelectorAll('.stages').forEach(box => {
  box.querySelectorAll('.stage-btns button').forEach(b => b.addEventListener('click', () => {
    const k = b.dataset.stage;
    box.querySelectorAll('img.st').forEach(i => i.classList.toggle('on', i.dataset.stage === k));
    box.querySelectorAll('.stage-btns button').forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
  }));
});
