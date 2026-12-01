(() => {
  const nav = document.getElementById('nav');
  let solid = null;
  const check = () => { const s = scrollY > 40; if (s !== solid) { solid = s; nav.classList.toggle('solid', s); } };
  addEventListener('scroll', check, { passive: true }); check();

  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: 0.15 });
  document.querySelectorAll('.reveal').forEach((el, i) => {
    el.style.transitionDelay = (i % 4) * 80 + 'ms';
    io.observe(el);
  });

  const form = document.getElementById('form');
  if (form) {
    const email = document.getElementById('email');
    const agree = document.getElementById('agree'), sendBtn = form.querySelector('button');
    if (agree) { const sync = () => { sendBtn.disabled = !agree.checked; }; agree.addEventListener('change', sync); sync(); }
    // buy mode (Wayl): on while testing only with ?buy=1 in the address
    const buyMode = /[?&]buy=1/.test(location.search) || form.hasAttribute('data-buy');
    if (buyMode) { sendBtn.textContent = 'Invest now'; form.classList.add('paying'); }
    form.addEventListener('submit', e => {
      e.preventDefault();
      if (buyMode) {
        if (agree && !agree.checked) { agree.focus(); return; }
        sendBtn.disabled = true; sendBtn.textContent = 'Opening payment...';
        fetch('/api/buy', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ book: location.pathname.replace(/[^a-z]/g, '') || 'product', agree: true }) })
          .then(r => r.json()).then(d => { if (!d.url) throw 0; location.href = d.url; })
          .catch(() => { sendBtn.disabled = false; sendBtn.textContent = 'Try again'; });
        return;
      }
      const v = email.value.trim().toLowerCase();
      const hp = document.getElementById('hp');
      if (hp && hp.value) return;
      if (agree && !agree.checked) { agree.focus(); return; }       // must accept the no-refund terms                                   // bots fill the hidden field
      if (!v || v.length > 254 || !/^[^\s@<>()"']+@[^\s@<>()"']+\.[a-z]{2,}$/.test(v) || !email.checkValidity()) { email.focus(); return; }
      let last = 0; try { last = +(localStorage.getItem('bazz-sent') || 0); } catch (e) {}
      if (Date.now() - last < 60000) { return; }                   // one signup a minute per browser
      try { localStorage.setItem('bazz-sent', Date.now()); } catch (e) {}
      const btn = form.querySelector('button'); btn.disabled = true; btn.textContent = 'Sending...';
      fetch('https://formsubmit.co/ajax/info@bazzbooks.store', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({ email: v, product: document.title.split('|')[0].trim().slice(0, 80), _subject: 'New ebook waitlist signup', _template: 'table', _captcha: 'false' })
      }).then(r => { if (!r.ok) throw 0; form.classList.add('sent'); btn.textContent = 'Done'; })
        .catch(() => { btn.disabled = false; btn.textContent = 'Try again'; });
    });
  }
})();
