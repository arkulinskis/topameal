/* For screenshots of member pages: a fresh account with an allergy lock, an open vote with one vote in it and a shopped
   week. Resolves to window.SEED = {page name: address}. */
(async function () {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const vis = (e) => !!e && e.offsetParent !== null;
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  async function page(address, ready) {
    window.UI_READY = false; location.hash = address;
    await until(() => window.UI_READY && ready(), address, 60000);
  }
  async function press(sel, text) {
    const b = await until(() => $$(sel).find((x) => vis(x) && !x.disabled && x.textContent.includes(text)), sel + ' ' + text);
    b.click();
  }
  try {
    if (location.hash !== '#auth/signup') window.UI_READY = false;
    location.hash = '#auth/signup';
    await until(() => window.UI_READY && $$('.au-card input').length >= 3, 'sign-up');
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]');
    type(inputs[0], 'Sam Rivera'); type(inputs[1], 'shots' + Date.now() + '@example.com'); type(inputs[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
    $$('.anvil-role-btn-block button').find((b) => /Create account/.test(b.textContent)).click();
    await until(() => location.hash === '#home' && window.UI_READY, 'home', 60000);
    await press('.wk-assume button', "That's right");
    await page('#lock', () => $$('.anvil-role-kc-chip button').length > 10);
    await press('.anvil-role-kc-chip button', 'Sesame');
    type($('.tn-two input'), 'Noah');
    await press('.tn-act button', 'Lock it');
    await until(() => $$('.tn-line').some((l) => /Sesame/.test(l.textContent)), 'the lock');
    await page('#votes', () => vis($('.tn-act button')));
    await press('.tn-act button', 'Ask the family');
    const vote = await until(() => { const a = $('a[href^="#vote/"]'); return vis(a) && a.getAttribute('href'); }, 'the vote link');
    await page(vote, () => $$('.tn-vote').length > 2);
    $$('.tn-vote')[0].click(); $$('.tn-vote')[2].click();
    await press('.tn-bar button', 'These two');
    await until(() => vis($('.tn-thanks')), 'the vote');
    await page('#list', () => $$('.sl-item').length > 5);
    await press('.sl-done button', "I've done the shopping");
    const cook = await until(() => location.hash === '#home' && window.UI_READY && vis($('.tn-tonight')) && $('.tn-tonight a[href^="#cook/"]').getAttribute('href'), 'tonight', 60000);
    window.SEED = { home: '#home', cook: cook, vote: vote };
    return window.SEED;
  } catch (e) {
    return { error: String(e && e.message || e) };
  }
})();
