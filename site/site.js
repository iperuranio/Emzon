{
  const $ = (id) => document.getElementById(id),
    LENGTH = 35,
    FROM = 265,
    MIN = 0.5,
    FRAMES = 70,
    START = 17;
  const video = $('video'),
    line = $('line'),
    canvas = $('lanes'),
    x = canvas.getContext('2d'),
    playhead = $('play');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const s = { t: still ? 26.2 : START, head: 0, tail: LENGTH, saved: false, v0: 0, v1: LENGTH, drag: false, resume: false };
  let broken = false,
    near = true,
    peaks = null,
    strip = null,
    lost = { waves: false, frames: false },
    width = 0,
    ratio = 1,
    queued = false,
    wish = null;
  const clock = (t) => {
    const a = Math.floor(FROM + t + 1e-6);
    return `${Math.floor(a / 60)}:${String(a % 60).padStart(2, '0')}`;
  };
  const xOf = (t) => ((t - s.v0) / (s.v1 - s.v0)) * width,
    tOf = (px) => s.v0 + (px / width) * (s.v1 - s.v0);
  const NO_WAVE = 'Onda non disponibile',
    NO_FRAMES = 'Fotogrammi non disponibili';
  function note(context, text, middleX, middleY, color = '#b9b1cb') {
    context.font = '500 14px Geist, sans-serif';
    context.fillStyle = color;
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.fillText(text, middleX, middleY);
    context.textAlign = 'start';
  }
  const show = (el, on) => el.setAttribute('aria-hidden', String(!on));

  function paint() {
    queued = false;
    const h = canvas.clientHeight,
      ruler = 26,
      film = Math.round((h - ruler) * 0.36),
      lane = (h - ruler - film - 12) / 2,
      step = [1, 2, 5, 10].find((q) => xOf(s.v0 + q) >= 84) ?? 10;
    x.setTransform(ratio, 0, 0, ratio, 0, 0);
    x.clearRect(0, 0, width, h);
    x.font = '500 12px "Geist Mono", monospace';
    x.textBaseline = 'middle';
    for (let t = Math.ceil(s.v0 / step) * step; t < s.v1; t += step) {
      const p = xOf(t);
      x.fillStyle = '#3b3450';
      x.fillRect(p, 2, 1, ruler - 8);
      if (p + 50 < width) {
        x.fillStyle = '#9a93ab';
        x.fillText(clock(t), p + 7, 10);
      }
    }
    x.fillStyle = '#1e1a28';
    x.fillRect(0, ruler, width, film);
    // Tiles keep the picture's own shape: each shows the frame closest to its middle
    if (strip) {
      const n = Math.max(1, Math.round(width / Math.max(film * 1.5, 54))),
        w = width / n,
        k = Math.max(w / 320, film / 180);
      for (let i = 0; i < n; i++) {
        const f = Math.min(FRAMES - 1, Math.max(0, Math.floor((tOf((i + 0.5) * w) / LENGTH) * FRAMES)));
        x.drawImage(
          strip,
          (f % 14) * 320 + (320 - w / k) / 2,
          Math.floor(f / 14) * 180 + (180 - film / k) / 2,
          w / k,
          film / k,
          i * w + 1,
          ruler,
          w - 2,
          film,
        );
      }
    } else if (lost.frames) note(x, NO_FRAMES, width / 2, ruler + film / 2);
    ['game', 'mic'].forEach((name, n) => {
      const top = ruler + film + 6 + n * (lane + 6),
        mid = top + lane / 2;
      x.fillStyle = '#1e1a28';
      x.fillRect(0, top, width, lane);
      if (!peaks) {
        if (lost.waves) note(x, NO_WAVE, width / 2, mid);
        return;
      }
      x.fillStyle = n ? '#d9ccff' : '#a88bff';
      const all = peaks[name],
        gap = 4;
      for (let p = 0; p < width; p += gap) {
        const a = ((tOf(p) + 5) / 40) * all.length,
          b = ((tOf(p + gap) + 5) / 40) * all.length;
        let v = 0;
        for (let i = Math.floor(a); i <= Math.floor(b) && i < all.length; i++) v = Math.max(v, all[i]);
        const half = Math.max(1, v * (lane / 2 - 3));
        x.fillRect(p, mid - half, 2.4, half * 2);
      }
    });
    // Which track is which, readable over the wave
    x.font = '600 13px Geist, sans-serif';
    ['Gioco', 'Microfono'].forEach((name, n) => {
      const top = ruler + film + 6 + n * (lane + 6);
      if (lane < 44) return;
      x.fillStyle = 'rgba(14,12,19,.82)';
      x.beginPath();
      x.roundRect(10, top + 8, x.measureText(name).width + 18, 24, 7);
      x.fill();
      x.fillStyle = '#ece8f4';
      x.fillText(name, 19, top + 20.5);
    });
    const waste = (a, b) => {
      a = Math.max(0, a);
      b = Math.min(width, b);
      if (b <= a) return;
      x.save();
      x.beginPath();
      x.rect(a, ruler, b - a, h - ruler);
      x.clip();
      x.fillStyle = 'rgba(14,12,19,.78)';
      x.fillRect(a, ruler, b - a, h);
      x.strokeStyle = 'rgba(155,123,255,.28)';
      x.lineWidth = 1.5;
      x.beginPath();
      for (let p = Math.floor(a / 12) * 12 - h; p < b; p += 12) {
        x.moveTo(p, h);
        x.lineTo(p + h, 0);
      }
      x.stroke();
      x.restore();
    };
    waste(0, xOf(s.head));
    waste(xOf(s.tail), width);
    x.fillStyle = '#9b7bff';
    for (const [t, on, side] of [
      [s.head, s.head > 0, 1],
      [s.tail, s.tail < LENGTH, -1],
    ])
      if (on && !s.saved) {
        const p = xOf(t);
        x.fillRect(p - 2, 0, 4, h);
        x.beginPath();
        x.roundRect(side > 0 ? p - 2 : p - 14, 0, 16, 22, 5);
        x.fill();
      }
    follow();
  }
  const draw = () => {
    if (!queued) {
      queued = true;
      requestAnimationFrame(paint);
    }
  };
  // While it plays the position is drawn but not announced: a screen reader would never stop reading it
  function follow() {
    playhead.style.transform = `translateX(${xOf(s.t)}px)`;
    if (video.paused) announce();
  }
  function announce() {
    line.setAttribute('aria-valuenow', s.t.toFixed(1));
    line.setAttribute('aria-valuetext', clock(s.t));
  }
  line.addEventListener('focus', announce);

  // One seek at a time, always towards the latest point
  function seek(t) {
    s.t = Math.min(s.saved ? s.tail : LENGTH, Math.max(s.saved ? s.head : 0, t));
    follow();
    wish = s.t;
    push();
  }
  function push() {
    if (wish === null || video.seeking || video.readyState < 1) return;
    const to = wish;
    wish = null;
    video.currentTime = Math.min(to, (video.duration || LENGTH) - 0.04);
  }
  video.addEventListener('seeked', () => {
    video.classList.add('ready');
    push();
  });
  const begin = () => {
    seek(s.t);
    if (!still) go();
  };

  function words() {
    const h = s.head > 0,
      t = s.tail < LENGTH;
    $('kq').classList.toggle('next', !s.saved && !h);
    $('kw').classList.toggle('next', !s.saved && h && !t);
    $('ke').classList.toggle('next', s.saved || (h && t));
    $('ke').disabled = broken || (!s.saved && !h && !t);
    $('kq').disabled = $('kw').disabled = broken || s.saved;
    $('toggle').disabled = broken;
    const text = broken
      ? 'La clip non si è caricata. Ricarica la pagina per provare.'
      : s.saved
        ? 'Quella che vedi è la clip tagliata. Con Emzon lo fai con le tue.'
        : h && t
          ? 'Resta solo la parte viola. Invio per salvarla.'
          : h
            ? 'Adesso vai dove finisce e premi W.'
            : t
              ? 'Adesso vai dove comincia e premi Q.'
              : still
                ? 'Provalo su questa: trascina la testina dove comincia il bello e premi Q.'
                : 'Provalo su questa: aspetta il punto giusto, o trascina la testina, e premi Q.';
    if ($('say').textContent !== text) $('say').textContent = text;
    show($('ask'), !s.saved);
    show($('done'), s.saved);
    show($('saved'), s.saved);
    show($('lsave'), !s.saved);
    show($('lagain'), s.saved);
    $('ke').setAttribute('aria-describedby', s.saved ? 'lagain' : 'lsave');
    line.setAttribute('aria-valuemin', (s.saved ? s.head : 0).toFixed(1));
    line.setAttribute('aria-valuemax', (s.saved ? s.tail : LENGTH).toFixed(1));
  }
  function cut(which) {
    if (s.saved || broken) return;
    if (which === 'q') {
      s.head = Math.min(s.t, LENGTH - MIN);
      if (s.tail <= s.head + MIN) s.tail = LENGTH;
    } else {
      s.tail = Math.max(s.t, MIN);
      if (s.head >= s.tail - MIN) s.head = 0;
    }
    words();
    draw();
  }
  let zoom = 0;
  function look(a, b) {
    cancelAnimationFrame(zoom);
    const p = s.v0,
      q = s.v1,
      at = performance.now();
    const step = (now) => {
      const k = still ? 1 : Math.min(1, (now - at) / 420),
        e = 1 - Math.pow(1 - k, 3);
      s.v0 = p + (a - p) * e;
      s.v1 = q + (b - q) * e;
      paint();
      if (k < 1) zoom = requestAnimationFrame(step);
    };
    zoom = requestAnimationFrame(step);
  }
  function save() {
    if (s.saved) {
      Object.assign(s, { saved: false, head: 0, tail: LENGTH });
      look(0, LENGTH);
      seek(START);
      words();
      if (!still) go();
      return;
    }
    if (s.head === 0 && s.tail === LENGTH) return;
    s.saved = true;
    const left = s.tail - s.head;
    $('kept').textContent = left < 10 || left > LENGTH - 1 ? left.toFixed(1).replace('.', ',') : Math.round(left);
    words();
    look(s.head, s.tail);
    seek(s.head);
    if (!still) go();
  }
  const run = () => video.play().catch(() => {});
  // Nothing plays while the clip is out of view: it waits to be seen
  const go = () => {
    if (near) run();
    else s.away = true;
  };
  const again = () => {
    seek(s.saved ? s.head : Math.min(s.head || START, LENGTH - 2));
    go();
  };
  const icons = () => {
    $('ip').style.display = video.paused ? '' : 'none';
    $('is').style.display = video.paused ? 'none' : '';
  };
  video.addEventListener('play', icons);
  video.addEventListener('play', () => {
    if (!playing) tick();
  });
  // The end can arrive between two frames, when the page was busy or hidden
  video.addEventListener('ended', again);
  video.addEventListener('pause', icons);
  icons();
  $('toggle').addEventListener('click', () => {
    video.paused ? run() : video.pause();
  });
  let playing = false;
  function tick() {
    playing = !video.paused;
    if (!playing) {
      announce();
      return;
    }
    if (!s.drag && !video.seeking && wish === null) {
      s.t = video.currentTime;
      if (s.t >= Math.min(s.saved ? s.tail : LENGTH, LENGTH - 0.08)) again();
      follow();
    }
    requestAnimationFrame(tick);
  }

  // Pointer: a sideways drag moves the playhead, an upward one scrolls the page
  const point = (e) => seek(tOf(e.clientX - canvas.getBoundingClientRect().left));
  let finger = null;
  const grab = (e) => {
    s.drag = true;
    s.resume = !video.paused;
    video.pause();
    line.setPointerCapture(e.pointerId);
    point(e);
  };
  line.addEventListener('pointerdown', (e) => {
    if (e.button || broken) return;
    if (e.pointerType === 'touch') finger = e.clientX;
    else grab(e);
  });
  line.addEventListener('pointermove', (e) => {
    if (s.drag) point(e);
    else if (finger !== null && Math.abs(e.clientX - finger) > 6) {
      finger = null;
      grab(e);
    }
  });
  const drop = () => {
    finger = null;
    if (!s.drag) return;
    s.drag = false;
    if (s.resume) run();
  };
  line.addEventListener('pointerup', (e) => {
    if (finger !== null) grab(e);
    drop();
  });
  line.addEventListener('pointercancel', drop);
  line.addEventListener('keydown', (e) => {
    const by = { ArrowLeft: -1, ArrowRight: 1 }[e.key],
      to = { Home: 0, End: LENGTH }[e.key];
    if (by || to !== undefined) {
      e.preventDefault();
      seek(by ? s.t + by * (e.shiftKey ? 1 / 30 : 1) : to);
    }
    if (e.key === ' ') {
      e.preventDefault();
      if (!e.repeat && !broken) video.paused ? run() : video.pause();
    }
  });

  const fail = () => {
    broken = true;
    words();
  };
  video.addEventListener('error', fail);
  // The mouse never takes the focus, so Enter keeps meaning save
  for (const id of ['kq', 'kw', 'ke', 'toggle']) {
    $(id).addEventListener('mousedown', (e) => e.preventDefault());
    $(id).addEventListener('keydown', (e) => {
      if (e.repeat) e.preventDefault();
    });
  }
  const press = (b) => {
    b.classList.add('down');
    setTimeout(() => b.classList.remove('down'), 130);
  };
  $('kq').addEventListener('click', () => cut('q'));
  $('kw').addEventListener('click', () => cut('w'));
  $('ke').addEventListener('click', save);
  new IntersectionObserver(
    ([e]) => {
      near = e.isIntersecting;
      if (!near && !video.paused) {
        video.pause();
        s.away = true;
      } else if (near && s.away) {
        s.away = false;
        run();
      }
    },
    { threshold: 0.2 },
  ).observe($('toy'));

  let typing = false;
  new IntersectionObserver(
    ([e]) => {
      typing = e.isIntersecting;
    },
    { threshold: 0.4 },
  ).observe($('kb'));

  // The two tracks and what they become: same peaks, same rule as the app (loudness times volume, then summed)
  const FROM_MIX = 20,
    TO_MIX = 34,
    mix = [1, 2].map((n) => ({ n, gain: 1, muted: false, now: 1 }));
  let sliding = 0;
  const level = (name, p, w) => {
    const all = peaks[name],
      a = ((FROM_MIX + ((TO_MIX - FROM_MIX) * p) / w + 5) / 40) * all.length,
      b = ((FROM_MIX + ((TO_MIX - FROM_MIX) * (p + 4)) / w + 5) / 40) * all.length;
    let v = 0;
    for (let i = Math.floor(a); i <= Math.floor(b) && i < all.length; i++) v = Math.max(v, all[i]);
    return (v * v) / 2;
  };
  function wave(id, color, at) {
    const c = $(id),
      q = c.getContext('2d'),
      w = c.clientWidth,
      h = c.clientHeight,
      k = devicePixelRatio || 1;
    if (!w || (!peaks && !lost.waves)) return;
    if (c.width !== Math.round(w * k) || c.height !== Math.round(h * k)) {
      c.width = Math.round(w * k);
      c.height = Math.round(h * k);
    }
    q.setTransform(k, 0, 0, k, 0, 0);
    q.clearRect(0, 0, w, h);
    if (!peaks) {
      note(q, NO_WAVE, w / 2, h / 2, id === 'w3' ? color : undefined);
      return;
    }
    q.fillStyle = color;
    for (let p = 2; p < w - 2; p += 4) {
      const half = Math.max(1, Math.sqrt(Math.min(1, at(p, w))) * (h / 2 - 8));
      q.fillRect(p, h / 2 - half, 2.4, half * 2);
    }
  }
  function mixPaint() {
    const [g, m] = mix;
    wave('w1', g.muted ? '#5c5470' : '#a88bff', (p, w) => level('game', p, w) * g.now);
    wave('w2', m.muted ? '#5c5470' : '#d9ccff', (p, w) => level('mic', p, w) * m.now);
    wave('w3', '#17131f', (p, w) => level('game', p, w) * g.now + level('mic', p, w) * m.now);
  }
  function mixGo() {
    cancelAnimationFrame(sliding);
    let rest = false;
    for (const t of mix) {
      const to = t.muted ? 0 : t.gain,
        d = to - t.now;
      if (still || Math.abs(d) < 0.01) t.now = to;
      else {
        t.now += d * 0.35;
        rest = true;
      }
    }
    mixPaint();
    if (rest) sliding = requestAnimationFrame(mixGo);
  }
  function mixSay() {
    for (const t of mix) {
      const text = t.muted ? 'Muto' : `${Math.round(t.gain * 100)}%`,
        g = $(`g${t.n}`);
      $(`v${t.n}`).textContent = text;
      $(`m${t.n}`).setAttribute('aria-pressed', String(t.muted));
      g.style.setProperty('--at', `${(t.gain / 1.5) * 100}%`);
      g.setAttribute('aria-valuetext', text);
    }
    const off = mix.map((t) => t.muted || !t.gain),
      text =
        off[0] && off[1]
          ? 'Nessun suono: hai spento tutte e due le tracce.'
          : off[1]
            ? 'Solo il gioco: il microfono non si sente.'
            : off[0]
              ? 'Solo la voce: il gioco non si sente.'
              : 'Una traccia sola, mescolata come la senti.';
    if ($('mixed').textContent !== text) $('mixed').textContent = text;
  }
  const mute = (n) => {
    mix[n - 1].muted = !mix[n - 1].muted;
    mixSay();
    mixGo();
  };
  for (const t of mix) {
    const slider = $(`g${t.n}`);
    const set = (value) => {
      slider.value = value;
      t.gain = value / 100;
      mixSay();
      mixGo();
    };
    slider.addEventListener('input', () => set(slider.value));
    slider.addEventListener('dblclick', () => set(100));
    // A finger that starts here but scrolls the page leaves the volume as it was
    let before = 100;
    slider.addEventListener('pointerdown', () => {
      before = Math.round(t.gain * 100);
    });
    slider.addEventListener('pointercancel', () => set(before));
    $(`m${t.n}`).addEventListener('click', () => mute(t.n));
    $(`m${t.n}`).addEventListener('mousedown', (e) => e.preventDefault());
  }
  let mixing = false;
  new IntersectionObserver(
    ([e]) => {
      mixing = e.isIntersecting;
    },
    { threshold: 0.5 },
  ).observe($('mix'));
  new ResizeObserver(mixPaint).observe($('mix'));
  mixSay();

  // The drawn keyboard
  const LIVE = {
    1: 'Silenzia o riattiva la prima traccia',
    2: 'Silenzia o riattiva la seconda traccia, e così fino al 9',
    Q: 'Taglia tutto prima della testina',
    W: 'Taglia tutto dopo la testina',
    O: 'Con Ctrl, apre un file',
    A: 'Salva solo l’audio',
    F: 'Inquadra la selezione',
    Invio: 'Salva il video',
    Spazio: 'Riproduci o ferma',
    '←': 'Indietro di 1 secondo, di un fotogramma con Maiusc',
    '→': 'Avanti di 1 secondo, di un fotogramma con Maiusc',
    'Pag↑': 'Clip precedente',
    'Pag↓': 'Clip successiva',
  };
  const tell = (b) => {
    $('told').textContent = LIVE[b.dataset.k];
    press(b);
  };
  $('kb').addEventListener('click', (e) => {
    const b = e.target.closest('.live');
    if (b) tell(b);
  });
  // A clicked key keeps no focus, or the next Enter would press it again
  $('kb').addEventListener('mousedown', (e) => e.preventDefault());
  const NAMES = { Enter: 'Invio', ' ': 'Spazio', ArrowLeft: '←', ArrowRight: '→', PageUp: 'Pag↑', PageDown: 'Pag↓' };
  addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const name = NAMES[e.key] ?? e.key.toUpperCase(),
      b = $('kb').querySelector(`[data-k="${CSS.escape(name)}"]`);
    // Space plays while the clip or the drawn keyboard is on screen; elsewhere it scrolls as always
    const space = name === 'Spazio' && document.activeElement === document.body && (near || typing);
    if (space) e.preventDefault();
    if (e.repeat) return;
    if (b && typing) tell(b);
    if (space && near && !broken) video.paused ? run() : video.pause();
    if (mixing && (name === '1' || name === '2')) {
      press($(`m${name}`));
      mute(+name);
    }
    if (!near) return;
    if (name === 'Q') {
      press($('kq'));
      cut('q');
    }
    if (name === 'W') {
      press($('kw'));
      cut('w');
    }
    if (name === 'Invio' && (document.activeElement === document.body || document.activeElement === line) && !$('ke').disabled) {
      press($('ke'));
      save();
    }
  });

  new ResizeObserver(() => {
    width = canvas.clientWidth;
    ratio = devicePixelRatio || 1;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(canvas.clientHeight * ratio);
    paint();
  }).observe(canvas);
  fetch('media/peaks.json')
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`peaks.json: ${r.status}`))))
    .then((p) => {
      peaks = p;
    })
    .catch((error) => {
      console.error(error);
      lost.waves = true;
    })
    .then(() => {
      draw();
      mixPaint();
    });
  const image = new Image();
  image.onload = () => {
    strip = image;
    draw();
  };
  image.onerror = () => {
    lost.frames = true;
    draw();
  };
  image.src = 'media/strip.webp';
  Promise.all([document.fonts.load('500 12px "Geist Mono"'), document.fonts.load('600 13px Geist')]).then(draw);
  if (video.error) fail();
  else if (video.readyState >= 1) begin();
  else video.addEventListener('loadedmetadata', begin, { once: true });
  words();
}
