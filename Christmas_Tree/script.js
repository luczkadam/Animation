"use strict";
(() => {
const TAU = Math.PI * 2;
// ---------- scene constants (same as the Python version) ----------
const GROUND = 0, Y0 = 0.30, Y1 = 3.25, R_BASE = 1.3;
const T_GROW = [0.9, 6.2], T_GARLAND = [5.6, 8.6], T_BALLS = [6.2, 8.8], T_LIGHTS = [8.3, 10.8], T_GIFTS = [9.6, 11.0];
const T_STAR = 11.2, T_MSG = [0.9, 11.6];        // first letter .. last letter
const SPIN = 17.77 * Math.PI / 180, LOOP = TAU / SPIN;
const WHITE = [1, 1, 1], RED = [0.92, 0.12, 0.12], GOLD = [1, 0.78, 0.25], BAUBLE_GOLD = [1, 0.70, 0.18];
const WARM = [1, 0.84, 0.42], GREEN_BOX = [0.15, 0.70, 0.30], BLUE_BOX = [0.15, 0.32, 0.95];
const NEEDLE = 0, TRUNK = 1, TINSEL = 2, BALL = 3, LIGHT = 4, GIFT = 5;
const CW = 9, CH = 14, COLS = 88, ROWS = 74, W = COLS * CW, H = ROWS * CH;
const YEAR = new Date().getFullYear();
const MESSAGE = "WESOŁYCH ŚWIĄT " + YEAR;            // change the text here
const MSG_N = MESSAGE.replace(/ /g, "").length;
const MSG_PX = 30, MSG_ADV = Math.min(26, 760 / MESSAGE.length);   // font size and letter spacing (px)
const MSG_X0 = (88 * 9 - MESSAGE.length * MSG_ADV) / 2 + MSG_ADV / 2, MSG_Y = (74 - 9.5) * 14;
const bigLetters = [];
const CAM_D = 7.0, CAM_Y = 1.165, HOR = 0.53 * H, F = 1262.0 * H / 1036;
const DIM = [96, 104, 122], ACCENT = "rgb(255,196,90)", SIGN = "rgb(176,168,196)";

// ---------- seeded random ----------
function mulberry(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
let rnd = mulberry(7);
const uni = (a, b) => a + (b - a) * rnd();
let spare = null;
function gauss() { if (spare !== null) { const s = spare; spare = null; return s; } let u = 0, v = 0; while (u === 0) u = rnd(); v = rnd(); const m = Math.sqrt(-2 * Math.log(u)); spare = m * Math.sin(TAU * v); return m * Math.cos(TAU * v); }

const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
function envelope(y) { const u = clamp((y - Y0) / (Y1 - Y0), 0, 1); return R_BASE * Math.pow(1 - u, 0.92) * (1 + 0.08 * Math.sin(u * Math.PI)); }
function growTime(y) { return T_GROW[0] + (T_GROW[1] - T_GROW[0]) * clamp((y - GROUND) / (Y1 - GROUND), 0, 1); }
function fibSphere(n) { const out = []; for (let i = 0; i < n; i++) { const k = i + 0.5, phi = Math.acos(1 - 2 * k / n), th = Math.PI * (1 + Math.sqrt(5)) * k; out.push([Math.cos(th) * Math.sin(phi), Math.cos(phi), Math.sin(th) * Math.sin(phi)]); } return out; }

// ---------- particle store ----------
const A = { px: [], py: [], pz: [], nx: [], ny: [], nz: [], r: [], g: [], b: [], k: [], t0: [], base: [], ph: [], cx: [], cy: [], cz: [], pop: [] };
function add(x, y, z, nx, ny, nz, c, kind, t0, base = 1, ph = 0, ctr = null, pop = 0) {
  const l = Math.hypot(nx, ny, nz) || 1;
  A.px.push(x); A.py.push(y); A.pz.push(z);
  A.nx.push(nx / l); A.ny.push(ny / l); A.nz.push(nz / l);
  A.r.push(c[0]); A.g.push(c[1]); A.b.push(c[2]);
  A.k.push(kind); A.t0.push(t0); A.base.push(base); A.ph.push(ph);
  A.cx.push(ctr ? ctr[0] : x); A.cy.push(ctr ? ctr[1] : y); A.cz.push(ctr ? ctr[2] : z); A.pop.push(pop);
}

function build() {
  rnd = mulberry(7); spare = null;
  const tips = [];
  // needles: whorls of drooping branches, denser and longer at the bottom
  for (let i = 0; i < 24; i++) {
    const y = (Y0 + 0.02) + (Y1 - 0.06 - Y0 - 0.02) * i / 23;
    const u = (y - Y0) / (Y1 - Y0), R = envelope(y) + 0.05, nb = Math.floor(6 + 12 * (1 - u));
    for (let b = 0; b < nb; b++) {
      const a = TAU * (b + 0.5 * rnd()) / nb + i * 0.77, L = R * uni(0.85, 1.08), n = Math.floor(25 + 270 * L);
      const ca = Math.cos(a), sa = Math.sin(a);
      for (let j = 0; j < n; j++) {
        const s = Math.pow(rnd(), 0.65), spread = (0.025 + 0.09 * s) * gauss(), sl = s * L;
        const x = ca * sl - sa * spread, z = sa * sl + ca * spread;
        const yy = y + 0.06 * sl - 0.20 * sl * sl + 0.012 * gauss();
        let nx = ca * 0.75 + 0.3 * gauss(), ny = 0.55 + 0.3 * gauss(), nz = sa * 0.75 + 0.3 * gauss();
        const nl = Math.hypot(nx, ny, nz);
        const ao = (0.30 + 0.70 * Math.pow(s, 1.3)) * uni(0.75, 1.1);
        const snow = s > 0.5 && rnd() < 0.06 * s && ny / nl > 0.5;
        const q = rnd();
        const col = snow ? WHITE : [0.10 + 0.10 * q, 0.55 + 0.30 * q, 0.20 + 0.10 * q];
        add(x, yy, z, nx, ny, nz, col, NEEDLE, growTime(y) + 0.45 * s, snow ? 1 : ao);
      }
      const tl = 0.93 * L;
      tips.push([ca * tl, y + 0.06 * tl - 0.20 * tl * tl, sa * tl]);
    }
  }
  // dark inner cone so nothing shows through the branches
  for (let j = 0; j < 14000; j++) {
    const y = Y0 + (Y1 - 0.1 - Y0) * rnd(), phi = rnd() * TAU, r = 0.78 * envelope(y);
    add(Math.cos(phi) * r, y, Math.sin(phi) * r, Math.cos(phi), 0.3, Math.sin(phi), [0.10, 0.42, 0.16], NEEDLE, growTime(y) + 0.2, 0.75);
  }
  // trunk
  for (let j = 0; j < 1500; j++) {
    const y = GROUND + rnd() * (Y0 + 0.1 - GROUND), phi = rnd() * TAU;
    const bark = 0.75 + 0.25 * Math.sign(Math.sin(phi * 30 + y * 5));
    add(Math.cos(phi) * 0.08, y, Math.sin(phi) * 0.08, Math.cos(phi), 0, Math.sin(phi), [0.42 * bark, 0.26 * bark, 0.14 * bark], TRUNK, growTime(y));
  }
  // tinsel garland: a gold spiral drooping in swags between hanging points
  const NG = 2600, turns = 3.6;
  for (let rep = 0; rep < 4; rep++) for (let j = 0; j < NG; j++) {
    const u = j / (NG - 1), yg = Y0 + 0.15 + (Y1 - Y0 - 0.45) * u, ag = TAU * turns * u + 0.9;
    const swag = -0.07 * Math.abs(Math.sin(ag * 2.5)), rg = envelope(yg) + 0.07;
    add(Math.cos(ag) * rg + 0.016 * gauss(), yg + swag + 0.016 * gauss(), Math.sin(ag) * rg + 0.016 * gauss(),
      Math.cos(ag) + 0.6 * gauss(), 0.3 + 0.6 * gauss(), Math.sin(ag) + 0.6 * gauss(),
      GOLD, TINSEL, T_GARLAND[0] + u * (T_GARLAND[1] - T_GARLAND[0]), 1, rnd());
  }
  // baubles: half red, half gold
  const sphere = fibSphere(160);
  for (let k = 0; k < 34; k++) {
    const u = (k + rnd()) / 34, y = Y0 + 0.08 + u * (Y1 - Y0 - 0.38), a = k * 2.39996 + rnd() * 0.4;
    const e = envelope(y), c = [Math.cos(a) * e, y - 0.03, Math.sin(a) * e], rad = 0.058 + 0.032 * (1 - u);
    const col = k % 2 === 0 ? RED : BAUBLE_GOLD, t0 = T_BALLS[0] + rnd() * (T_BALLS[1] - T_BALLS[0]);
    for (const p of sphere) add(c[0] + p[0] * rad, c[1] + p[1] * rad, c[2] + p[2] * rad, p[0], p[1], p[2], col, BALL, t0, 1, 0, c, 1);
  }
  // fairy lights on the branch tips
  const idx = tips.map((_, i) => i);
  for (let i = idx.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [idx[i], idx[j]] = [idx[j], idx[i]]; }
  const bulb = fibSphere(16);
  for (const ti of idx.slice(0, 170)) {
    const c = tips[ti], t0 = T_LIGHTS[0] + rnd() * (T_LIGHTS[1] - T_LIGHTS[0]);
    const col = rnd() < 0.8 ? WARM : [1, 0.95, 0.85], ph = rnd();
    for (const p of bulb) add(c[0] + p[0] * 0.012, c[1] + p[1] * 0.012, c[2] + p[2] * 0.012, p[0], p[1], p[2], col, LIGHT, t0, 1, ph, c, 1);
  }
  // presents: boxes with a crossed ribbon and a bow
  const gifts = [[0.3, 1.70, 0.34, 0.32, 0.32, 0.4, RED, GOLD], [1.5, 1.80, 0.28, 0.36, 0.28, 0.9, WHITE, RED],
    [2.6, 1.68, 0.38, 0.24, 0.30, 1.0, GOLD, RED], [3.7, 1.80, 0.28, 0.36, 0.28, 0.3, BLUE_BOX, GOLD],
    [4.7, 1.72, 0.34, 0.30, 0.34, 0.1, RED, GOLD], [5.6, 1.85, 0.26, 0.32, 0.26, 0.7, GREEN_BOX, RED]];
  const loop = fibSphere(80);
  gifts.forEach(([a, dist, w, h, d, rot, body, rib], gi) => {
    const areas = [w * d, h * d, h * d, h * w, h * w], tot = areas.reduce((s, v) => s + v, 0);
    const m = Math.floor(5000 * tot), cr = Math.cos(rot), sr = Math.sin(rot);
    const ctr = [Math.cos(a) * dist, GROUND, Math.sin(a) * dist], pc = [ctr[0], ctr[1] + h / 2, ctr[2]];
    const t0 = T_GIFTS[0] + (T_GIFTS[1] - T_GIFTS[0]) * gi / (gifts.length - 1);
    const put = (lx, ly, lz, nx, ny, nz, col, base) =>
      add(cr * lx - sr * lz + ctr[0], ly + ctr[1], sr * lx + cr * lz + ctr[2], cr * nx - sr * nz, ny, sr * nx + cr * nz, col, GIFT, t0, base, 0, pc, 1);
    for (let j = 0; j < m; j++) {
      let r = rnd() * tot, face = 0; while (face < 4 && r > areas[face]) { r -= areas[face]; face++; }
      const fa = rnd() - 0.5, fb = rnd() - 0.5;
      let lx, ly, lz, n;
      if (face === 0) { lx = fa * w; ly = h; lz = fb * d; n = [0, 1, 0]; }
      else if (face === 1) { lx = w / 2; ly = (fb + 0.5) * h; lz = fa * d; n = [1, 0, 0]; }
      else if (face === 2) { lx = -w / 2; ly = (fb + 0.5) * h; lz = fa * d; n = [-1, 0, 0]; }
      else if (face === 3) { lx = fa * w; ly = (fb + 0.5) * h; lz = d / 2; n = [0, 0, 1]; }
      else { lx = fa * w; ly = (fb + 0.5) * h; lz = -d / 2; n = [0, 0, -1]; }
      const ribbon = Math.abs(lx) < 0.022 || Math.abs(lz) < 0.022;
      put(lx, ly, lz, n[0], n[1], n[2], ribbon ? rib : body, uni(0.55, 1.15));
    }
    for (const sx of [-1, 1]) for (const p of loop)
      put(p[0] * 0.05 + sx * 0.045, p[1] * 0.03 + h + 0.025, p[2] * 0.025, p[0], p[1], p[2], rib, 1);
  });
  const P = {};
  for (const key in A) P[key] = key === "k" || key === "pop" ? Int8Array.from(A[key]) : Float32Array.from(A[key]);
  P.n = A.px.length;
  return P;
}
const P = build();

// ---------- glyph ramps ----------
const RAMPS = [" .-~=\"^*vxo%&X#8WM", " .:|!I#H#", " .-~==+*#@", " .:%&#@@@", "  .*##@@", " .-=xX%#8@"]
  .map(r => Array.from(r, ch => ch.charCodeAt(0)));
const LD = (() => { const v = [-0.45, 0.65, -0.62], l = Math.hypot(...v); return v.map(x => x / l); })();
const BIAS = [0, 0, 0.035, 0.02, 0.07, 0];

// ---------- background: ground + falling snow ----------
const NC = COLS * ROWS;
const gChar = new Uint8Array(NC), gLum = new Float32Array(NC);
for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
  const ypx = (r + 0.5) * CH;
  if (ypx > HOR + 2) {
    const z = F * CAM_Y / Math.max(ypx - HOR, 1), fade = clamp(1.2 - (z - CAM_D + 2.5) / 16, 0.12, 1);
    gChar[r * COLS + c] = (c + r) % 2 === 0 ? 45 : 46; gLum[r * COLS + c] = 0.55 * fade;
  }
}
const snowR = mulberry(3), NF = 700, FL = [];
const flakeChars = Array.from("++++**..'", ch => ch.charCodeAt(0));
for (let i = 0; i < NF; i++) FL.push({ x: snowR() * COLS, y: snowR() * ROWS, v: 2 + 4.5 * snowR(), s: snowR() * TAU, b: 0.45 + 0.7 * snowR(), c: flakeChars[Math.floor(snowR() * flakeChars.length)] });

// ---------- per-frame buffers ----------
const ch = new Uint16Array(NC), cr = new Float32Array(NC), cg = new Float32Array(NC), cb = new Float32Array(NC);
const gr = new Float32Array(NC), gg = new Float32Array(NC), gb = new Float32Array(NC);
const zb = new Float32Array(NC), win = new Int32Array(NC);
const smooth = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };

function setCell(i, code, r, g, b) { ch[i] = code; cr[i] = r; cg[i] = g; cb[i] = b; }

function frame(t) {
  const info = { lights: 0, letters: 0 };
  for (let i = 0; i < NC; i++) { ch[i] = gChar[i]; const l = gLum[i] / 255; cr[i] = DIM[0] * l; cg[i] = DIM[1] * l; cb[i] = DIM[2] * l; gr[i] = gg[i] = gb[i] = 0; }
  // snow
  for (const f of FL) {
    const y = ((f.y + f.v * t) % (ROWS + 2) + ROWS + 2) % (ROWS + 2) - 1;
    const x = (((f.x + 0.8 * Math.sin(t * 0.9 + f.s)) % COLS) + COLS) % COLS;
    const r = Math.floor(y), c = Math.floor(x);
    if (r < 0 || r >= ROWS) continue;
    const tw = f.b * (0.6 + 0.4 * Math.sin(t * 3 + f.s * 5));
    setCell(r * COLS + c, f.c, Math.min(1, 0.85 * tw), Math.min(1, 0.88 * tw), Math.min(1, 0.95 * tw));
  }

  // particles: project + z-buffer (nearest wins)
  const th = SPIN * t, cT = Math.cos(th), sT = Math.sin(th);
  zb.fill(Infinity); win.fill(-1);
  const { px, py, pz, k, t0, pop, cx, cy, cz } = P;
  let lights = 0;
  for (let i = 0; i < P.n; i++) {
    const a = t - t0[i];
    if (a < 0) continue;
    const kind = k[i];
    if (kind === LIGHT) lights++;
    let x = px[i], y = py[i], z = pz[i];
    if (pop[i] && a < 0.35) {
      const s = a / 0.35 - 1, back = 1 + 2.70158 * s * s * s + 1.70158 * s * s;
      x = cx[i] + (x - cx[i]) * back; y = cy[i] + (y - cy[i]) * back; z = cz[i] + (z - cz[i]) * back;
    }
    const xr = x * cT + z * sT, zr = -x * sT + z * cT, depth = zr + CAM_D;
    const col = Math.floor((W / 2 + F * xr / depth) / CW), row = Math.floor((HOR - F * (y - CAM_Y) / depth) / CH);
    if (col < 0 || col >= COLS || row < 0 || row >= ROWS) continue;
    const ci = row * COLS + col, d = depth - BIAS[kind];
    if (d < zb[ci]) { zb[ci] = d; win[ci] = i; }
  }
  info.lights = Math.floor(lights / 16);

  for (let ci = 0; ci < NC; ci++) {
    const i = win[ci];
    if (i < 0) continue;
    const kind = k[i], a = t - t0[i];
    const nx = P.nx[i] * cT + P.nz[i] * sT, nz = -P.nx[i] * sT + P.nz[i] * cT, ny = P.ny[i];
    const diff = clamp(nx * LD[0] + ny * LD[1] + nz * LD[2], 0, 1), facing = clamp(-nz, 0, 1);
    let lum = P.base[i] * (0.38 + 0.62 * diff) * (0.8 + 0.2 * facing), glint = 0;
    if (kind === TINSEL) { glint = Math.pow(clamp(Math.sin(t * 6 + P.ph[i] * TAU * 7), 0, 1), 12); lum = 0.25 + 0.45 * diff + 0.6 * glint; }
    else if (kind === BALL) lum = 0.25 + 0.6 * diff + 0.8 * Math.pow(diff, 18);
    else if (kind === LIGHT) lum = 0.62 + 0.38 * Math.sin(t * 4 + P.ph[i] * TAU);
    else if (kind === GIFT) lum = (0.35 + 0.55 * diff) * P.base[i];
    let r = P.r[i], g = P.g[i], b = P.b[i];
    const fl = Math.pow(clamp(1 - a / 0.5, 0, 1), 1.5);            // white pop when a particle appears
    r = r * (1 - fl) + fl; g = g * (1 - fl) + fl; b = b * (1 - fl) + fl;
    lum = clamp(Math.max(lum, fl), 0, 1);
    const rmp = RAMPS[kind], gi = rmp[clamp(Math.floor(lum * (rmp.length - 1) + 0.5), 1, rmp.length - 1)];
    const br = (kind === LIGHT || kind === BALL) ? 0.55 + 0.6 * lum : 0.45 + 0.75 * lum;
    r = Math.min(1, r * br); g = Math.min(1, g * br); b = Math.min(1, b * br);
    setCell(ci, gi, r, g, b);
    const em = kind === LIGHT ? (a > 0.5 ? 0.35 : 0) : kind === TINSEL ? 0.12 * glint : 0;
    if (em > 0) { gr[ci] = r * em; gg[ci] = g * em; gb[ci] = b * em; }
  }

  // star on top
  if (t > T_STAR) {
    const on = smooth((t - T_STAR) / 0.3), flash = Math.pow(clamp(1 - (t - T_STAR) / 1.0, 0, 1), 2);
    const y = Y1 + 0.09, depth = CAM_D;               // the star sits on the rotation axis
    const sx = W / 2 / CW, sy = (HOR - F * (y - CAM_Y) / depth) / CH;
    star(sx, sy, (2.4 + 2.6 * on) * (1 + 0.05 * Math.sin(t * 2)), t, on, flash);
  }

  // message: big letters appear one by one while the tree is being built
  bigLetters.length = 0;
  const tints = [RED, GOLD, GREEN_BOX];
  let shownRight = -1;
  for (let i = 0, j = 0; i < MESSAGE.length; i++) {
    const chh = MESSAGE[i];
    if (chh === " ") continue;
    const tj = T_MSG[0] + (T_MSG[1] - T_MSG[0]) * j / (MSG_N - 1);
    j++;
    const a = t - tj;
    if (a < 0) continue;
    const s = clamp(a / 0.35, 0, 1) - 1, scale = 1 + 2.70158 * s * s * s + 1.70158 * s * s;
    const fl = Math.pow(clamp(1 - a / 0.5, 0, 1), 1.5);
    const tint = tints[(Math.floor(j / 2) + Math.floor(t * 1.5)) % 3], v = 0.85 + 0.25 * Math.sin(t * 5 + i);
    const rgb = tint.map(c => Math.min(1, c * v * (1 - fl) + fl));
    const x = MSG_X0 + i * MSG_ADV;
    bigLetters.push({ chh, x, scale, rgb, fl });
    shownRight = Math.max(shownRight, x + MSG_ADV / 2);
  }
  if (shownRight > 0) {                                  // clear a band behind the letters
    const c0 = Math.max(Math.floor((MSG_X0 - MSG_ADV) / CW), 0), c1 = Math.min(Math.ceil((shownRight + MSG_ADV / 2) / CW), COLS);
    const r0 = Math.floor((MSG_Y - MSG_PX * 0.8) / CH), r1 = Math.ceil((MSG_Y + MSG_PX * 0.8) / CH);
    for (let r = Math.max(r0, 0); r < Math.min(r1, ROWS); r++) for (let c = c0; c < c1; c++) ch[r * COLS + c] = 0;
  }
  for (let i = 0; i < NC; i++) if (ch[i] > 32) info.letters++;
  return info;
}

function inPoly(px, py, poly) {
  let res = false;
  for (let i = 0; i < poly.length; i++) {
    const [x1, y1] = poly[i], [x2, y2] = poly[(i + 1) % poly.length];
    if ((y1 > py) !== (y2 > py) && px < (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1) res = !res;
  }
  return res;
}

function star(cx, cy, size, t, on, flash) {
  const asp = CW / CH, tint = GOLD.map(v => v + (1 - v) * flash);
  const power = (0.55 + 0.45 * on) * (1 + 1.6 * flash);
  // thin rays first, then a filled five-pointed star on top
  for (let k = 0; k < 8; k++) {
    const ang = k * TAU / 8 + 0.10 * Math.sin(t * 0.7);
    if (Math.sin(ang) < -0.3) continue;              // no rays down into the tree
    let reach = size * (3.0 + 0.8 * Math.sin(t * 3 + k * 1.3)) * (k % 2 === 0 ? 1 : 0.55) * power;
    if (Math.abs(Math.cos(ang)) < 0.3) reach *= 1 + 9 * flash + 2;
    const deg = ((ang * 180 / Math.PI) % 180 + 180) % 180;
    const code = "-|/\\".charCodeAt([0, 2, 1, 3][Math.round(deg / 45) % 4]);
    for (let s = size * 1.1; s < reach; s += 0.5) {
      const y = Math.round(cy - Math.sin(ang) * s * asp), x = Math.round(cx + Math.cos(ang) * s);
      if (y < 0 || y >= ROWS || x < 0 || x >= COLS) continue;
      const ci = y * COLS + x, f = Math.pow(1 - s / reach, 1.3), v = f * (0.35 + 0.65 * flash) * (0.5 + 0.5 * on);
      if (v > 0.05 && v > Math.max(cr[ci], cg[ci], cb[ci]) * 0.8) {
        const m = 0.25 + 0.9 * v;
        setCell(ci, code, Math.min(1, tint[0] * m), Math.min(1, tint[1] * m), Math.min(1, tint[2] * m));
      }
    }
  }
  const pts = [];
  for (let i = 0; i < 10; i++) {
    const r = i % 2 === 0 ? size : size * 0.45, a = Math.PI / 2 + i * TAU / 10;
    pts.push([cx + r * Math.cos(a), cy - r * Math.sin(a) * asp]);
  }
  for (let y = Math.max(Math.floor(cy - size * asp - 1), 0); y < Math.min(Math.floor(cy + size * asp + 2), ROWS); y++)
    for (let x = Math.max(Math.floor(cx - size - 1), 0); x < Math.min(Math.floor(cx + size + 2), COLS); x++) {
      if (!inPoly(x + 0.5, y + 0.5, pts)) continue;
      const d = Math.hypot(x + 0.5 - cx, (y + 0.5 - cy) / asp) / size, v = 1 - 0.25 * d, ci = y * COLS + x;
      setCell(ci, d < 0.35 ? 64 : 35, Math.min(1, tint[0] * v), Math.min(1, tint[1] * v), Math.min(1, tint[2] * v));
      const gv = 0.25 + 0.8 * flash;
      gr[ci] = tint[0] * gv; gg[ci] = tint[1] * gv; gb[ci] = tint[2] * gv;
    }
}

// ---------- drawing ----------
const cv = document.getElementById("c"), ctx = cv.getContext("2d");
const gcv = document.createElement("canvas"); gcv.width = COLS; gcv.height = ROWS;
const gctx = gcv.getContext("2d"), gimg = gctx.createImageData(COLS, ROWS);
const MONO = 'Consolas, Menlo, "DejaVu Sans Mono", "Courier New", monospace';
const STR = Array.from({ length: 128 }, (_, i) => String.fromCharCode(i));
let dpr = 1;

function resize() {
  const hint = document.getElementById("hint").offsetHeight + 6;
  const vw = window.innerWidth, vh = window.innerHeight - hint;
  const s = Math.min(vw / W, vh / H);
  cv.style.width = Math.floor(W * s) + "px"; cv.style.height = Math.floor(H * s) + "px";
  dpr = Math.min(2, (window.devicePixelRatio || 1) * s);
  dpr = Math.max(dpr, 0.5);
  cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
}
window.addEventListener("resize", resize);
resize();

function draw(t, info, paused) {
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.globalCompositeOperation = "source-over";
  ctx.fillStyle = "#06080e"; ctx.fillRect(0, 0, W, H);
  ctx.font = "bold 15px " + MONO; ctx.textAlign = "center"; ctx.textBaseline = "middle";
  let last = "";
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const i = r * COLS + c;
    if (ch[i] <= 32) continue;
    const fs = "rgb(" + (cr[i] * 255 | 0) + "," + (cg[i] * 255 | 0) + "," + (cb[i] * 255 | 0) + ")";
    if (fs !== last) { ctx.fillStyle = fs; last = fs; }
    ctx.fillText(STR[ch[i]] || String.fromCharCode(ch[i]), c * CW + CW / 2, r * CH + CH / 2 + 1);
  }
  // big message letters
  ctx.font = "bold " + MSG_PX + "px " + MONO;
  for (const L of bigLetters) {
    const col = "rgb(" + (L.rgb[0] * 255 | 0) + "," + (L.rgb[1] * 255 | 0) + "," + (L.rgb[2] * 255 | 0) + ")";
    ctx.save();
    ctx.translate(L.x, MSG_Y);
    ctx.scale(L.scale, L.scale);
    ctx.shadowColor = col; ctx.shadowBlur = 8 + 18 * L.fl;
    ctx.fillStyle = col;
    ctx.fillText(L.chh, 0, 2);
    ctx.restore();
  }
  // soft glow
  const d = gimg.data;
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const i = r * COLS + c;
    let R = gr[i], G = gg[i], B = gb[i];
    const nb = [i - 1, i + 1, i - COLS, i + COLS];
    for (const j of nb) if (j >= 0 && j < NC) { R += 0.15 * gr[j]; G += 0.15 * gg[j]; B += 0.15 * gb[j]; }
    d[i * 4] = Math.min(255, R * 0.30 * 255); d[i * 4 + 1] = Math.min(255, G * 0.30 * 255); d[i * 4 + 2] = Math.min(255, B * 0.30 * 255); d[i * 4 + 3] = 255;
  }
  gctx.putImageData(gimg, 0, 0);
  ctx.globalCompositeOperation = "lighter"; ctx.imageSmoothingEnabled = true;
  ctx.drawImage(gcv, 0, 0, W, H);
  ctx.globalCompositeOperation = "source-over";
  // HUD
  ctx.font = "13px " + MONO; ctx.textBaseline = "alphabetic";
  ctx.textAlign = "right"; ctx.fillStyle = ACCENT;
  const dot = (Math.floor(t * 2) % 2 === 0 || paused) ? "● " : "  ";
  ctx.fillText(dot + "t " + t.toFixed(2).padStart(5, "0") + "s" + (paused ? "  paused" : ""), W - 12, 22);
  ctx.textAlign = "left";
  const y = H - 50;
  ctx.fillStyle = SIGN; ctx.fillText("ascii christmas tree", 10, y);
  ctx.fillStyle = "rgb(96,104,122)";
  const rot = ((SPIN * t * 180 / Math.PI) % 360).toFixed(2).padStart(6, "0");
  ctx.fillText("rotation " + rot + "°      lights · " + info.lights, 10, y + 20);
  ctx.fillText("letters " + info.letters.toLocaleString("en-US"), 10, y + 40);
}

// ---------- loop ----------
let t = 0, paused = false, prev = performance.now();
function tick(now) {
  const dt = Math.min((now - prev) / 1000, 0.1); prev = now;
  if (!paused) { t += dt; if (t >= LOOP) t = 0; }
  const info = frame(t);
  draw(t, info, paused);
  requestAnimationFrame(tick);
}
cv.addEventListener("click", () => { paused = !paused; });
window.addEventListener("keydown", e => {
  if (e.code === "Space") { paused = !paused; e.preventDefault(); }
  else if (e.key === "r" || e.key === "R") t = 0;
});
requestAnimationFrame(tick);
})();
