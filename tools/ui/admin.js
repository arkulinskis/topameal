/* Admin pages (local App Server only: signs up the ADMIN_EMAILS address, which becomes admin there).
   Visits every tab, flips a user's Active switch twice, opens the demo-data confirm. Resolves to {ok, log}. */
(async function () {
  const log = [];
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const ok = (c, m) => { if (!c) throw new Error('FAILED: ' + m); log.push('ok   ' + m); };
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  async function page(hash, ready) {
    if (location.hash !== hash) window.UI_READY = false;
    location.hash = hash;
    await until(() => window.UI_READY && location.hash === hash && ready(), hash);
    await sleep(300);
  }
  try {
    await page('#auth', () => $$('.au-card input').length >= 2);
    const inputs = () => $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]').filter((i) => i.offsetParent);
    const pw = 'Hb-local-admin-Kq7-2026';
    type(inputs()[0], 'admin@example.com'); type(inputs()[1], pw);
    $$('.anvil-role-btn-block button').find((b) => /Sign in/.test(b.textContent)).click();
    await sleep(3000);
    if (location.hash !== '#home') {  // no account yet in this local database: create it
      $$('.ui-seg button').find((b) => /Create account/.test(b.textContent)).click();
      await sleep(500);
      const i = inputs(); type(i[0], 'Local Admin'); type(i[1], 'admin@example.com'); type(i[2], pw);
      const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
      $$('.anvil-role-btn-block button').find((b) => /Create account/.test(b.textContent)).click();
    }
    await until(() => location.hash === '#home' && window.UI_READY, 'signed in as admin', 40000);
    await page('#admin/overview', () => $$('.ad-stat').length >= 3);
    ok(/\d/.test($('.ad-stat').textContent), 'overview: the numbers');
    ok($('.anvil-role-avatar button') && (document.querySelector('.ui-menu a[href="#admin"]') || {}).offsetParent !== undefined, 'menu has the Admin link');
    await page('#admin/kitchen', () => $$('.ad-tp-row').length >= 10);
    ok(/\d/.test($('.ad-kitchen-stats').textContent) && $$('.ad-tp-row').length >= 10, 'kitchen: stats and every topper');
    // the sponsored slot: refused without allergens, saved switched off, shown with its label, gone again
    const press = async (sel, text) => (await until(() => $$(sel).find((b) => b.offsetParent && b.textContent.includes(text)), sel + ' ' + text)).click();
    await page('#admin/sponsor', () => $('.tn-sa .anvil-role-btn-primary button'));
    ok(/kitchen/.test($('.tn-sa').textContent), 'sponsor: how many kitchens cooked this week');
    const f = $$('.tn-sa input[type=text], .tn-sa input:not([type])');
    type(f[0], 'Test Sponsor'); type(f[1], 'Test sauce'); type(f[2], 'A made-up sauce for this test');
    type($('.tn-sa textarea'), 'Saucy test chicken\nover rice\nwith chicken thighs, broccoli\nFry the chicken until there is no pink left.\nStir in the sauce.');
    await press('.tn-sa button', 'Save');
    await until(() => /Tick the allergens/.test($('.tn-sa').textContent), 'refused without allergens');
    ok(true, 'sponsor: not without the allergens');
    await press('.tn-sa .anvil-role-kc-chip button', 'Soy');
    await press('.tn-sa button', 'Save');
    await until(() => /Test Sponsor \(off\)/.test($('.tn-sa').textContent), 'saved');
    await page('#ask', () => $$('.tn-row').length);
    ok(!$('.tn-sponsor') || !$('.tn-sponsor').offsetParent, 'sponsor: saved but off, nobody sees it');
    await page('#admin/sponsor', () => $$('.tn-sa .tn-line').length);
    await press('.tn-sa .tn-line button', 'Switch on');
    await press('.anvil-modal-content button', 'Switch on');
    await until(() => /showing now/.test($('.tn-sa').textContent), 'on');
    await page('#ask', () => $('.tn-sponsor') && $('.tn-sponsor').offsetParent);
    ok(/^Sponsored/.test($('.tn-sponsor').textContent.trim()), 'sponsor: on, and it says "Sponsored"');
    await page('#sponsored', () => $$('.tn-rec li').length === 2);
    ok(/Sponsored/.test($('.tn-ad').textContent) && /soy/i.test($('.tn-warn').textContent), 'sponsor: its page has the label and the allergens');
    await page('#lock', () => $$('.anvil-role-kc-chip button').length > 5);
    await press('.anvil-role-kc-chip button', 'Soy');
    await press('.tn-act button', 'Lock it');
    await until(() => $$('.tn-line').length, 'soy locked');
    await page('#ask', () => $$('.tn-row').length);
    ok(!$('.tn-sponsor') || !$('.tn-sponsor').offsetParent, 'sponsor: never against the allergy lock');
    await page('#lock', () => $$('.tn-line').length);
    await press('.tn-line button', 'Take it off');
    await press('.anvil-modal-content button', 'Take it off');
    await until(() => !$$('.tn-line').length, 'lock off');
    await page('#admin/sponsor', () => $$('.tn-sa .tn-line').length);
    await press('.tn-sa .tn-line button', 'Delete');
    await press('.anvil-modal-content button', 'Delete');
    await until(() => !$$('.tn-sa .tn-line').length, 'deleted');
    ok(true, 'sponsor: deleted again');
    await page('#admin/feedback', () => $('.ad-filter'));
    ok(/New \(\d+\)/.test($('.ad-filter').textContent), 'feedback: filter counts');
    await page('#admin/users', () => $$('.ad-user-row').length >= 1);
    const row = $$('.ad-user-row').find((r) => !/admin@example.com/.test(r.textContent));
    const box = row.querySelectorAll('input[type=checkbox]')[1];
    const was = box.checked;
    box.click(); await sleep(2500); box.click(); await sleep(2500);
    ok(box.checked === was, 'users: Active switch saved twice (back as it was)');
    type($('.anvil-role-ad-search-box'), 'nobody-matches-this'); $('.anvil-role-ic-search button').click();
    await until(() => $$('.ad-user-row').length === 0, 'search narrows');
    ok(/0 people/.test(document.body.textContent), 'users: search');
    await page('#admin/demo', () => $('.ad-demo'));
    ok(/Status:/.test($('.ad-demo').textContent), 'demo: status line');
    log.push('PASSED');
    return { ok: true, log };
  } catch (e) {
    log.push(String(e && e.message || e));
    return { ok: false, log };
  }
})();
