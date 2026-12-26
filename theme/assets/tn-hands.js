/* Hands-free cooking (Pages/Cook, "Hands-free"): one step at a time in very large letters, the screen kept on.
   Next = tap anywhere (left edge = back), the arrow keys, two claps, or the word "next".
     TNHands.open({ title, steps: [{ lead, text }] })      TNHands.close()
   Claps: the microphone's loudness is measured here in the page. Nothing is recorded and nothing leaves the device.
   "Say next" uses the browser's own speech recognition, which may send sound to the browser's maker: it only starts after a
   notice and a second click. Both microphones stop when this closes or the page is hidden. */
(function () {
  'use strict';
  var S = null;
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function btn(cls, text, fn) { var b = el('button', cls, text); b.type = 'button'; b.addEventListener('click', fn); return b; }

  function open(o) {
    close();
    var s = S = { i: 0, steps: o.steps || [], back: document.activeElement };
    var box = s.box = el('div', 'tn-hf ui');
    box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', o.title + ', step by step');
    var top = el('div', 'tn-hf-top');
    s.count = el('p', 'tn-hf-count'); top.append(s.count, btn('ui-btn', 'Close', close));
    var mid = el('div', 'tn-hf-mid');
    s.prev = btn('tn-hf-back', '', function () { go(-1); }); s.prev.setAttribute('aria-label', 'Step back');
    s.prev.innerHTML = '<i class="ic ic-back" aria-hidden="true"></i>';
    s.next = btn('tn-hf-next', '', function () { go(1); });
    s.lead = el('b'); s.text = el('span'); s.hint = el('small');
    var say = el('span', 'tn-hf-say'); say.append(s.lead, s.text); s.next.append(say, s.hint);
    mid.append(s.prev, s.next);
    s.live = el('p', 'ui-sr'); s.live.setAttribute('aria-live', 'polite');
    s.tools = el('div', 'tn-hf-tools');
    s.clap = btn('ui-btn', 'Clap twice for next', function () { s.mic ? stopClap() : startClap(); });
    s.tools.append(s.clap);
    if (window.SpeechRecognition || window.webkitSpeechRecognition) {
      s.voice = btn('ui-btn', 'Say “next”', function () { s.rec ? stopVoice() : ask(); });
      s.tools.append(s.voice);
    }
    s.note = el('div', 'tn-hf-note'); s.note.setAttribute('role', 'status');
    box.append(top, mid, s.live, s.note, s.tools);
    document.body.appendChild(box); document.documentElement.classList.add('ui-modal-open');
    document.addEventListener('keydown', keys, true); document.addEventListener('visibilitychange', seen);
    draw(); s.next.focus(); awake();
  }

  function draw() {
    var s = S, st = s.steps[s.i], last = s.i === s.steps.length - 1;
    s.count.textContent = 'Step ' + (s.i + 1) + ' of ' + s.steps.length;
    s.lead.textContent = st.lead || ''; s.lead.hidden = !st.lead; s.text.textContent = st.text;
    s.hint.textContent = last ? 'That was the last one. Tap to finish.' : 'Tap anywhere for the next step';
    s.prev.disabled = s.i === 0;
    s.next.scrollTop = 0;
  }
  function go(by) {
    var s = S; if (!s) return;
    if (by > 0 && s.i === s.steps.length - 1) { close(); return; }
    s.i = Math.max(0, s.i + by); draw();
    s.live.textContent = s.count.textContent + '. ' + (s.lead.textContent + ' ' + s.text.textContent).trim();
  }
  function keys(e) {
    if (!S) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); }
    else if (e.key === 'ArrowRight') go(1);
    else if (e.key === 'ArrowLeft') go(-1);
    else if (e.key === 'Tab') {
      var f = [].slice.call(S.box.querySelectorAll('button:not(:disabled), a')), a = document.activeElement, i = f.indexOf(a);
      if (e.shiftKey ? i <= 0 : i === f.length - 1) { e.preventDefault(); f[e.shiftKey ? f.length - 1 : 0].focus(); }
    }
  }
  function note(text, more) { if (S) { S.note.textContent = text; (more || []).forEach(function (b) { S.note.appendChild(b); }); } }

  /* the screen stays on while this is open */
  function awake() {
    var s = S, w = navigator.wakeLock;
    if (!w) { note('This browser can’t keep the screen on. Turn off auto-lock for a bit.'); return; }
    w.request('screen').then(function (l) { if (S !== s) l.release(); else s.lock = l; }, function () { if (S === s) note('I couldn’t keep the screen on. Low battery, maybe?'); });
  }
  function seen() {
    if (!S) return;
    if (document.hidden) { stopClap(); stopVoice(); } else awake();
  }

  /* claps: two short, sudden, loud sounds. The steady sizzle only raises the floor it is measured against. */
  function startClap() {
    var s = S, md = navigator.mediaDevices, AC = window.AudioContext || window.webkitAudioContext;
    if (!md || !md.getUserMedia || !AC) { note('I can’t use a microphone here. Tapping still works.'); return; }
    s.clap.disabled = true;
    md.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } }).then(function (stream) {
      if (S !== s) { stream.getTracks().forEach(function (t) { t.stop(); }); return; }
      stopVoice();
      var ac = new AC(), an = ac.createAnalyser(), buf = new Float32Array(an.fftSize = 1024), hear = clapper(function () { go(1); });
      ac.createMediaStreamSource(stream).connect(an);
      s.mic = { stream: stream, ac: ac, timer: setInterval(function () {
        an.getFloatTimeDomainData(buf);
        for (var i = 0, p = 0; i < buf.length; i++) p = Math.max(p, Math.abs(buf[i]));
        hear(p, performance.now());
      }, 20) };
      s.clap.disabled = false; mark(s.clap, true, 'Clap twice is on');
      note('Listening for two claps. The sound is only measured on this device: nothing is recorded or sent.');
    }, function () { if (S === s) { s.clap.disabled = false; note('No microphone, then. Tapping still works.'); } });
  }
  function clapper(fire) {
    var floor = .02, up = 0, last = 0, quiet = 0;
    return function (p, t) {
      if (t < quiet) return;
      if (p > .22 && p > floor * 5) { if (!up) up = t; if (t - up > 220) { floor = p * .5; up = 0; last = 0; } return; }   // long loud noise: not a clap
      if (up && p < floor * 5) {
        if (last && t - last > 160 && t - last < 900) { last = 0; quiet = t + 1100; fire(); } else last = t;
        up = 0;
      }
      floor += (Math.max(p, .008) - floor) * .04;
    };
  }
  function stopClap() {
    var s = S, m = s && s.mic; if (!m) return;
    s.mic = null; clearInterval(m.timer); m.stream.getTracks().forEach(function (t) { t.stop(); }); m.ac.close();
    mark(s.clap, false, 'Clap twice for next'); note('');
  }
  function mark(b, on, text) { b.classList.toggle('primary', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.textContent = text; }

  /* the word "next": only after the notice */
  function ask() {
    note('Your browser does this listening, not Mom. It may send what the microphone hears to the company that makes the browser, until you turn it off or close this. Clapping doesn’t send anything. ',
      [btn('ui-btn sm primary', 'OK, listen for “next”', startVoice), btn('ui-btn sm', 'No thanks', function () { note(''); S.next.focus(); })]);
  }
  function startVoice() {
    var s = S, R = window.SpeechRecognition || window.webkitSpeechRecognition;
    stopClap();
    var r = s.rec = new R(); r.continuous = true; r.interimResults = false; r.lang = 'en-US';
    r.onresult = function (e) {
      for (var i = e.resultIndex; i < e.results.length; i++) {
        var w = e.results[i][0].transcript.toLowerCase();
        if (/\bnext\b/.test(w)) go(1); else if (/\b(back|before)\b/.test(w)) go(-1);
      }
    };
    r.onerror = function (e) { if (S === s && s.rec === r && e.error !== 'no-speech') { stopVoice(); note('The listening stopped (' + String(e.error).replace(/-/g, ' ') + '). Tapping still works.'); } };
    r.onend = function () { if (S === s && s.rec === r) { try { r.start(); } catch (x) { stopVoice(); } } };
    try { r.start(); } catch (x) { stopVoice(); note('I can’t listen here. Tapping still works.'); return; }
    mark(s.voice, true, 'Listening for “next”'); note('Say “next” or “back”.');
    s.next.focus();
  }
  function stopVoice() {
    var s = S, r = s && s.rec; if (!r) return;
    s.rec = null; try { r.abort(); } catch (x) {}
    mark(s.voice, false, 'Say “next”'); note('');
  }

  function close() {
    var s = S; if (!s) return;
    stopClap(); stopVoice(); S = null;
    if (s.lock) s.lock.release().catch(function () {});
    document.removeEventListener('keydown', keys, true); document.removeEventListener('visibilitychange', seen);
    document.documentElement.classList.remove('ui-modal-open'); s.box.remove();
    if (s.back && s.back.isConnected && s.back.focus) s.back.focus();
  }
  window.addEventListener('hashchange', close);
  window.TNHands = { open: open, close: close, _clapper: clapper };
})();
