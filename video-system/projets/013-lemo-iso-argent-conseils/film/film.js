// 013 · « L'argent ne suffit pas » — Isometric Infographic (Lemo-Opuscar style), 1080 × 1920, Géomètre Topo.
// One floating board: money piles up alone; a route of advice links the projects; each station comes to life.
// Every time comes from timeline.json (voice word times), so picture, subtitles and sound share one source.
import { Iso, PAL, tri, mix, hex, clamp, lerp, seg, ss, eo, eio, back, hash, TAU, pin, ring, cutLine, haloText, person } from './engine.js';

export const W = 1080, H = 1920;
let TL = null, K = null;
export let DUR = 24;
let LOGO = null;
export function setup(tl, logo) { TL = tl; K = tl.K; DUR = tl.END; LOGO = logo; buildCam(); }

const FONT = 'Jost';
const BG = '#F3ECDF', INK = PAL.ink, PAPER = '#FBF6EC';
const SUN = '#F2B705', NAVY = '#0D1B4B';
const S = 40;                                    // board size (world units)
const COL = {
  grass: tri('#BCD3A8', .16, .18), coin: tri('#E3B54E', .24, .24), note: tri('#A3C99D', .2, .22),
  laterite: tri('#DE9C73', .16, .2), plate: ['#FCF8F0', '#EFE6D6', '#DCCFB8'],
  wall: tri('#F3EADB', .2, .16), roof: tri('#CD6E50', .16, .22), win: tri('#5E7FA6', .1, .2),
  lotA: tri('#CFE2BC', .16, .18), lotB: tri('#ECDDB9', .16, .18), lotC: tri('#D9E8D5', .16, .18),
  borne: tri('#F7F3EA', .05, .22), borneTop: tri('#D2483E', .15, .22),
  tree: tri('#86B47A', .2, .22), tree2: tri('#9CC08A', .2, .22), trunk: tri('#A07D5A', .1, .2),
  house: tri('#EFE3CF', .2, .16), houseRoof: tri('#B7836A', .16, .2), q: tri('#9AA7C9', .2, .2),
  guide: '#1F3A78', station: tri('#F2B705', .2, .2),
};

// ---------- layout (world units; x → down-right, y → down-left on screen) ----------
const MONEY = [11.5, 11.5];
const ST = {
  s1: { x0: 24.5, y0: 4.5, x1: 34.5, y1: 13.5, label: 'SÉCURITÉ FONCIÈRE', dir: -1 },
  s2: { x0: 23.5, y0: 22.5, x1: 36.5, y1: 35.5, label: 'LOTISSEMENT', dir: 1 },
  s3: { x0: 5.5, y0: 23.5, x1: 15.5, y1: 33.5, label: 'CONSTRUCTION', dir: -1 },
  s4: { x0: 3, y0: 3, x1: 8.5, y1: 8.5, label: 'OU AUTRE', dir: -1 },
};
const ctr = s => [(s.x0 + s.x1) / 2, (s.y0 + s.y1) / 2];
// the route of advice: money → 1 → 2 → 3 (along the two roads)
const ROUTE = [[15, 11.5], [20, 11.5], [20, 9], [29.5, 9], [29.5, 18], [30, 18], [30, 29], [20, 29], [20, 28.5], [10.5, 28.5]];
const ROUTE_STOPS = [3, 6, 9];                    // indices of the three station centres in ROUTE
const routeLen = (() => { const d = [0]; for (let i = 1; i < ROUTE.length; i++) d.push(d[i - 1] + Math.hypot(ROUTE[i][0] - ROUTE[i - 1][0], ROUTE[i][1] - ROUTE[i - 1][1])); return d; })();
function routeAt(u) { // u in [0, total length] → point
  const L = routeLen; u = clamp(u, 0, L[L.length - 1]);
  for (let i = 1; i < L.length; i++) if (u <= L[i]) { const f = (u - L[i - 1]) / (L[i] - L[i - 1] || 1); return [lerp(ROUTE[i - 1][0], ROUTE[i][0], f), lerp(ROUTE[i - 1][1], ROUTE[i][1], f)]; }
  return ROUTE[ROUTE.length - 1];
}
// route progress (length units) at time t: the head reaches each station on its cue word
function routeU(t) {
  const L = routeLen, stops = [0, L[ROUTE_STOPS[0]], L[ROUTE_STOPS[1]], L[ROUTE_STOPS[2]]];
  const ts = [K.ROUTE0, K.STEP1, K.STEP2, K.STEP3];
  if (t <= ts[0]) return 0;
  for (let i = 1; i < 4; i++) if (t <= ts[i]) return lerp(stops[i - 1], stops[i], eio((t - ts[i - 1]) / (ts[i] - ts[i - 1])));
  return stops[3];
}

// trees and neighbour houses (deterministic), kept off roads and stations
const free = (x, y, m = 1.2) => !(Math.abs(x - 20) < 1 + m || Math.abs(y - 18) < 1 + m) && !Object.values(ST).some(s => x > s.x0 - m && x < s.x1 + m && y > s.y0 - m && y < s.y1 + m) && Math.hypot(x - MONEY[0], y - MONEY[1]) > 5.5;
const TREES = []; for (let i = 0; TREES.length < 26 && i < 400; i++) { const x = 1.5 + hash(i * 3.7) * 37, y = 1.5 + hash(i * 9.1 + 2) * 37; if (free(x, y)) TREES.push([x, y, .7 + hash(i * 5.3) * .6, hash(i * 1.9) > .5]); }
const HOUSES = [[37.5, 15.5, 0], [2.5, 15, 1], [37, 2.5, 0], [2.5, 37, 1], [17, 37.5, 0]].filter(h => free(h[0], h[1], .3));

// ---------- camera: keyed (t, x, y, z, k); position eased, zoom in log space ----------
let CAMK = [];
function buildCam() {
  const wide = [20, 20, -4.1, 14.6];
  const m = [MONEY[0], MONEY[1], 1.2];
  const c1 = ctr(ST.s1), c2 = ctr(ST.s2), c3 = ctr(ST.s3);
  CAMK = [
    [0, m[0], m[1], m[2] - 1.6, 46],
    [K.HOOK1, m[0], m[1], m[2] - 2.6, 24],
    [K.SEC - .3, 17, 17, -5.6, 14.0],
    [K.L1END, ...wide],
    [K.L2START, 16, 16, -5.2, 15.2],                         // breath: a slow push toward the money
    [K.STEP1, c1[0] - 1, c1[1] + 2, -4.2, 17.5],               // follow the route head
    [K.STEP2, c2[0] - 2, c2[1] - 1, -4.2, 16.5],
    [K.STEP3, c3[0] + 2, c3[1] - 1, -4.2, 16.5],
    [K.VERIF0 - .2, c1[0], c1[1] + 1.5, -2.6, 27],              // push in on the parcel
    [K.VERIF1, c1[0], c1[1] + 1.5, -2.6, 28],
    [K.SUIVI0, c3[0] + 3.5, c3[1] - 1, -3.2, 21],               // the building and the lots
    [K.SUIVI1, c3[0] + 6, c3[1] - .5, -3.6, 19.5],
    [K.CONTACT0, c3[0] + 6.5, c3[1] - .5, -3.7, 19.2],
    [K.CONTACT0 + 1.3, ...wide],                              // fast log pull-out
    [K.END, 20, 20, -7.9, 12.6],
  ];
}
function camAt(t) {
  const k = CAMK; if (t <= k[0][0]) return { x: k[0][1], y: k[0][2], z: k[0][3], k: k[0][4] };
  for (let i = 1; i < k.length; i++) if (t <= k[i][0]) {
    const a = k[i - 1], b = k[i], f = eio((t - a[0]) / (b[0] - a[0] || 1));
    return { x: lerp(a[1], b[1], f), y: lerp(a[2], b[2], f), z: lerp(a[3], b[3], f), k: Math.exp(lerp(Math.log(a[4]), Math.log(b[4]), f)) };
  }
  const e = k[k.length - 1]; return { x: e[1], y: e[2], z: e[3], k: e[4] };
}

// ---------- coins: an Isotype pile, one coin per beat, accelerating ----------
const COINS = (() => { // 5 stacks of coins + 2 bundles of notes, in fill order
  const out = [], stacks = [[-1.4, -1.0], [.4, -1.6], [1.6, .2], [-.4, .6], [-2.0, 1.2]];
  const heights = [6, 5, 4, 5, 3];
  let n = 0; for (let lvl = 0; lvl < 6; lvl++) stacks.forEach((s, i) => { if (lvl < heights[i]) out.push({ kind: 'coin', x: MONEY[0] + s[0], y: MONEY[1] + s[1], z: lvl * .34, n: n++ }); });
  out.push({ kind: 'note', x: MONEY[0] + 2.4, y: MONEY[1] - 2.2, z: 0, n: n++ }); out.push({ kind: 'note', x: MONEY[0] + 2.4, y: MONEY[1] - 2.2, z: .5, n: n++ });
  out.push({ kind: 'note', x: MONEY[0] - 3.4, y: MONEY[1] - 2.6, z: 0, n: n++ });
  return out;
})();
export const COIN_TIMES = (() => { // accelerating arrivals: 0.42 s → 0.06 s apart
  const t = []; let at = .35, d = .42; for (let i = 0; i < COINS.length; i++) { t.push(+at.toFixed(3)); at += d; d = Math.max(.06, d * .82); } return t;
})();
function drawMoney(iso, t) {
  iso.keep = true;
  COINS.forEach((c, i) => {
    const t0 = COIN_TIMES[i]; if (t < t0 - .35) return;
    const f = clamp((t - (t0 - .35)) / .35), drop = (1 - eo(f)) * 7;               // falls 7 units, lands at t0
    const sq = t >= t0 ? 1 - .2 * Math.exp(-(t - t0) * 18) * Math.sin((t - t0) * 40) : 1;  // squash on landing
    iso.push(c.x, c.y, c.z + drop, 0, 1);
    if (c.kind === 'coin') iso.cyl(0, 0, 0, 1.0, .3 * sq, COL.coin, { n: 22 });
    else { iso.box(-1.25, -.65, 0, 2.5, 1.3, .44 * sq, COL.note); iso.box(-.25, -.66, .02, .5, 1.32, .44 * sq, tri('#F3EADB', .1, .15)); }
    iso.pop();
  });
  iso.keep = false;
}

// ---------- board ----------
function drawBoard(iso) {
  const g = iso.g;
  iso.add(-1e6, () => {
    const sh = [[0, 0, 0], [S, 0, 0], [S, S, 0], [0, S, 0]].map(p => iso.P(p[0] + 3, p[1] + 3, p[2] - 9));
    g.save(); g.filter = `blur(${Math.max(2, iso.cam.k * 2.2)}px)`; iso.poly(sh, 'rgba(120,96,70,0.22)'); g.restore();
    const face = axis => { // front faces: grass, soil, laterite, rock (strata)
      const bands = [[0, -.5, '#A9C394'], [-.5, -2.6, '#C9956A'], [-2.6, -4.6, '#B97F57'], [-4.6, -6.2, '#9C8268']];
      for (const [z0, z1, c] of bands) {
        const p = axis === 'x' ? [[S, 0, z0], [S, S, z0], [S, S, z1], [S, 0, z1]] : [[0, S, z0], [S, S, z0], [S, S, z1], [0, S, z1]];
        iso.poly(p.map(q => iso.P(...q)), tri(c)[axis === 'x' ? 2 : 1]);
      }
      g.save(); for (let i = 0; i < 70; i++) { const s = hash(i * 3.3 + (axis === 'x' ? 1 : 7)) * S, z = -2.9 - hash(i * 7.1) * 3.1; const q = axis === 'x' ? iso.P(S, s, z) : iso.P(s, S, z); g.beginPath(); g.ellipse(q[0], q[1], .16 * iso.cam.k, .08 * iso.cam.k, 0, 0, TAU); g.fillStyle = iso.col(axis === 'x' ? '#8F6D50' : '#A47A58'); g.fill(); } g.restore();
    };
    face('x'); face('y');
    iso.poly([[0, 0], [S, 0], [S, S], [0, S]].map(p => iso.P(p[0], p[1], 0)), COL.grass[0]);
  }, 0);
  // roads (flat, layer 0) with a dashed centre line
  const road = (pts) => iso.flat(pts, 0, '#DDD6C8', { bias: 1 });
  road([[19, 0], [21, 0], [21, S], [19, S]]); road([[0, 17], [S, 17], [S, 19], [0, 19]]);
  iso.add(-8.5e5, () => { const g2 = iso.g; g2.save(); g2.strokeStyle = iso.col('#FBF6EC'); g2.lineWidth = Math.max(1, iso.cam.k * .12); g2.setLineDash([iso.cam.k * .8, iso.cam.k * .7]);
    g2.beginPath(); let a = iso.P(20, 0, 0), b = iso.P(20, S, 0); g2.moveTo(a[0], a[1]); g2.lineTo(b[0], b[1]); a = iso.P(0, 18, 0); b = iso.P(S, 18, 0); g2.moveTo(a[0], a[1]); g2.lineTo(b[0], b[1]); g2.stroke(); g2.restore(); }, 0);
}
function drawScenery(iso, t) {
  for (const [x, y, s, alt] of TREES) { iso.cyl(x, y, 0, .18 * s, .9 * s, COL.trunk, { n: 8 }); iso.sphere(x, y, 1.35 * s, .85 * s, alt ? COL.tree2 : COL.tree); }
  for (const [x, y, r] of HOUSES) { iso.box(x - 1.3, y - 1.1, 0, 2.6, 2.2, 1.5, COL.house); iso.roof(x - 1.3, y - 1.1, 1.5, 2.6, 2.2, 1.0, COL.houseRoof, { ridge: r ? 'y' : 'x', over: .15 }); }
}

// ---------- stations ----------
function plate(iso, s, rise, ins = .6) { // pale plate that rises from the board (motion, never alpha)
  const z = -1.2 * (1 - rise);
  iso.box(s.x0, s.y0, z - .25, s.x1 - s.x0, s.y1 - s.y0, .25 + (rise > 0 ? .02 : 0), COL.plate, { bias: -20 });
  return z;
}
function dashedOutline(iso, s, z, a) {
  if (a <= 0) return; const g = iso.g;
  iso.add(-8e5, () => { const P = [[s.x0, s.y0], [s.x1, s.y0], [s.x1, s.y1], [s.x0, s.y1], [s.x0, s.y0]].map(p => iso.P(p[0], p[1], z + .02)); cutLine(g, P, a, { lw: 2, dash: [8, 6] }); }, 0);
}
const desatOf = (t, on) => { // grey once money stands alone, colour back when the station is reached
  const off = ss(seg(t, K.L1END - .2, K.L1END + .5)); return on === null ? off * .9 : off * .9 * (1 - ss(seg(t, on, on + .5)));
};
function drawS1(iso, t) { // sécurité foncière: laterite parcel, four bornes, check
  const s = ST.s1, rise = back(seg(t, K.SEC - .15, K.SEC + .4), 1.4);
  if (rise <= 0) return; iso.desat = desatOf(t, K.STEP1);
  const z = plate(iso, s, rise);
  const inset = 1.1, P = [s.x0 + inset, s.y0 + inset, s.x1 - inset, s.y1 - inset];
  iso.box(P[0], P[1], z, P[2] - P[0], P[3] - P[1], .12, COL.laterite);
  // bornes drop on « vérifié »
  const corners = [[P[0], P[1]], [P[2], P[1]], [P[2], P[3]], [P[0], P[3]]];
  corners.forEach((c, i) => {
    const t0 = K.BORNES[i]; if (t < t0 - .3) return;
    const f = clamp((t - (t0 - .3)) / .3), zz = z + .12 + (1 - eo(f)) * 5;
    iso.cyl(c[0], c[1], zz, .32, .7, COL.borne, { n: 12 }); iso.cyl(c[0], c[1], zz + .7, .32, .14, COL.borneTop, { n: 12 });
  });
  dashedOutline(iso, { x0: P[0], y0: P[1], x1: P[2], y1: P[3] }, z + .12, seg(t, K.BORNES[0] - .1, K.BORNES[3] + .3));
  iso.desat = 0;
}
function drawS2(iso, t) { // lotissement: lots and cut lines
  const s = ST.s2, rise = back(seg(t, K.LOT - .15, K.LOT + .4), 1.4);
  if (rise <= 0) return; iso.desat = desatOf(t, K.STEP2);
  const z = plate(iso, s, rise);
  const nx = 3, ny = 2, gx = (s.x1 - s.x0 - 1.4) / nx, gy = (s.y1 - s.y0 - 1.4) / ny, cols = [COL.lotA, COL.lotB, COL.lotC];
  const cut = seg(t, K.LOTCUT0, K.LOTCUT1);
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    const x = s.x0 + .7 + i * gx, y = s.y0 + .7 + j * gy, id = i + j * nx, pop = back(clamp(cut * 6 - id * .7), 2.0);
    const h = .1 + .12 * pop;
    iso.box(x + .15, y + .15, z, gx - .3, gy - .3, h, cols[(i + j) % 3]);
    if (pop > .6) { iso.cyl(x + gx * .5, y + gy * .5, z + h, .14, .5 * clamp((pop - .6) / .4), COL.borne, { n: 8 }); }
  }
  // inner lane of the subdivision
  iso.box(s.x0 + .7, s.y0 + .7 + gy - .15, z, s.x1 - s.x0 - 1.4, .3, .1, tri('#DDD6C8'), { bias: -1 });
  iso.desat = 0;
  return { z, gx, gy, cut };
}
function drawS3(iso, t) { // construction: a house rising floor by floor
  const s = ST.s3, rise = back(seg(t, K.CON - .15, K.CON + .4), 1.4);
  if (rise <= 0) return; iso.desat = desatOf(t, K.STEP3);
  const z = plate(iso, s, rise);
  const bx = s.x0 + 2.2, by = s.y0 + 2.2, bw = 5.4, bd = 5.2, fh = 1.6;
  // foundation outline always there (the plan), floors rise on « suivi »
  iso.box(bx - .3, by - .3, z, bw + .6, bd + .6, .14, tri('#D8CDBA'));
  const f1 = back(seg(t, K.FLOORS[0] - .2, K.FLOORS[0] + .25), 1.6), f2 = back(seg(t, K.FLOORS[1] - .2, K.FLOORS[1] + .25), 1.6), rf = back(seg(t, K.FLOORS[2] - .2, K.FLOORS[2] + .3), 1.6);
  const win = (zz) => { iso.box(bx + bw, by + .9, zz + .5, .06, 1.0, .7, COL.win, { bias: .2 }); iso.box(bx + bw, by + 3.2, zz + .5, .06, 1.0, .7, COL.win, { bias: .2 }); iso.box(bx + 1.0, by + bd, zz + .5, 1.0, .06, .7, COL.win, { bias: .2 }); iso.box(bx + 3.3, by + bd, zz + .5, 1.0, .06, .7, COL.win, { bias: .2 }); };
  if (f1 > 0) { const h = fh * f1; iso.box(bx, by, z + .14, bw, bd, h, COL.wall); if (f1 > .95) win(z + .14); }
  if (f2 > 0) { const h = fh * f2; iso.box(bx, by, z + .14 + fh, bw, bd, h, COL.wall); if (f2 > .95) win(z + .14 + fh); }
  if (rf > 0) iso.roof(bx - .1, by - .1, z + .14 + 2 * fh, bw + .2, bd + .2, 1.9 * rf, COL.roof, { ridge: 'x', over: .3 });
  // a crane-like mast while it builds
  const crane = seg(t, K.FLOORS[0] - .6, K.FLOORS[0]) * (1 - seg(t, K.FLOORS[2] + .4, K.FLOORS[2] + .9));
  if (crane > 0) { const hh = 6.5 * eo(crane); iso.box(bx + bw + .6, by - .9, z, .35, .35, hh, tri('#E2B84F')); iso.box(bx + .5, by - .9, z + hh, bw + .5, .3, .3, tri('#E2B84F')); }
  iso.desat = 0;
}
function drawS4(iso, t) { // « ou autre »: a small plate with a question mark
  const s = ST.s4, rise = back(seg(t, K.AUT - .15, K.AUT + .4), 1.4);
  if (rise <= 0) return; iso.desat = desatOf(t, null);
  const z = plate(iso, s, rise);
  const c = ctr(s); iso.text3('?', c[0] + .9, c[1] + 1.6, z + .1, { size: 4.6, plane: 'xz', extrude: .5, tri: COL.q, weight: 600, align: 'center' });
  iso.desat = 0;
}

// ---------- the guide: a surveyor billboard walking the route with his tripod ----------
function drawGuide(iso, t) {
  const a = back(seg(t, K.CONSEILS - .2, K.CONSEILS + .2), 2.2); if (a <= 0) return;
  const u = routeU(t), [x, y] = routeAt(Math.max(0, u - 1.6)), walking = u > 0 && u < routeLen[ROUTE_STOPS[2]];
  const step = Math.floor(t * 12) % 2, bob = walking ? step * .08 : 0;
  iso.keep = true;
  iso.bill(x, y, 0, (g) => {
    g.scale(a, a);
    person(g, { h: 3.6, body: COL.guide, hat: 'cap', hatColor: '#FBF6EC', skin: '#8D5A3B', legs: '#33302C', arm: walking ? .6 + step * .25 : .9, bob, face: 1 });
  }, { r: 3, bias: .5 });
  // tripod + total station carried beside him
  const [tx, ty] = routeAt(Math.max(0, u - 0.7));
  const legs = [[-.45, -.25], [.4, -.3], [0, .5]];
  for (const l of legs) iso.line3([[tx, ty, 1.5 * a], [tx + l[0], ty + l[1], 0]], '#5B4A3A', 2.5, { bias: .4 });
  iso.box(tx - .28, ty - .22, 1.5 * a, .56, .44, .5 * a, tri('#F2B705', .2, .2), { bias: .6 });
  iso.keep = false;
}

// ---------- route of advice (flat decal + ink edges + travelling dot) ----------
function drawRoute(iso, t) {
  const u = routeU(t); if (u <= 0) return; const g = iso.g;
  iso.add(-7.9e5, () => {
    const pts = []; for (let s = 0; s <= u; s += .25) pts.push(routeAt(s)); pts.push(routeAt(u));
    const P = pts.map(p => iso.P(p[0], p[1], .05));
    g.save(); g.lineJoin = 'round'; g.lineCap = 'round';
    g.strokeStyle = INK; g.lineWidth = Math.max(4, iso.cam.k * .62); g.beginPath(); P.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke();
    g.strokeStyle = SUN; g.lineWidth = Math.max(2.5, iso.cam.k * .44); g.stroke();
    // head dot
    const h = P[P.length - 1]; g.beginPath(); g.arc(h[0], h[1], Math.max(5, iso.cam.k * .42), 0, TAU); g.fillStyle = PAPER; g.fill(); g.lineWidth = 2.5; g.strokeStyle = INK; g.stroke();
    g.restore();
  }, 0);
}

// ---------- screen layer: pins, rings, titles, subtitles, legend ----------
const tag = (g, s, x, y, o = {}) => haloText(g, s, x, y, { font: `600 ${o.size || 26}px ${FONT}`, track: o.track ?? 4, align: o.align || 'left', color: o.color || INK, halo: o.halo, haloColor: o.haloColor });
function stationPins(iso, t) {
  const fade = 1 - seg(t, K.L1END + .2, K.L1END + .6) + seg(t, K.CONTACT0 + .4, K.CONTACT0 + 1.0);
  const keys = { s1: K.SEC, s2: K.LOT, s3: K.CON, s4: K.AUT };
  for (const id of ['s1', 's2', 's3', 's4']) {
    const s = ST[id], c = ctr(s), a = seg(t, keys[id], keys[id] + 1.0);
    if (a <= 0) continue;
    pin(iso, c[0], c[1], .3, { a, title: s.label, dir: s.dir, up: id === 's2' ? 70 : 110, len: 44, ts: 24, fade: clamp(fade) });
  }
}
function stepRings(iso, t) {
  const g = iso.g, stops = ROUTE_STOPS.map(i => ROUTE[i]), times = [K.STEP1, K.STEP2, K.STEP3];
  const fadeOut = 1 - seg(t, K.CONTACT0 - .2, K.CONTACT0 + .3);
  stops.forEach((p, i) => {
    const a = seg(t, times[i] - .05, times[i] + .35); if (a <= 0 || fadeOut <= 0) return;
    const [x, y] = iso.P(p[0], p[1], .1), r = Math.max(26, iso.cam.k * 2.1) * back(a, 2.4);
    g.save(); g.globalAlpha = fadeOut;
    g.beginPath(); g.arc(x, y, r * .62, 0, TAU); g.fillStyle = SUN; g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
    g.font = `700 ${Math.round(r * .7)}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = INK; g.fillText(String(i + 1), x, y + r * .04);
    g.restore();
    ring(g, x, y, r * 1.05, a * fadeOut, t, null, { lw: 2.5 });
  });
}
function checkPins(iso, t) {
  const g = iso.g, fade = 1 - seg(t, K.CONTACT0 + .1, K.CONTACT0 + .5);
  const c1 = ctr(ST.s1), a1 = seg(t, K.VERIF, K.VERIF + 1.0), f1 = 1 - seg(t, K.SUIVI0, K.SUIVI0 + .3);
  if (a1 > 0 && f1 > 0) pin(iso, c1[0] - 1, c1[1] + 2.5, .4, { a: a1, title: 'TERRAIN VÉRIFIÉ', dir: -1, up: 170, len: 40, ts: 28, fade: f1, dot: '#3C8D5A' });
  const c3 = ctr(ST.s3), a3 = seg(t, K.SUIVI, K.SUIVI + 1.0);
  if (a3 > 0) pin(iso, c3[0] + 3.5, c3[1] + 2.5, .3, { a: a3, title: 'PROJET SUIVI', dir: 1, up: 120, len: 40, ts: 28, fade, dot: '#3C8D5A' });
  // in the final wide shot every station carries a green check (verified, followed)
  const b = seg(t, K.CONTACT0 + 1.0, K.CONTACT0 + 1.5);
  if (b > 0) for (const id of ['s1', 's2', 's3']) { const c = ctr(ST[id]), [x, y] = iso.P(c[0], c[1], 1.2), r = 17 * back(b, 2.2);
    g.save(); g.beginPath(); g.arc(x, y, r, 0, TAU); g.fillStyle = '#3C8D5A'; g.fill(); g.lineWidth = 2.5; g.strokeStyle = PAPER; g.stroke();
    g.beginPath(); g.moveTo(x - r * .45, y + r * .02); g.lineTo(x - r * .1, y + r * .38); g.lineTo(x + r * .5, y - r * .35); g.lineWidth = 4; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); g.restore(); }
}

function wipeText(g, s, x, y, a, o = {}) { // rises from its baseline through a clip (no fades)
  if (a <= 0) return; g.save(); g.font = o.font; if (o.track) g.letterSpacing = o.track + 'px'; g.textAlign = o.align || 'center';
  const m = g.measureText(s), hgt = o.h || 90;
  g.beginPath(); g.rect(0, y - hgt, W, hgt * 1.25); g.clip();
  const dy = (1 - back(a, 1.2)) * hgt; g.fillStyle = o.color || INK; g.fillText(s, x, y + dy); g.restore(); return m.width;
}
const TITLES = () => [
  { t0: K.TITLE0, t1: K.L1END + .1, lines: ["L'ARGENT", 'NE SUFFIT PAS'] },
  { t0: K.CONSEILS - .1, t1: K.L2END + .2, lines: ['DE BONS', 'CONSEILS'] },
  { t0: K.GT - .1, t1: K.CONTACT0 - .1, lines: ['AVEC', 'GÉOMÈTRE TOPO'] },
];
function titles(g, t) {
  for (const T of TITLES()) {
    if (t < T.t0 || t > T.t1 + .4) continue;
    T.lines.forEach((s, i) => {
      const a = seg(t, T.t0 + i * .12, T.t0 + i * .12 + .45) - seg(t, T.t1 + i * .06, T.t1 + .3 + i * .06);
      wipeText(g, s, W / 2, 250 + i * 104, clamp(a), { font: `600 ${i ? 92 : 64}px ${FONT}`, track: i ? 9 : 8, h: i ? 100 : 74, color: i ? NAVY : INK });
    });
  }
}
function subtitles(g, t) {
  for (const c of TL.SUBS) {
    if (t < c.t0 || t > c.t1) continue;
    const a = eo(seg(t, c.t0, c.t0 + .22)), y = 1700, fs = 46;
    g.save(); g.font = `500 ${fs}px ${FONT}`; const tw = g.measureText(c.text).width; const w = Math.min(W - 60, tw + 120), x = (W - w) / 2;
    // card: border draws first, then the text wipes in
    g.fillStyle = PAPER; g.strokeStyle = INK; g.lineWidth = 2.5;
    rr(g, x, y - 58, w, 104, 16); g.fill();
    g.save(); g.setLineDash([w * 2.2 * a, 9999]); rr(g, x, y - 58, w, 104, 16); g.stroke(); g.restore();
    // legend chip: a tiny iso cube in the brand yellow
    cube(g, x + 46, y - 8, 17);
    g.beginPath(); g.rect(x + 72, y - 64, (w - 76) * ss(seg(t, c.t0 + .06, c.t0 + .4)), 120); g.clip();
    drawEm(g, c, x + 82, y + 10, fs);
    g.restore();
  }
}
function drawEm(g, c, x, y, fs) { // keywords (between * in the script) in navy semibold, the rest in ink
  let cx = x; for (const part of c.parts) { g.font = `${part.em ? 600 : 500} ${fs}px ${FONT}`; g.fillStyle = part.em ? NAVY : INK; g.fillText(part.s, cx, y); cx += g.measureText(part.s).width; }
}
function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function cube(g, x, y, s) { const T = tri(SUN, .25, .25), c = .866;
  const P = (a, b, h) => [x + (a - b) * c * s, y + ((a + b) * .5 - h) * s];
  const f = (pts, col) => { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fillStyle = col; g.fill(); };
  f([P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1)], T[1]); f([P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)], T[2]); f([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], T[0]); }

function legend(g, t) { // the end frame is the legend: brand, contact, « Illustration »
  const a = seg(t, K.LEGEND, K.LEGEND + .5); if (a <= 0) return;
  const y0 = lerp(1960, 1270, back(a, 1.2)), x0 = 60, w = W - 120, h = 300;
  g.save();
  g.fillStyle = 'rgba(46,37,34,.12)'; rr(g, x0 + 8, y0 + 12, w, h, 22); g.fill();
  g.fillStyle = PAPER; g.strokeStyle = INK; g.lineWidth = 3; rr(g, x0, y0, w, h, 22); g.fill(); g.stroke();
  if (LOGO) { const s = 200; g.drawImage(LOGO, x0 + 34, y0 + (h - s) / 2, s, s); }
  const tx = x0 + 262;
  tag(g, 'LÉGENDE · CONTACT', tx, y0 + 58, { size: 22, track: 5, color: '#8A7A6A', halo: false });
  g.font = `700 54px ${FONT}`; g.letterSpacing = '3px'; g.fillStyle = NAVY; g.fillText('GÉOMÈTRE TOPO', tx, y0 + 122); g.letterSpacing = '0px';
  // WhatsApp row: a generic green chat bubble with a handset, then the number
  const by = y0 + 196, bx = tx + 26;
  g.beginPath(); g.arc(bx, by - 12, 26, 0, TAU); g.fillStyle = '#3FA35B'; g.fill();
  g.beginPath(); g.moveTo(bx - 20, by + 8); g.lineTo(bx - 26, by + 18); g.lineTo(bx - 10, by + 12); g.closePath(); g.fill();
  g.strokeStyle = '#FBF6EC'; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.arc(bx, by - 12, 11, Math.PI * .65, Math.PI * 1.55); g.stroke();
  const pulse = 1 + .04 * Math.sin(Math.max(0, t - K.LEGEND - .6) * 6) * seg(t, K.LEGEND + .6, K.LEGEND + 1);
  g.save(); g.translate(bx + 44, by); g.scale(pulse, pulse); g.font = `600 46px ${FONT}`; g.fillStyle = INK; g.fillText('+237 697 813 446', 0, 4); g.restore();
  tag(g, 'geometre-topo.vercel.app', tx, y0 + 268, { size: 26, track: 1, color: '#5D5048', halo: false });
  g.restore();
  // « Illustration », small caps under the card
  const b = seg(t, K.LEGEND + .4, K.LEGEND + .8); if (b > 0) { g.save(); g.globalAlpha = b; tag(g, 'ILLUSTRATION', W / 2, y0 + h + 52, { size: 20, track: 6, align: 'center', color: '#8A7A6A', halo: false }); g.restore(); }
}

// ---------- frame ----------
export function render(g, t) {
  g.fillStyle = BG; g.fillRect(0, 0, W, H);
  // faint isometric dot lattice on the ground
  g.save(); g.fillStyle = 'rgba(46,37,34,.07)'; for (let j = 0; j < 40; j++) for (let i = 0; i < 22; i++) { const x = i * 52 + (j % 2) * 26, y = j * 30 + 10; g.fillRect(x, y, 3, 3); } g.restore();
  const iso = new Iso(g, W, H); iso.cam = camAt(t);
  const back2 = ss(seg(t, K.CONSEILS, K.STEP3 + .4));
  iso.desat = ss(seg(t, K.L1END - .2, K.L1END + .5)) * .75 * (1 - back2);
  drawBoard(iso); drawScenery(iso, t);
  iso.desat = 0;
  drawS4(iso, t); drawS1(iso, t); drawS2(iso, t); drawS3(iso, t);
  drawRoute(iso, t); drawMoney(iso, t); drawGuide(iso, t);
  // whole-board focus + context: scenery greys with the stations
  iso.flush();
  stationPins(iso, t); stepRings(iso, t); checkPins(iso, t);
  titles(g, t); subtitles(g, t); legend(g, t);
}

// ---------- sound / cue events for the mixer ----------
export function events() {
  const ev = [];
  COIN_TIMES.forEach((t, i) => ev.push({ t, type: COINS[i].kind === 'coin' ? 'coin' : 'note', i }));
  [['SEC', 1], ['LOT', 2], ['CON', 3], ['AUT', 4]].forEach(([k, i]) => ev.push({ t: K[k], type: 'plate', i }));
  ev.push({ t: K.CONSEILS, type: 'guide' }); ev.push({ t: K.ROUTE0, type: 'route' });
  [K.STEP1, K.STEP2, K.STEP3].forEach((t, i) => ev.push({ t, type: 'step', i }));
  K.BORNES.forEach((t, i) => ev.push({ t, type: 'borne', i }));
  for (let i = 0; i < 6; i++) ev.push({ t: +(K.LOTCUT0 + (K.LOTCUT1 - K.LOTCUT0) * (i * .7 / 6) * 1.3).toFixed(3), type: 'lot', i });
  K.FLOORS.forEach((t, i) => ev.push({ t, type: i < 2 ? 'floor' : 'roof', i }));
  ev.push({ t: K.VERIF, type: 'check' }); ev.push({ t: K.SUIVI, type: 'check' });
  ev.push({ t: K.CONTACT0, type: 'pullout' }); ev.push({ t: K.LEGEND, type: 'legend' });
  return ev.sort((a, b) => a.t - b.t);
}
export function texts(t) { // for readcheck
  const out = [];
  for (const c of TL.SUBS) if (t >= c.t0 + .4 && t <= c.t1) out.push({ id: 'sub' + c.t0, text: c.text, x0: 60, y0: 1638, x1: 1020, y1: 1730 });
  for (const T of TITLES()) if (t >= T.t0 + .6 && t <= T.t1) out.push({ id: 'title' + T.t0, text: T.lines.join(' '), x0: 100, y0: 170, x1: 980, y1: 370 });
  if (t >= K.LEGEND + .6) out.push({ id: 'legend', text: 'GÉOMÈTRE TOPO +237 697 813 446 geometre-topo.vercel.app', x0: 60, y0: 1270, x1: 1020, y1: 1570 });
  return out;
}
