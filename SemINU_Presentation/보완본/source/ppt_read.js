// 발표 HTML 안에서 실행해, 장면마다 글자·도형·그림의 위치와 움직임을 읽는다. ppt.py가 쓴다.
// 화면을 1280×720으로 열고 본문의 확대를 잠시 풀어 원래 좌표로 읽은 뒤, 마지막에 확대 값(--zk, --zx, --zy)을 한꺼번에 곱한다.
var PPT = (() => {
  const stage = document.getElementById('stage'), org = stage.getBoundingClientRect(), root = getComputedStyle(document.documentElement);
  const ZK = +root.getPropertyValue('--zk'), ZX = parseFloat(root.getPropertyValue('--zx')) * 10, ZY = parseFloat(root.getPropertyValue('--zy')) * 10;
  document.head.insertAdjacentHTML('beforeend', '<style id="pptcss">#scenes,#dots,#fly{transform:none!important}section *{transition:none!important;animation:none!important}section [data-s],section h1 i,.kn{transform:none!important;filter:none!important;opacity:1!important}.dim8{opacity:1!important}#fly{display:none}</style>');
  const c1 = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const rgb = c => { c1.clearRect(0, 0, 1, 1); c1.fillStyle = c; c1.fillRect(0, 0, 1, 1); const d = c1.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255] };
  const seen = c => c && c !== 'none' && rgb(c)[3] > .01;
  const rect = e => { const r = e.getBoundingClientRect(); return [r.left - org.left, r.top - org.top, r.width, r.height] };
  const pics = [], pic = src => { let i = pics.indexOf(src); if (i < 0) i = pics.push(src) - 1; return i };
  const cut = (img, sx, sy, sw, sh, w, h, jpg) => { const c = document.createElement('canvas'); c.width = Math.round(w); c.height = Math.round(h); const g = c.getContext('2d'); if (jpg) { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h) } g.imageSmoothingQuality = 'high'; g.drawImage(img, sx, sy, sw, sh, 0, 0, c.width, c.height); return jpg ? c.toDataURL('image/jpeg', .92) : c.toDataURL('image/png') };

  // ───────── SVG ─────────
  // 타원 호를 3차 곡선으로 바꾼다 (SVG 규격의 중심 변환)
  function arc(x1, y1, rx, ry, phi, fa, fs, x2, y2) { const s = Math.sin(phi * Math.PI / 180), c = Math.cos(phi * Math.PI / 180), dx = (x1 - x2) / 2, dy = (y1 - y2) / 2, x = c * dx + s * dy, y = -s * dx + c * dy, L = x * x / rx / rx + y * y / ry / ry; if (L > 1) { rx *= Math.sqrt(L); ry *= Math.sqrt(L) }
    const q = Math.sqrt(Math.max(0, (rx * rx * ry * ry - rx * rx * y * y - ry * ry * x * x) / (rx * rx * y * y + ry * ry * x * x))) * (fa === fs ? -1 : 1), a = q * rx * y / ry, b = -q * ry * x / rx, X = c * a - s * b + (x1 + x2) / 2, Y = s * a + c * b + (y1 + y2) / 2, t1 = Math.atan2((y - b) / ry, (x - a) / rx); let d = Math.atan2((-y - b) / ry, (-x - a) / rx) - t1; if (fs && d < 0) d += 2 * Math.PI; if (!fs && d > 0) d -= 2 * Math.PI;
    const n = Math.ceil(Math.abs(d) / (Math.PI / 2) - 1e-6), k = 4 / 3 * Math.tan(d / n / 4), o = [], P = (u, v) => [c * rx * u - s * ry * v + X, s * rx * u + c * ry * v + Y]; for (let i = 0; i < n; i++) { const t = t1 + d * i / n, w = t1 + d * (i + 1) / n; o.push(['C', ...P(Math.cos(t) - k * Math.sin(t), Math.sin(t) + k * Math.cos(t)), ...P(Math.cos(w) + k * Math.sin(w), Math.sin(w) - k * Math.cos(w)), ...P(Math.cos(w), Math.sin(w))]) } return o }
  // path를 절대 좌표 M, L, C, Z로 푼다
  function parse(d) { const t = d.match(/[A-Za-z]|-?(?:\d*\.\d+|\d+)(?:e-?\d+)?/g), o = []; let k = 0, c = '', x = 0, y = 0, px = 0, py = 0, sx = 0, sy = 0, last = '';
    while (k < t.length) { if (/[A-Za-z]/.test(t[k])) c = t[k++]; const C = c.toUpperCase(), r = c !== C, n = () => +t[k++], X = () => n() + (r ? x : 0), Y = () => n() + (r ? y : 0); let nx, ny;
      if (C === 'Z') { o.push(['Z']); x = sx; y = sy; last = C; continue }
      if (C === 'M') { nx = X(); ny = Y(); o.push(['M', nx, ny]); sx = nx; sy = ny; c = r ? 'l' : 'L' }
      else if (C === 'L') { nx = X(); ny = Y(); o.push(['L', nx, ny]) } else if (C === 'H') { nx = X(); ny = y; o.push(['L', nx, ny]) } else if (C === 'V') { nx = x; ny = Y(); o.push(['L', nx, ny]) }
      else if (C === 'C' || C === 'S') { const a = C === 'C' ? [X(), Y()] : /[CS]/.test(last) ? [2 * x - px, 2 * y - py] : [x, y], b = [X(), Y()]; nx = X(); ny = Y(); o.push(['C', ...a, ...b, nx, ny]); [px, py] = b }
      else if (C === 'Q' || C === 'T') { const a = C === 'Q' ? [X(), Y()] : /[QT]/.test(last) ? [2 * x - px, 2 * y - py] : [x, y]; nx = X(); ny = Y(); o.push(['C', x + (a[0] - x) * 2 / 3, y + (a[1] - y) * 2 / 3, nx + (a[0] - nx) * 2 / 3, ny + (a[1] - ny) * 2 / 3, nx, ny]); [px, py] = a }
      else if (C === 'A') { const [rx, ry, f, a, b] = [n(), n(), n(), n(), n()]; nx = X(); ny = Y(); o.push(...arc(x, y, rx, ry, f, a, b, nx, ny)) }
      else throw Error('모르는 path 명령 ' + c); x = nx; y = ny; last = C } return o }
  const alpha = (c, a) => { c = rgb(c); c[3] *= a; return c };
  const paint = (e, prop, op) => { const v = getComputedStyle(e)[prop]; if (v === 'none') return null; const m = /url\("?#(\w+)/.exec(v); if (m) return { stops: [...document.getElementById(m[1]).children].map(s => [parseFloat(s.getAttribute('offset') || 0), rgb(getComputedStyle(s).stopColor)]) }; const c = alpha(v, op); return c[3] > .004 ? c : null };
  function svgItem(e) { const n = e.tagName, a = k => +e.getAttribute(k) || 0, cs = getComputedStyle(e), op = +(e.getAttribute('opacity') || 1); if (!['rect', 'circle', 'path', 'polygon'].includes(n)) return null;
    const f = paint(e, 'fill', op), sc = paint(e, 'stroke', op), s = sc && { c: sc, w: parseFloat(cs.strokeWidth), round: cs.strokeLinejoin === 'round', cap: cs.strokeLinecap === 'round', dash: !e.classList.contains('dr') && cs.strokeDasharray !== 'none' };
    if (n === 'rect') return { k: 'box', b: [a('x'), a('y'), a('width'), a('height')], r: a('rx'), f, s };
    if (n === 'circle') return { k: 'oval', b: [a('cx') - a('r'), a('cy') - a('r'), 2 * a('r'), 2 * a('r')], f, s };
    const q = e.getBBox(), p = n === 'path' ? parse(e.getAttribute('d')) : [...e.getAttribute('points').trim().split(/\s+/).map((v, i) => [i ? 'L' : 'M', ...v.split(',').map(Number)]), ['Z']]; return { k: 'poly', b: [q.x, q.y, q.width, q.height], p, f, s } }

  // ───────── 글자: 실제로 보이는 줄과 색·크기를 글자 단위로 읽어 줄, 칸, 묶음으로 모은다 ─────────
  const ASC = 1950 / 2048;
  function texts(nodes) { const frag = [];
    for (const t of nodes) { const p = t.parentElement, cs = getComputedStyle(p), fs = parseFloat(cs.fontSize), S = !!p.ownerSVGElement, st = { fs, w: +cs.fontWeight, c: rgb(S ? cs.fill : cs.color), sp: parseFloat(cs.letterSpacing) || 0 }; let blk = p; while (!S && (/^inline$|contents/.test(getComputedStyle(blk).display) || blk.tagName === 'I' && blk.closest('h1'))) blk = blk.parentElement; const bs = getComputedStyle(blk);
      const al = S ? { middle: 'ctr', end: 'r' }[cs.textAnchor] || 'l' : /flex/.test(bs.display) && (/row/.test(bs.flexDirection) && bs.justifyContent === 'center' || /column/.test(bs.flexDirection) && bs.textAlign === 'center') || !/flex/.test(bs.display) && bs.textAlign === 'center' ? 'ctr' : bs.textAlign === 'right' ? 'r' : 'l', r = document.createRange(); let f = null;
      [...t.data].forEach((ch, i) => { r.setStart(t, i); r.setEnd(t, i + 1); const q = r.getClientRects()[0]; if (!q || q.width < .01) return; const x = q.left - org.left, b = q.top - org.top + (S ? q.height / (1950 + 494) * 1950 : ASC * fs); ch = ch.replace(/[\u00a0\n]/, ' ').replace(/[\u2002\u2003]/, '  ');
        if (f && Math.abs(f.b - b) < 2) { f.t += ch; f.x1 = x + q.width } else { f = { ...st, t: ch, x0: x, x1: x + q.width, b, al, p, g: [] }; frag.push(f) } if (ch.trim()) f.g.push([x, ch]); if (ch.trim()) { f.xs ??= x; f.xe = x + q.width } }) } // xs, xe: 앞뒤 빈칸을 뺀 글자의 양 끝
    const lines = []; frag.sort((a, b) => Math.abs(a.b - b.b) > 3 ? a.b - b.b : a.x0 - b.x0);
    for (const f of frag) { const l = lines.at(-1); if (l && Math.abs(l.b - f.b) <= 3 && f.x0 - l.x1 < Math.max(12, .9 * f.fs) && f.x0 - l.x1 > -4 && l.al === f.al) { let g = l.runs.at(-1); const gap = f.x0 - l.x1; if (Math.abs(gap) > 1) { const ch = g.t.at(-1); g.t = g.t.slice(0, -1); g = { ...g, t: ch, sp: g.sp + gap }; l.runs.push(g); if (!l.runs.at(-2).t) l.runs.splice(-2, 1) } l.x1 = f.x1; l.xs ??= f.xs; l.xe = f.xe ?? l.xe; l.ps.push(f.p); l.g.push(f); if (g.fs === f.fs && g.w === f.w && g.sp === f.sp && g.c.join() === f.c.join()) g.t += f.t; else l.runs.push(f) } else lines.push({ b: f.b, x0: f.x0, x1: f.x1, xs: f.xs, xe: f.xe, al: f.al, runs: [f], ps: [f.p], g: [f] }) }
    const out = []; for (const l of lines) { l.g = l.g.filter(f => f.g.length).map(f => ({ fs: f.fs, w: f.w, c: f.c, db: f.b - l.b, ch: f.g })); l.runs = l.runs.map(({ t, fs, w, c, sp }) => ({ t, fs, w, c, sp })); l.runs.at(-1).t = l.runs.at(-1).t.trimEnd(); l.runs[0].t = l.runs[0].t.trimStart(); if (!l.runs.some(r => r.t.trim())) continue; l.x0 = l.xs; l.x1 = l.xe; const fs = Math.max(...l.runs.map(r => r.fs));
      const m = out.find(o => o.al === l.al && l.b - o.lines.at(-1).b < 2.6 * Math.max(fs, o.fs) && l.b > o.lines.at(-1).b + 3 && Math.abs(l.al === 'l' ? l.x0 - o.x0 : l.al === 'r' ? l.x1 - o.x1 : (l.x0 + l.x1 - o.x0 - o.x1) / 2) < 3);
      if (m) { m.lines.push(l); m.x0 = Math.min(m.x0, l.x0); m.x1 = Math.max(m.x1, l.x1); m.ps.push(...l.ps); m.fs = fs } else out.push({ al: l.al, lines: [l], x0: l.x0, x1: l.x1, ps: [...l.ps], fs }) }
    return out }
  const tx = o => ({ al: o.al, x: o.al === 'l' ? o.x0 : o.al === 'r' ? o.x1 : 0, lines: o.lines.map(l => ({ b: l.b, runs: l.runs, g: l.g })) }); // g: 글자를 도형으로 넣을 때 쓰는 글자별 x

  // ───────── 움직임: 클래스 이름으로 정해진 CSS 전환을 종류, 시작, 길이로 바꾼다 ─────────
  function anim(e) { const cs = getComputedStyle(e), v = k => parseFloat(cs.getPropertyValue(k)) || 0, c = e.classList, s = +e.dataset.s, d = v('--d');
    if (e.tagName === 'H1') return { s, k: 'letters', d: cs.getPropertyValue('--td') ? v('--td') : .12, t: .45 };
    if (c.contains('dr')) { const p = parse(e.getAttribute('d')).filter(q => q.length > 1), a = p[0], z = p.at(-1), dx = z.at(-2) - a[1], dy = z.at(-1) - a[2]; return { s, k: Math.abs(dx) >= Math.abs(dy) ? (dx < 0 ? 'wipe(right)' : 'wipe(left)') : dy < 0 ? 'wipe(down)' : 'wipe(up)', d, t: v('--t') } }
    if (c.contains('rv')) return { s, k: 'wipe(left)', d, t: 1.6 };
    if (c.contains('hl') || c.contains('fill')) return { s, k: 'wipe(left)', d, t: .8 };
    if (c.contains('gw')) return { s, k: 'wipe(up)', d, t: parseFloat(e.style.transitionDuration) || 1.5 };
    if (e.ownerSVGElement || e.style.transform === 'none' || c.contains('pg7')) return { s, k: 'fade', d, t: .5 };
    return { s, k: c.contains('l') ? 'left' : c.contains('r') ? 'right' : c.contains('z') ? 'zoom' : 'rise', d, t: .5 } }
  // 되풀이되는 움직임: T초에 한 바퀴. ks는 [0~1 시각, 가로 이동, 세로 이동, 진하기]. at은 되풀이가 시작되는 시각(없으면 나타날 때부터)
  const io = t => { let u = t; for (let k = 0; k < 9; k++) { const x = 3 * (1 - u) ** 2 * u * .42 + 3 * (1 - u) * u * u * .58 + u ** 3, d = 3 * (1 - u) ** 2 * .42 + 6 * (1 - u) * u * .16 + 3 * u * u * .42; u -= (x - t) / Math.max(d, .05) } return 3 * u * u - 2 * u ** 3 };
  const line = (ks, u) => { for (let i = 1; i < ks.length; i++) if (u <= ks[i][0]) { const a = ks[i - 1], b = ks[i]; return a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) } return ks.at(-1)[1] };
  const delay = e => parseFloat(e.style.animationDelay) || 0;
  const fade = (T, ks, ph = 0) => ({ T, ph, ks: ks.map(([u, o]) => [u, 0, 0, o]) });
  function loop(e, a) { const c = e.classList, L = { rd: [3.1, [[0, .28], [.3, 1], [.55, .28], [1, .28]]], cp: [3.1, [[0, .18], [.4, 1], [1, .18]]], on1: [6, [[0, 1], [.45, 1], [.48, 0], [.97, 0], [1, 1]]], on2: [6, [[0, 0], [.45, 0], [.48, 1], [.97, 1], [1, 0]]], vol: [6, [[0, 1], [.46, 1], [.54, .1], [.95, .1], [1, 1]]], fx: [5, [[0, 1], [.36, 1], [.48, 0], [.96, 0], [1, 1]]] };
    for (const k in L) if (c.contains(k)) return fade(L[k][0], L[k][1], (/^(rd|cp|fx)$/.test(k) ? 0 : a.d) - delay(e)); // 전원 그림은 장면이 열릴 때부터 6초씩 함께 돈다
    if (c.contains('kn')) return { T: 7.2, ph: -delay(e), ks: [...Array(25)].map((_, j) => { const u = j / 12, v = io(u < 1 ? u : 2 - u); return [j / 24, -16 + 34 * v, 0, 1] }) };
    if (c.contains('car')) return { T: 10, ph: 0, ks: [...Array(25)].map((_, j) => { const u = j / 12, v = io(u < 1 ? u : 2 - u); return [j / 24, 0, 330 * v, 1] }) };
    if (c.contains('el')) return { T: 3.3, ph: -delay(e), ks: [[0, 0, 0, 0], [.03, 0, .03 * 394, 1], [.95, 0, .95 * 394, 1], [.98, 0, .98 * 394, 0], [1, 0, 394, 0]] };
    if (c.contains('flt')) return { T: 9, ph: 0, at: delay(e), in: 1, ks: [...Array(25)].map((_, j) => { const u = j / 12, v = io(u < 1 ? u : 2 - u); return [j / 24, 0, -10 * v, 1] }) }; // 표지의 칩: 나타난 뒤 천천히 떠올랐다 내려온다
    return null }

  // ───────── 한 덩어리(data-s가 붙은 요소)를 글자·도형 목록으로 바꾼다 ─────────
  const SKIP = ['photo', 'glint', 'band8'];
  function emit(el, a, out, ok) { const items = [], nodes = [], later = [], boxes = [], extra = [], own = [];
    if (SKIP.some(c => el.classList.contains(c)) || el.id === 'ring' || el.tagName === 'CANVAS') { out.push({ special: el.id || SKIP.find(c => el.classList.contains(c)) || 'canvas', b: rect(el) }); return }
    if (el.classList.contains('win')) { const b = rect(el); out.push({ anim: a, name: '같은 순간 표시', items: [{ k: 'box', b, r: 8, f: [255, 212, 0, .55], s: { c: [138, 106, 0, .55], w: 2, dash: true } }] }); return }
    if (el.classList.contains('key1')) { const b = rect(el), t = [...el.children].map(q => ({ x: tx(texts([q.firstChild])[0]), b: rect(q) })); out.push({ special: 'key1', b, t, anim: a }); return }
    (function go(e) { if (e !== el && (e.dataset && e.dataset.s != null || e.tagName === 'CANVAS')) { later.push(e); return }
      if (e.tagName === 'defs' || e.tagName === 'STYLE') return;
      const lp = a && loop(e, a);
      if (e.ownerSVGElement) { if (e.tagName === 'text') { nodes.push(...e.childNodes); return } const it = svgItem(e); if (it) { if (e.classList.contains('fx')) { items.push(it); own.push({ lp, it: { ...it, f: [255, 138, 87, 1] }, nm: '불량' }) } else if (lp) own.push({ lp, it }); else items.push(it) } [...e.children].forEach(go); return }
      const cs = getComputedStyle(e);
      if (e.classList.contains('ar')) { let p = [[.22, .08], [.38, .08], [.8, .5], [.38, .92], [.22, .92], [.64, .5]]; if (e.classList.contains('dn')) p = p.map(([x, y]) => [1 - y, x]); const [x, y, w, h] = ['left', 'top', 'width', 'height'].map(k => parseFloat(cs[k])); p = p.map(e.classList.contains('dn') ? ([u, v]) => [x + w / 2 + (u - .5) * h, y + h / 2 + (v - .5) * w] : ([u, v]) => [x + u * w, y + v * h]); const X = p.map(q => q[0]), Y = p.map(q => q[1]), x0 = Math.min(...X), y0 = Math.min(...Y);
        items.push({ k: 'poly', nm: '화살표', b: [x0, y0, Math.max(...X) - x0, Math.max(...Y) - y0], p: [...p.map((q, i) => [i ? 'L' : 'M', ...q]), ['Z']], f: rgb(cs.backgroundColor) }); return }
      const sh = /^(rgba?\([^)]*\)) 0px 0px 0px (\d+)px( inset)?/.exec(cs.boxShadow), ring = sh && sh[2] > 0 ? { c: rgb(sh[1]), w: +sh[2], g: sh[3] ? -sh[2] / 2 : sh[2] / 2 } : null;
      if (e.tagName === 'IMG') { const b = rect(e), W = e.naturalWidth, H = e.naturalHeight, pc = getComputedStyle(e.parentElement), r = parseFloat(cs.borderTopLeftRadius) || (pc.overflow === 'hidden' ? parseFloat(pc.borderTopLeftRadius) : 0) || 0;
        const u = cs.objectFit === 'contain' ? Math.min(b[2] / W, b[3] / H) : 0, bb = u ? [b[0] + (b[2] - W * u) / 2, b[1] + (b[3] - H * u) / 2, W * u, H * u] : b, z = Math.min(1, 2.4 * bb[2] / W), it = { k: 'pic', b: bb, r, src: pic(cut(e, 0, 0, W, H, W * z, H * z, !/wafer|^$/.test(e.alt || '') && !e.classList.contains('cutout'))), alt: e.alt || '웨이퍼 지도' }; if (lp) own.push({ lp, it, nm: it.alt }); else items.push(it); return }
      const grad = /^linear-gradient\((rgba?\([^)]*\))/.exec(cs.backgroundImage), bw = parseFloat(cs.borderTopWidth) || 0, ol = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth);
      if (grad || seen(cs.backgroundColor) || bw && cs.borderTopStyle !== 'none' || ring) { let b = rect(e); const it = { k: 'box', e, r: Math.max(0, (parseFloat(cs.borderTopLeftRadius) || 0) - bw / 2), f: grad ? rgb(grad[1]) : seen(cs.backgroundColor) ? rgb(cs.backgroundColor) : null, s: bw ? { c: rgb(cs.borderTopColor), w: bw, dash: cs.borderTopStyle === 'dashed' } : ol ? { c: rgb(cs.outlineColor), w: ol } : ring ? { c: ring.c, w: ring.w } : null, b: bw ? [b[0] + bw / 2, b[1] + bw / 2, b[2] - bw, b[3] - bw] : ring ? [b[0] - ring.g, b[1] - ring.g, b[2] + 2 * ring.g, b[3] + 2 * ring.g] : b }; if (/%/.test(cs.borderTopLeftRadius)) it.r = 999; const rr = ['TopLeft', 'TopRight', 'BottomRight', 'BottomLeft'].map(k => parseFloat(cs[`border${k}Radius`]) || 0); if (new Set(rr).size > 1) it.rr = rr;
        if (grad) { const h = !!e.closest('h1'); it.own = { ...a, k: 'wipe(left)', d: h ? .45 : a.d + .75, t: h ? .7 : .6 }; extra.push(it) } else if (lp) { const n = [], w = document.createTreeWalker(e, 4); while (w.nextNode()) n.push(w.currentNode); const t = texts(n)[0]; if (t) it.txt = tx(t); delete it.e; own.push({ lp, it }); return } else items.push(it); boxes.push(it) }
      for (const c of e.childNodes) if (c.nodeType === 3) { if (c.data.trim() || e.tagName === 'I' && e.closest('h1')) nodes.push(c) } else if (c.nodeType === 1) go(c) })(el);
    const h1 = el.tagName === 'H1', hit = (o, b) => o.x0 < b[0] + b[2] && o.x1 > b[0] && o.lines[0].b - o.fs * .8 < b[1] + b[3] && o.lines.at(-1).b > b[1];
    // 글자는 자기 칸 안에 넣는다. 단, 그 위에 다른 칸(강조 표시)이 겹치면 따로 두어 가려지지 않게 한다
    for (const o of texts(nodes)) { const D = boxes.filter(x => !(h1 && x.own) && o.ps.every(p => x.e.contains(p))).at(-1); o.box = D; if (D) { (D.tx ??= []).push(o); if (boxes.slice(boxes.indexOf(D) + 1).some(x => hit(o, x.b))) D.tx.push(null) } items.push({ k: 'text', o }) }
    for (const it of items.slice()) if (it.k === 'text') { const o = it.o; if (o.box && o.box.tx.length === 1) { o.box.txt = tx(o); items.splice(items.indexOf(it), 1) } else { const fs = Math.max(...o.lines[0].runs.map(r => r.fs)); Object.assign(it, { b: [o.x0, o.lines[0].b - fs, o.x1 - o.x0, o.lines.at(-1).b - o.lines[0].b + fs * 1.3], txt: tx(o) }) } delete it.o }
    for (const it of items.concat(extra)) { delete it.e; delete it.tx }
    const word = i => i.txt ? i.txt.lines.map(l => l.runs.map(r => r.t).join('')).join(' ').trim() : '', name = items.map(word).filter(Boolean).join(' / ') || items.find(i => i.k === 'pic')?.alt || items[0]?.nm || (el.classList.contains('hl') ? '선' : el.classList.contains('dr') ? '연결선' : el.classList.contains('pn') || el.classList.contains('ho') ? '칸' : el.classList.contains('fill') ? '막대' : '도형');
    if (h1) extra.forEach(x => out.push({ anim: x.own, name: '제목 강조', items: [x] }));
    if (items.length) out.push({ anim: a, name, items, g: el.dataset.g, title: h1 });
    // 테두리가 커졌다 사라지는 칸: 속도, 시간
    if (el.classList.contains('fm') && !el.classList.contains('p0')) { const b = rect(el); own.push({ lp: { ...fade(2.4, [[0, 0], [.25, 1], [.5, 0], [1, 0]]), at: el.classList.contains('p1') ? 3.4 : 4.6 }, it: { k: 'box', b: [b[0] - 2.5, b[1] - 2.5, b[2] + 5, b[3] + 5], r: 22, f: null, s: { c: [20, 40, 160, 1], w: 5 } }, nm: '강조 테두리' }) }
    own.forEach(({ lp, it, nm }) => out.push({ anim: a, name: word(it) || nm || '움직이는 점', items: [it], loop: lp }));
    later.forEach(e => visit(e, out, ok)) }
  function visit(e, out, ok) { if (e.dataset?.s != null) { if (!ok(e)) return; emit(e, anim(e), out, ok) } else emit(e, null, out, ok) }

  // ───────── 장면을 PPT 쪽으로 나눈다 ─────────
  // 앞 내용이 사라지는 단계(data-o)에서 새 쪽을 만들어, 멈춘 화면에서도 글자가 겹치지 않게 한다
  const opts = {}, setD = setDots; setDots = (f, o = {}) => { opts.v = { dur: o.dur ?? 1, stg: o.stg ?? .4 }; return setD(f, o) };
  const all = S.reduce((a, s) => a + (s.hid ? 0 : s.steps), 0); let done = 0;
  const pages = []; S.forEach((s, n) => { const cuts = [...new Set([...s.el.querySelectorAll('[data-o]')].map(e => +e.dataset.o))].filter(c => c < s.steps).sort((a, b) => a - b), from = [0, ...cuts];
    from.forEach((a, k) => { const to = from[k + 1] ?? s.steps, ok = e => +e.dataset.s < to && !(e.dataset.o != null && +e.dataset.o < to), out = [], dots = [];
      for (let q = a; q < to; q++) { opts.v = null; jumpTo(n, q); dots.push({ ...(opts.v || {}), hot: HC.b, at: DOT.map(d => [d.x, d.yy, d.a, d.s, d.r]) }) }
      [...s.el.children].forEach(e => visit(e, out, ok));
      pages.push({ n, from: a, to, tone: s.tone || '', part: s.part, name: s.name, sec: s.sec, steps: s.steps, units: out, dots, hid: !!s.hid, note: s.note || '', go: [...s.el.querySelectorAll('[data-go]')].map(e => ({ b: rect(e), n: MAIN + +e.dataset.go })), bar: s.hid ? [0, 0] : Array.from({ length: to - a + 1 }, (_, j) => (done + a + j) / all * 1280) }) }); done += s.steps });

  // 장면 사이를 날아가는 도형: 엔진의 LINK를 그대로 실행하되, 그리는 대신 값만 적는다
  const links = {}; let rec; fly = (c, a, b, o = {}) => rec.push({ a, b, dur: o.dur ?? .8, d: o.d ?? 0, bg: o.bg?.map(rgb) });
  for (const k in LINK) { rec = []; jumpTo(+k.split('>')[1] - 1, 0); LINK[k](); links[k] = rec }

  // 머리말과 워터마크
  const hd = {}; for (const t of ['', 'blue', 'black']) { stage.dataset.tone = t; document.querySelectorAll('#hd *').forEach(e => e.style.transition = 'none'); const o = []; [...document.querySelectorAll('.logo,.part')].forEach(e => { const n = []; const w = document.createTreeWalker(e, 4); while (w.nextNode()) n.push(w.currentNode); texts(n).forEach(x => o.push({ cls: e.className, x: x.x0, x1: x.x1, txt: tx(x) })) });
    hd[t] = { text: o } }

  // 7번 문서 고리: 돌아가는 모습과, 공고 6쪽이 왼쪽 자리로 커지며 모이는 모습을 시각별로 잰다
  function ring() { const s = S[6], docs = [...document.querySelectorAll('#ring .doc')]; jumpTo(6, 0); document.getElementById('pptcss').disabled = true; const f = document.createElement('style'); f.textContent = '#ring,#ring *{transition:none!important}#scenes{transform:none!important}'; document.head.append(f);
    const at = (q0, q1, t) => { s.hook(k => k ? q1 : q0, t); return docs.map(e => { const m = e.querySelector('img') || e, lb = e.lastElementChild, sd = +e.style.opacity; return { b: m === e ? (() => { const l = lb.style.display; lb.style.display = 'none'; const r = rect(e); lb.style.display = l; return r })() : rect(m), o: sd * (1 - e.children[e.children.length - 2].style.opacity), p: sd, z: +e.style.zIndex, l: rect(lb), lo: sd * lb.style.opacity } }) };
    const P = Math.PI * 2 / .2, N = 48, r = { period: P, intro: [], loop: [], gather: [], jd: docs.findIndex(e => e.classList.contains('jd')), labels: docs.map(e => e.lastElementChild.textContent), tag: docs.map(e => { const l = e.lastElementChild; return [l.offsetWidth, l.offsetHeight, parseFloat(getComputedStyle(l).fontSize)] }), imgs: docs.map(e => { const m = e.querySelector('img'); return m ? pic(cut(m, 0, 0, m.naturalWidth, m.naturalHeight, m.naturalWidth, m.naturalHeight, true)) : -1 }) };
    for (let k = 0; k <= 16; k++) r.intro.push(at(1.6 * k / 16, -1, 1.6 * k / 16)); for (let k = 0; k <= N; k++) r.loop.push(at(9, -1, 1.6 + P * k / N)); for (let k = 0; k <= 48; k++) r.gather.push(at(9, 2.4 * k / 48, 9 + 2.4 * k / 48));
    f.remove(); document.getElementById('pptcss').disabled = false; return r }

  // 16번 인물 사진: CSS 필터와 가장자리 흐림까지 입힌 그림, 보안경의 빛
  async function photo() { const u = /url\("?([^")]+)/.exec(getComputedStyle(document.querySelector('.photo')).backgroundImage)[1], im = new Image; im.src = u; await im.decode(); const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; const g = c.getContext('2d'), z = Math.max(1920 / im.width, 1080 / im.height);
    g.filter = 'saturate(.55) contrast(1.08)'; g.drawImage(im, 0, 0, im.width * z, im.height * z); g.filter = 'none'; g.globalCompositeOperation = 'destination-in'; const m = g.createLinearGradient(0, 0, 1920, 0); m.addColorStop(.58, '#0000'); m.addColorStop(.76, '#000'); g.fillStyle = m; g.fillRect(0, 0, 1920, 1080); g.globalCompositeOperation = 'destination-over'; g.fillStyle = '#000'; g.fillRect(0, 0, 1920, 1080);
    const o = document.createElement('canvas'), x0 = 1110; o.width = 1920 - x0; o.height = 1080; o.getContext('2d').drawImage(c, -x0, 0); const e = document.createElement('canvas'); e.width = 290; e.height = 260; const h = e.getContext('2d'); h.scale(1, 260 / 290); const q = h.createRadialGradient(145, 145, 0, 145, 145, 145); q.addColorStop(0, '#8fa0ff99'); q.addColorStop(.55, '#1428a066'); q.addColorStop(1, '#1428a000'); h.fillStyle = q; h.fillRect(0, 0, 290, 290);
    return { b: [x0 / 1.5, 0, 1280 - x0 / 1.5, 720], g: [1085, 190, 145, 130], src: pic(o.toDataURL('image/jpeg', .9)), glint: pic(e.toDataURL('image/png')) } }

  // ───────── 본문 확대: 읽은 값에 배율과 이동을 곱한다. 머리말은 확대하지 않으므로 곱하지 않는다 ─────────
  const X = x => x * ZK + ZX, Y = y => y * ZK + ZY, B = b => [X(b[0]), Y(b[1]), b[2] * ZK, b[3] * ZK, ...b.slice(4).map(r => r * ZK)];
  const zt = t => { if (!t) return t; if (t.al !== 'ctr') t.x = X(t.x); t.lines.forEach(l => { l.b = Y(l.b); l.g = l.g?.map(f => ({ ...f, fs: f.fs * ZK, ch: f.ch.map(([x, c]) => [X(x), c]) })); l.runs = l.runs.map(r => ({ ...r, fs: r.fs * ZK, sp: r.sp * ZK })) }); return t };
  const zi = it => { it.b = B(it.b); if (it.r) it.r *= ZK; if (it.rr) it.rr = it.rr.map(v => v * ZK); if (it.s) it.s = { ...it.s, w: it.s.w * ZK }; if (it.p) it.p = it.p.map(([c, ...v]) => [c, ...v.map((q, i) => i % 2 ? Y(q) : X(q))]); zt(it.txt) };
  function zoom(o) { for (const p of o.pages) { p.go.forEach(g => g.b = B(g.b)); for (const u of p.units) { if (u.b) u.b = B(u.b); if (u.t) u.t.forEach(q => { q.b = B(q.b); zt(q.x) }); (u.items || []).forEach(zi); if (u.loop) u.loop.ks = u.loop.ks.map(([a, x, y, c]) => [a, x * ZK, y * ZK, c]) } p.dots.forEach(d => d.at = d.at.map(([x, y, a, s, r]) => [X(x), Y(y), a, s * ZK, r])) }
    for (const k in o.links) o.links[k].forEach(r => { r.a = B(r.a); r.b = B(r.b) });
    const R = o.ring; for (const F of [R.intro, R.loop, R.gather]) F.forEach(f => f.forEach(d => { d.b = B(d.b); d.l = B(d.l) })); R.tag = R.tag.map(t => t.map(v => v * ZK)); R.text = R.labels.map((t, i) => ({ runs: [{ t, fs: R.tag[i][2], w: 600, c: [255, 255, 255, 1], sp: 0 }] })); o.photo.b = B(o.photo.b); o.photo.g = B(o.photo.g); return o }
  // ───────── 글꼴 맞추기: 수정용 PPT는 Microsoft GothicNeo를 쓴다(발표용은 글자를 도형으로 넣으므로 원래 값 r.o를 쓴다). 글꼴 파일은 ppt.py가 PPTFONT라는 이름으로 넣어 준다. 글자 높이가 같아지게 줄이고, 줄의 폭이 화면과 같아지게 글자 간격을 정한다 ─────────
  const MG = t => (t.match(/[가-힣]/g) || []).length >= t.length * .4 ? .93 : .97;
  function fit(o) { const m = document.createElement('canvas').getContext('2d'), wide = (t, w, f, k) => { m.font = `${w} 100px ${f}`; m.fontKerning = k; return m.measureText(t).width / 100 };
    const go = v => { if (!v || typeof v !== 'object') return; if (Array.isArray(v.runs)) v.runs.forEach(r => { const n = [...r.t].length; if (!n) return; r.o = [r.fs, r.sp]; const a = wide(r.t, r.w, 'Pretendard', 'normal') * r.fs + r.sp * n; r.fs *= MG(r.t); r.sp = (a - wide(r.t, r.w >= 600 ? 700 : 400, 'PPTFONT', 'none') * r.fs) / n }); Object.values(v).forEach(go) }; go(o); return o }
  return { async read() { const o = fit(zoom({ zk: ZK, zx: ZX, zy: ZY, pages, links, hd, all, ring: ring(), photo: await photo() })); o.pics = pics; return JSON.stringify(o) } };
})();
