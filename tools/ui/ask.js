/* Ask Mom, end to end, as a fresh ordinary member: copying (allowed and refused), allergy lock, leftovers, special, votes from two
   phones, Sunday plan, keeping and repeating a week, the shop, two plates, hands-free, and the offer when payments are on.
   Resolves to {ok, log}. */
(async function () {
  const log = [], sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(120); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const vis = (e) => !!e && e.offsetParent !== null, ok = (c, m) => { if (!c) throw new Error('FAILED: ' + m); log.push('ok   ' + m); };
  const toasts = () => $$('.anvil-notification, [data-notify="container"]').map((t) => t.textContent).join(' | ');
  function type(i, v) { i.focus(); i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); }
  async function page(h, ready) { window.UI_READY = false; if (location.hash === h) location.hash = '#profile'; await sleep(50); location.hash = h; await until(() => window.UI_READY && location.hash === h && ready(), h, 60000); await sleep(150); }
  async function press(sel, text) { const b = await until(() => $$(sel).find((x) => vis(x) && !x.disabled && x.textContent.includes(text)), sel + ' ' + text); b.click(); return b; }
  const dinners = () => $$('.wk-title').map((t) => t.textContent.trim());
  const yes = (t) => press('.anvil-modal-content button', t);
  const gone = () => until(() => !$('.anvil-modal-content'), 'dialog closed');
  function clip(fn) { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: fn } }); }
  try {
    await page('#auth/signup', () => $$('.au-card input').length >= 3);
    const i = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]');
    type(i[0], 'Ask Tester'); type(i[1], 'ask' + Date.now() + '@example.com'); type(i[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
    await press('.anvil-role-btn-block button', 'Create account');
    await until(() => location.hash === '#home' && window.UI_READY && dinners().length === 4, 'home', 60000);

    // copying: allowed, then refused
    let copied = ''; clip((t) => { copied = t; return Promise.resolve(); });
    await page('#ask', () => $$('.tn-row').length === 8);
    ok(!vis($('.tn-sponsor')), 'no sponsor: nothing about it on the page');
    await press('.tn-row', 'Send this week');
    await until(() => /Link copied/.test(toasts()), 'copied'); ok(/#week\//.test(copied), 'copy allowed: the link is copied and Mom says so');
    clip(() => Promise.reject(new DOMException('no', 'NotAllowedError')));
    await press('.tn-row', 'Send this week');
    await until(() => $('.anvil-modal-content textarea') && /#week\//.test($('.anvil-modal-content textarea').value), 'copy box'); ok(true, 'copy refused: the text is shown to copy by hand');
    await press('.anvil-modal-content button', 'Done').catch(() => press('.anvil-modal-content button', 'Close')); await gone();
    await page('#list', () => $$('.sl-item').length > 5); clip((t) => { copied = t; return Promise.resolve(); });
    await press('.sl-head button', 'Copy list'); await until(() => /Topameal shopping list/.test(copied) && /Copied/.test(toasts()), 'list copied'); ok(true, 'the list copies too');

    // allergy lock
    await page('#lock', () => $$('.anvil-role-kc-chip button').length > 10);
    await press('.anvil-role-kc-chip button', 'Wheat and gluten'); type($('.tn-two input'), 'Noah'); await press('.tn-act button', 'Lock it');
    await until(() => $$('.tn-line').some((l) => /gluten/i.test(l.textContent) && /Noah/.test(l.textContent)), 'locked');
    ok(/Locked\./.test($('.tm-note').textContent), 'lock: Mom says what came off: ' + $('.tm-note').textContent.trim().slice(0, 90));
    await page('#home', () => dinners().length); ok(vis($('a[href="#lock"]')) && !$$('.wk-card .ic-pasta').length, 'lock: no pasta on the plan, and one line says it is on');
    await page('#cook/tuna_tomato', () => $$('.ck-missing-h').some(vis)); ok(/Not in this kitchen/.test(document.body.textContent), 'lock: a recipe that breaks it does not open');
    await page('#lock', () => $$('.tn-line').length === 1); await press('.tn-line button', 'Take it off'); await yes('Take it off');
    await until(() => !$$('.tn-line').length, 'lock off'); await gone(); ok(true, 'lock: comes off after a question');

    // on special
    await page('#flyer', () => $$('.anvil-role-kc-chip button').length > 5);
    type($('.tn-type textarea'), 'Atlantic salmon 7.99/lb\nbananas'); await press('.tn-act button', 'What would you change?');
    await until(() => vis($('.tn-act .anvil-role-ic-check button')) || /already suits/.test($('.tm-note').textContent), 'an answer');
    if (vis($('.tn-act .anvil-role-ic-check button'))) { const d = $('.tn-dish h3').textContent; await press('.tn-act button', 'Yes, change it'); await until(() => location.hash === '#home' && window.UI_READY && dinners().includes(d), 'swapped'); ok(true, 'special: ' + d + ' is on the plan'); }
    else ok(true, 'special: the week already had it');

    // votes: the household on this phone, another phone at the same time
    await page('#votes', () => vis($('.tn-act button'))); await press('.tn-act button', 'Ask the family');
    const vote = await until(() => { const a = $('a[href^="#vote/"]'); return vis(a) && a.getAttribute('href'); }, 'vote link');
    await page(vote, () => $$('.tn-vote').length === 8);
    const names = $$('.tn-vote b').map((b) => b.textContent), v = $$('.tn-vote'); v[0].click(); v[1].click(); v[2].click();
    ok($$('.tn-vote.on').length === 2 && !v[0].classList.contains('on'), 'vote: a third tap drops the first');
    await press('.tn-bar button', 'These two'); await until(() => vis($('.tn-thanks')), 'thanks');
    await press('.tn-thanks button', 'Next person'); await until(() => vis($('.tn-vote')) && !$$('.tn-vote.on').length, 'clean page for the next person');
    $$('.tn-vote')[2].click(); await press('.tn-bar button', 'Just this one'); await until(() => vis($('.tn-thanks')), 'thanks again');
    await press('.tn-thanks a', "Everyone's done"); await until(() => location.hash === '#votes' && /2 people have voted/.test(document.body.textContent), 'count');
    ok($$('.tn-line').length === 2 && /2 votes/.test($$('.tn-line')[0].textContent), 'votes: two people, the winner first, no names');
    await press('.tn-act button', "That's our week"); await yes("Yes, that's our week");
    await until(() => location.hash === '#home' && window.UI_READY && dinners().includes(names[2]), 'the week'); ok(dinners().includes(names[1]), 'votes: the winners are the week, Mom filled the rest');
    await page(vote, () => vis($('.ck-missing-h'))); ok(/vote is over/.test($('.ck-missing-h').textContent), 'votes: the old link says it is over');

    // Sunday, then keeping weeks, twice each; the third needs the unlock when payments are on
    let paid = null;
    for (let n = 1; n <= 3 && !paid; n++) {
      if (n > 1) { await page('#ask', () => $$('.tn-row').length); await press('.tn-row', 'Start a whole new week'); await yes('Yes, start fresh'); await until(() => location.hash === '#home' && window.UI_READY && dinners().length, 'new week'); await gone(); }
      window.UI_READY = false; location.hash = '#sunday'; await until(() => window.UI_READY && ($$('.ck-step').length || $('.lifetime-offer') || vis($('.tn-act a'))), 'sunday');
      await sleep(400); if ($('.lifetime-offer')) { paid = $('.lifetime-offer').textContent; await press('.lifetime-offer button', 'Not now'); await gone(); }
      else log.push('ok   Sunday ' + n + ': ' + $('.tm-note').textContent.trim().slice(0, 60));
      await page('#weeks', () => vis($('.tn-keep button'))); await press('.tn-keep button', 'Keep this week');
      if (n < 3) await until(() => /Kept\. Let it go/.test($('.tn-keep').textContent), 'kept');
      else { await until(() => $('.lifetime-offer') || /Kept\. Let it go/.test($('.tn-keep').textContent), 'third week'); if ($('.lifetime-offer')) { ok(/\$9 once/.test($('.lifetime-offer').textContent), 'payments on: the third kept week opens the offer, $9 once'); await press('.lifetime-offer button', 'Not now'); await gone(); } }
    }
    ok(!paid || /\$9 once/.test(paid), paid ? 'payments on: the third Sunday opens the offer' : 'payments off: nothing is asked');
    await page('#weeks', () => vis($('.tn-line'))); const old = $$('.tn-line b').map((b) => b.textContent);
    await press('.tn-act button', 'Cook this week again'); await yes('Yes, again'); await until(() => location.hash === '#home' && window.UI_READY && old.every((o) => dinners().includes(o)), 'repeated'); ok(true, 'a good week comes back in one tap');

    // my shop
    await gone(); await page('#list', () => $$('.sl-item').length > 5); await press('.tn-shopline button', 'My usual shop'); await until(() => $$('.tn-shop .tn-line').length >= 5, 'shop dialog');
    const last = $$('.tn-shop .tn-line b').pop().textContent; $$('.tn-shop .tn-line').pop().querySelector('button').click();
    await until(() => $$('.tn-shop .tn-line b').pop().textContent !== last, 'moved'); type($('.tn-shop .tm-link input'), 'Corner shop'); await press('.tn-shop button', 'Rename'); await until(() => /Corner shop/.test($('.tn-shop h3').textContent), 'renamed');
    await press('.tn-shop button', 'Done'); await gone(); await until(() => /Corner shop/.test($('.tn-shopline').textContent), 'line'); ok(true, 'shop: a part moved, renamed, and the list follows');

    // leftovers, after the shop
    await press('.sl-done button', "I've done the shopping"); await until(() => location.hash === '#home' && window.UI_READY && vis($('.tn-tonight')), 'tonight'); await until(() => $('.tn-tpan canvas'), 'the pan'); ok(true, "tonight: the pan is there with tonight's things");
    await page('#left', () => $$('.anvil-role-kc-chip.anvil-role-on').length); await press('.tn-act button', 'Two dinners, please'); await until(() => $$('.tn-dish').length, 'two dinners');
    const first = $$('.tn-dish h3').map((h) => h.textContent); await press('.tn-act button', 'No thanks, others'); await until(() => $$('.tn-dish h3').map((h) => h.textContent).join() !== first.join() || /all I have/.test(toasts()), 'others');
    const now = $$('.tn-dish h3').map((h) => h.textContent); await press('.tn-act button', 'Cook th'); await until(() => /#(home|list)/.test(location.hash) && window.UI_READY, 'on the plan'); await page('#home', () => dinners().length); ok(now.includes(dinners().filter((d) => now.includes(d))[0]), 'leftovers: ' + now.join(' and '));

    // cook: two plates, hands-free
    const link = $('.wk-card:not(.done) .wk-title a').getAttribute('href'); await page(link, () => $$('.ck-step').length > 3); const n0 = $$('.ck-step').length;
    await press('.tn-stephead button', 'Two plates'); await until(() => $$('.ck-step').length > n0, 'plates'); ok(/The little plate\./.test(document.body.textContent), 'two plates: the little one is in its place');
    await press('.tn-stephead button', 'Hands-free'); await until(() => $('.tn-hf'), 'hands-free'); const c = () => $('.tn-hf-count').textContent;
    ok(/^Step 1 of/.test(c()), 'hands-free opens on step one'); $('.tn-hf-next').click(); ok(/^Step 2 of/.test(c()), 'tap anywhere: next'); $('.tn-hf-back').click(); ok(/^Step 1 of/.test(c()), 'left edge: back');
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true })); ok(/^Step 2 of/.test(c()), 'arrow key: next');
    let hits = 0; const hear = window.TNHands._clapper(() => hits++), feed = (from, to, f) => { for (let t = from; t < to; t += 20) hear(f(t), t); };
    feed(0, 5000, () => .1 + Math.random() * .05); ok(hits === 0, 'claps: sizzling is not a clap'); feed(5000, 5700, (t) => (t >= 5100 && t < 5160) || (t >= 5480 && t < 5540) ? .9 : .1); ok(hits === 1, 'claps: two claps are one step'); feed(5700, 9000, (t) => t > 6900 && t < 8200 ? .9 : .1); ok(hits === 1, 'claps: one long bang is not');
    if ($$('.tn-hf-tools button').some((b) => /next”/.test(b.textContent) && /Say/.test(b.textContent))) { await press('.tn-hf-tools button', 'Say'); ok(/may send what the microphone hears/.test($('.tn-hf-note').textContent), 'voice: the notice comes first'); await press('.tn-hf-note button', 'No thanks'); }
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); ok(!$('.tn-hf'), 'Escape closes it');
    log.push('PASSED'); return { ok: true, log };
  } catch (e) { log.push(String(e && e.message || e) + ' @ ' + location.hash + ' toasts: ' + toasts()); return { ok: false, log }; }
})();
