// 30 Dias Pra Mudar: elenco (Ze, Bia misteriosa, Tiao, Dona Cida, Rafa + figurantes) e cenarios urbanos 2D
// (quarto, rua, praca, academia, predio). Usa as utilidades do engine2d.html e PALM/HORAM de cena2d_ma.js.
// A BIA e um MISTERIO: elenco.visual.bia.misterio (0..1) escurece ela ate virar silhueta contra a luz;
// elenco.visual.bia.revela = ["olhos", "sorriso", "cabelo", "roupa"] acende so essas partes.
// elenco.visual.<papel> = {...} muda o visual de qualquer papel naquele episodio (o publico decide o visual do Ze).

Object.assign(ROLES, {
  ze:        {tipo: 'ze', pele: '#e8b48a', cabelo: '#3a2414', penteado: 'mop', camisa: '#e8742a', manga: '#e8742a', calca: '#3a5a8a', bota: '#f2f2f2', cinto: '#3a5a8a', mancha: true, barriga: 1},
  bia:       {tipo: 'bia', pele: '#c98d64', cabelo: '#2a140c', camisa: '#8a4ad8', manga: '#c98d64', calca: '#c98d64', bota: '#f4f0f6', vestido: '#8a4ad8', batom: '#c8325a', brinco: '#ffd54a', cachos: true, misterio: 1},
  tiao:      {tipo: 'tiao', pele: '#8d5733', cabelo: '#111111', penteado: 'careca', camisa: '#2a9a4a', listras: '#f4d020', calca: '#2a2a34', bota: '#e8e8e8', chapeu: 'bone', corChapeu: '#f4d020', bigode: '#111111'},
  cida:      {tipo: 'cida', pele: '#e0a882', cabelo: '#9a9a9a', penteado: 'liso', camisa: '#e85a8a', manga: '#e85a8a', calca: '#5a4a7a', bota: '#7a5a4a', avental: '#f4f0e0', oculos: '#7a4a2a'},
  rafa:      {tipo: 'rafa', pele: '#d9a77c', cabelo: '#c9a050', penteado: 'liso', camisa: '#1a1a24', manga: '#d9a77c', calca: '#3a3a4a', bota: '#f4f4f4', escala: 1.12, regata: true},
  sorveteiro:{pele: '#b57e55', cabelo: '#2a1a10', penteado: 'mop', camisa: '#f4f4f4', calca: '#4a6aa8', bota: '#3a2a1a', chapeu: 'bone', corChapeu: '#e83a3a', bigode: '#2a1a10'},
  personal:  {pele: '#6e4227', cabelo: '#111111', penteado: 'careca', camisa: '#e83a3a', calca: '#1a1a24', bota: '#f4f4f4', emblema: '#ffffff', barba: '#111111'},
  porteiro:  {pele: '#d29c76', cabelo: '#5a5a5a', penteado: 'liso', camisa: '#2a3a5a', calca: '#2a3a5a', bota: '#1a1a1a', gravata: '#c8a040', bigode: '#5a5a5a'},
  vizinha:   {tipo: 'cida', pele: '#8d5733', cabelo: '#1a1010', penteado: 'liso', camisa: '#f4c020', manga: '#f4c020', calca: '#2a6a5a', bota: '#5a3a2a'},
  amiga:     {tipo: 'bia', pele: '#f2c9a0', cabelo: '#c9a050', camisa: '#2ab8a8', manga: '#f2c9a0', calca: '#f2c9a0', bota: '#ffffff', vestido: '#2ab8a8', batom: '#e8606a', misterio: 0},
});

// o publico muda o visual: setElenco({..., visual: {ze: {camisa: '#..'}, bia: {misterio: 0.8, revela: ['olhos']}}})
(function () {
  const BASE = {};
  for (const k in ROLES) BASE[k] = Object.assign({}, ROLES[k]);
  const orig = window.setElenco;
  window.setElenco = spec => {
    for (const k in BASE) ROLES[k] = Object.assign({}, BASE[k]);
    const vis = (spec && spec.visual) || {};
    for (const k in vis) if (ROLES[k]) Object.assign(ROLES[k], vis[k]);
    orig(spec);
  };
})();

const CORPO = (c, o, x, y, s, t, falando, amp, olhaX, st) => humano(c, Object.assign({}, o, {tipo: undefined}), x, y, s, t, falando, amp, olhaX, st);
function _pose(c, x, y, s, t, o, st) {   // mesma translacao/bob do humano, para desenhar por cima
  c.save(); c.translate(x, y); c.scale(s, s * (1 - ((st && st.agacha) || 0) * 0.16));
  const bob = Math.sin(t * 2.2 + (o.fase || 0)) * 3 + (st && st.passo ? Math.abs(Math.sin(st.passo)) * -14 : 0);
  if (st && st.pulo) c.translate(0, -st.pulo * 70);
  c.translate(0, bob * 0.4);
}

// ---------------------------------------------------------------- ZE: gordinho, camiseta com mancha, cabelo baguncado
TIPOS.ze = function (c, o, x, y, s, t, falando, amp, olhaX, st) {
  CORPO(c, o, x, y, s, t, falando, amp, olhaX, st);
  const b = o.barriga === undefined ? 1 : o.barriga;
  _pose(c, x, y, s, t, o, st);
  if (b > 0.05) {
    const top = o.camisa || '#e8742a';
    c.fillStyle = lg(c, -90, -260, 90, -120, [[0, mix(top, '#ffffff', 0.15)], [1, mix(top, '#000000', 0.22)]]);
    ell(c, 0, -196 + 6 * b, 70 + 22 * b, 58 + 20 * b); c.fill();
    c.strokeStyle = 'rgba(0,0,0,0.18)'; c.lineWidth = 4; c.beginPath(); c.arc(0, -196 + 6 * b, 70 + 22 * b, 0.3, Math.PI - 0.3); c.stroke();
    // umbigo aparecendo e a camiseta curta
    c.fillStyle = mix(o.pele, '#000000', 0.12); ell(c, 0, -142 + 10 * b, 46 * b, 14 * b); c.fill();
    c.fillStyle = mix(o.pele, '#000000', 0.35); ell(c, 0, -140 + 10 * b, 5, 4); c.fill();
  }
  if (o.mancha) { c.fillStyle = 'rgba(120,60,20,0.55)'; ell(c, -26, -250, 20, 15, 0.4); c.fill(); ell(c, -8, -240, 9, 7); c.fill(); }
  if (o.estampa) { c.fillStyle = o.estampa; c.font = 'bold 54px sans-serif'; c.textAlign = 'center'; c.fillText(o.textoEstampa || '★', 0, -230); }
  c.restore();
};

// ---------------------------------------------------------------- BIA: cabelo longo cacheado, vestido, batom, brinco, misterio
function biaCabeloTras(c, o, t) {
  c.fillStyle = o.cabelo;
  const on = Math.sin(t * 1.6 + (o.fase || 0)) * 6;
  c.beginPath(); c.moveTo(-126, -470); c.quadraticCurveTo(-176, -330 + on, -150, -220); c.quadraticCurveTo(-60, -186, 0, -200);
  c.quadraticCurveTo(60, -186, 150, -220); c.quadraticCurveTo(176, -330 - on, 126, -470); c.quadraticCurveTo(0, -620, -126, -470); c.closePath(); c.fill();
  if (o.cachos) for (let i = 0; i < 9; i++) { const a = -1.0 + i * 0.25, rx = Math.sin(a) * 150, ry = -300 + Math.cos(a) * 90; ell(c, rx, ry + on * (i % 2 ? 1 : -1), 34, 34); c.fill(); }
}
function biaFrente(c, o, t, falando, amp, olhaX, st) {
  // franja + cilios + batom + brincos (por cima do rosto do humano), na mesma rotacao da cabeca
  c.save(); c.translate(0, -450);
  c.rotate((falando ? Math.sin(t * 2.4) * 0.05 : Math.sin(t * 0.9 + (o.fase || 0)) * 0.03) + (olhaX || 0) * 0.07);
  c.fillStyle = o.cabelo;
  c.beginPath(); c.moveTo(-118, 20); c.quadraticCurveTo(-130, -116, 0, -122); c.quadraticCurveTo(130, -116, 118, 20); c.quadraticCurveTo(104, -40, 40, -64);
  c.quadraticCurveTo(-10, -30, -60, -66); c.quadraticCurveTo(-104, -40, -118, 20); c.closePath(); c.fill();
  if (o.cachos) for (const dx of [-112, 112]) for (let k = 0; k < 3; k++) { ell(c, dx + (dx < 0 ? -6 : 6), 20 + k * 40, 22, 24); c.fill(); }
  // cilios
  c.strokeStyle = '#140808'; c.lineWidth = 5; c.lineCap = 'round';
  for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) { const ex = 44 * sx + (k - 1) * 14 * sx; c.beginPath(); c.moveTo(ex, -32); c.lineTo(ex + 8 * sx, -48); c.stroke(); }
  // batom
  if (o.batom) { const ab = falando ? clamp(amp * 1.3, 0.12, 1) : 0; c.fillStyle = o.batom; if (ab > 0.08) { ell(c, 0, 52 + ab * 8, 22, 6 + ab * 6); c.fill(); } else { ell(c, 0, 58, 20, 7); c.fill(); } }
  if (o.brinco) { c.fillStyle = o.brinco; ell(c, -114, 44, 9, 9); c.fill(); ell(c, 114, 44, 9, 9); c.fill(); }
  c.restore();
}
function biaInteira(c, o, x, y, s, t, falando, amp, olhaX, st) {
  _pose(c, x, y, s, t, o, st); biaCabeloTras(c, o, t); c.restore();
  CORPO(c, Object.assign({}, o, {penteado: 'careca'}), x, y, s, t, falando, amp, olhaX, st);
  _pose(c, x, y, s, t, o, st);
  if (o.vestido) {   // saia do vestido por cima das pernas
    c.fillStyle = lg(c, -120, -150, 120, -40, [[0, mix(o.vestido, '#ffffff', 0.15)], [1, mix(o.vestido, '#000000', 0.2)]]);
    c.beginPath(); c.moveTo(-66, -150); c.lineTo(66, -150); c.quadraticCurveTo(110, -90, 116, -50); c.quadraticCurveTo(0, -30, -116, -50); c.quadraticCurveTo(-110, -90, -66, -150); c.closePath(); c.fill();
    c.fillStyle = 'rgba(255,255,255,0.14)'; c.fillRect(-66, -156, 132, 10);
  }
  biaFrente(c, o, t, falando, amp, olhaX, st);
  c.restore();
}
const _offB = document.createElement('canvas'); _offB.width = W; _offB.height = H;
const _gB = _offB.getContext('2d');
TIPOS.bia = function (c, o, x, y, s, t, falando, amp, olhaX, st) {
  const m = clamp(o.misterio || 0, 0, 1);
  if (m < 0.02) { biaInteira(c, o, x, y, s, t, falando, amp, olhaX, st); return; }
  const rev = o.revela || [];
  // luz de fundo (contra-luz rosa) atras dela
  glow(c, x, y - 300 * s, 520 * s, '#ff5aa8', 0.38 * m); glow(c, x, y - 450 * s, 260 * s, '#ffd0f0', 0.30 * m);
  _gB.setTransform(1, 0, 0, 1, 0, 0); _gB.clearRect(0, 0, W, H);
  biaInteira(_gB, o, x, y, s, t, falando, amp, olhaX, st);
  _gB.globalCompositeOperation = 'source-atop';
  _gB.fillStyle = `rgba(16,8,28,${0.35 + 0.65 * m})`; _gB.fillRect(0, 0, W, H);
  // contorno de luz (rim light) na borda da silhueta
  _gB.fillStyle = lg(_gB, x - 160 * s, 0, x + 160 * s, 0, [[0, `rgba(255,120,190,${0.30 * m})`], [0.18, 'rgba(255,120,190,0)'], [0.82, 'rgba(255,120,190,0)'], [1, `rgba(255,120,190,${0.30 * m})`]]);
  _gB.fillRect(0, 0, W, H);
  _gB.globalCompositeOperation = 'source-over';
  c.drawImage(_offB, 0, 0);
  // partes ja reveladas pelo publico acendem por cima da silhueta
  _pose(c, x, y, s, t, o, st);
  c.save(); c.translate(0, -450); c.rotate((falando ? Math.sin(t * 2.4) * 0.05 : Math.sin(t * 0.9 + (o.fase || 0)) * 0.03) + (olhaX || 0) * 0.07);
  if (rev.indexOf('olhos') >= 0) for (const sx of [-1, 1]) { glow(c, 44 * sx, -4, 60, o.iris || '#7ad0a0', 0.7); c.fillStyle = '#ffffff'; ell(c, 44 * sx, -4, 22, 25); c.fill(); c.fillStyle = o.iris || '#3a8a5a'; ell(c, 44 * sx + (olhaX || 0) * 8, -2, 13, 15); c.fill(); c.fillStyle = '#fff'; ell(c, 44 * sx + 5, -9, 4, 4); c.fill(); }
  if (rev.indexOf('sorriso') >= 0) { c.strokeStyle = '#ffffff'; c.lineWidth = 7; c.lineCap = 'round'; c.beginPath(); c.arc(0, 46, 24, 0.25, Math.PI - 0.25); c.stroke(); }
  c.restore();
  // "?" pulsando em cima da cabeca enquanto o misterio for grande
  if (m > 0.5) { const p = 1 + 0.08 * Math.sin(t * 5); c.font = `bold ${Math.round(120 * p)}px sans-serif`; c.textAlign = 'center'; c.lineWidth = 12; c.strokeStyle = 'rgba(20,0,30,0.9)'; c.strokeText('?', 0, -650); c.fillStyle = '#ff7ac0'; c.fillText('?', 0, -650); }
  c.restore();
};

// ---------------------------------------------------------------- TIAO (bone virado), CIDA (coque + avental), RAFA (bombado)
TIPOS.tiao = function (c, o, x, y, s, t, falando, amp, olhaX, st) {
  CORPO(c, Object.assign({}, o, {chapeu: null}), x, y, s, t, falando, amp, olhaX, st);
  _pose(c, x, y, s, t, o, st);     // bone virado pra tras, alto (nao cobre os olhos)
  c.save(); c.translate(0, -450); c.rotate((falando ? Math.sin(t * 2.4) * 0.05 : Math.sin(t * 0.9 + (o.fase || 0)) * 0.03) + (olhaX || 0) * 0.07);
  c.fillStyle = o.corChapeu || '#f4d020'; c.beginPath(); c.moveTo(-112, -52); c.quadraticCurveTo(-112, -158, 0, -160); c.quadraticCurveTo(112, -158, 112, -52); c.quadraticCurveTo(0, -80, -112, -52); c.closePath(); c.fill();
  c.fillStyle = mix(o.corChapeu || '#f4d020', '#000000', 0.2); c.beginPath(); c.moveTo(-60, -150); c.quadraticCurveTo(-150, -170, -190, -120); c.quadraticCurveTo(-140, -110, -90, -100); c.closePath(); c.fill();
  c.restore(); c.restore();
};
TIPOS.cida = function (c, o, x, y, s, t, falando, amp, olhaX, st) {
  CORPO(c, o, x, y, s, t, falando, amp, olhaX, st);
  _pose(c, x, y, s, t, o, st);
  c.fillStyle = o.cabelo; ell(c, 0, -590, 52, 44); c.fill(); c.fillStyle = mix(o.cabelo, '#ffffff', 0.2); ell(c, -12, -600, 16, 12); c.fill();
  if (o.avental) { c.fillStyle = o.avental; rrect(c, -56, -300, 112, 210, 18); c.fill(); c.fillStyle = 'rgba(0,0,0,0.12)'; rrect(c, -36, -200, 72, 40, 8); c.fill(); }
  c.restore();
};
TIPOS.rafa = function (c, o, x, y, s, t, falando, amp, olhaX, st) {
  CORPO(c, o, x, y, s, t, falando, amp, olhaX, st);
  _pose(c, x, y, s, t, o, st);
  c.fillStyle = mix(o.pele, '#ffffff', 0.06); ell(c, -82, -318, 38, 30); c.fill(); ell(c, 82, -318, 38, 30); c.fill();   // ombros (deltoides)
  c.strokeStyle = 'rgba(255,255,255,0.18)'; c.lineWidth = 4; c.beginPath(); c.moveTo(0, -312); c.lineTo(0, -210); c.stroke();
  for (const sx of [-1, 1]) { c.beginPath(); c.arc(30 * sx, -276, 30, 0.2, Math.PI - 0.2); c.stroke(); }
  c.restore();
};

// ---------------------------------------------------------------- utilidades dos cenarios urbanos
const WWC = 2592;
function mkC(p, y0, hh, fn) { const w = Math.min(WWC + 200, Math.ceil(W + 2 * 1012 * p + 60)); const [c, x] = off(w, hh); fn(x, w, hh); return {c, p, y: y0}; }
const SLOTSC = {prot: [WWC / 2 + 170, 1560, 1.12], f: [[WWC / 2 - 250, 1500, 1.1], [WWC / 2 + 470, 1490, 1.06], [WWC / 2 - 80, 1740, 1.06]]};
function ceuC(P) {
  return mkC(0.02, -420, H + 620, (x, w, hh) => {
    x.fillStyle = lg(x, 0, 0, 0, hh, [[0, P.sky[0]], [0.5, P.sky[1]], [0.85, P.sky[2]]]); x.fillRect(0, 0, w, hh);
    const sx = w * P.sol[1], sy = H * P.sol[2] + 420;
    glow(x, sx, sy, 420, P.sol[0], 0.5); x.fillStyle = P.sol[0]; ell(x, sx, sy, P.sol[3] * 0.4, P.sol[3] * 0.4); x.fill();
    if (P.noite > 0.25) for (let i = 0; i < 90; i++) { x.fillStyle = 'rgba(235,240,255,' + rr(0.2, 0.8) + ')'; ell(x, rr(0, w), rr(0, hh * 0.45), rr(1, 3), rr(1, 3)); x.fill(); }
    else for (let i = 0; i < 7; i++) { const cx = rr(0, w), cy = rr(250, 800); x.fillStyle = 'rgba(255,255,255,0.75)'; for (let k = 0; k < 5; k++) { ell(x, cx + k * 60, cy + Math.sin(k * 2) * 18, 80, 44); x.fill(); } }
  });
}
function predios(P, p, y0, hh, n, hmin, hmax, escuro) {
  return mkC(p, y0, hh, (x, w, h2) => {
    const noite = P.noite > 0.25;
    for (let i = 0; i < n; i++) {
      const bw = rr(160, 300), bh = rr(hmin, hmax), bx = rr(-100, w), by = h2 - bh;
      const cor = mix(pick(['#c8b8a8', '#a8b8c8', '#d8c098', '#b8a8c8', '#98b8a8', '#e0d0c0']), noite ? '#0a1028' : P.haze, escuro);
      x.fillStyle = cor; x.fillRect(bx, by, bw, bh);
      x.fillStyle = 'rgba(0,0,0,0.12)'; x.fillRect(bx + bw - 22, by, 22, bh);
      for (let yy = by + 30; yy < h2 - 60; yy += 70) for (let xx = bx + 20; xx < bx + bw - 40; xx += 56) {
        const acesa = noite ? rnd() < 0.55 : false;
        x.fillStyle = acesa ? '#ffd870' : mix('#5a7a9a', P.sky[1], 0.35); x.fillRect(xx, yy, 32, 40);
      }
    }
  });
}
function arvoreC(x, px, py, h, tr, folha) {
  x.fillStyle = tr; rrect(x, px - 18, py - h * 0.55, 36, h * 0.55, 10); x.fill();
  for (let k = 0; k < 7; k++) { x.fillStyle = k % 2 ? folha : mix(folha, '#ffffff', 0.12); ell(x, px + rr(-110, 110), py - h * 0.6 - rr(0, h * 0.4), rr(70, 120), rr(60, 100)); x.fill(); }
}
function poste(x, px, py, h, noite) {
  x.strokeStyle = '#3a3a44'; x.lineWidth = 16; x.beginPath(); x.moveTo(px, py); x.lineTo(px, py - h); x.quadraticCurveTo(px, py - h - 40, px + 70, py - h - 40); x.stroke();
  x.fillStyle = '#2a2a30'; rrect(x, px + 50, py - h - 54, 70, 26, 10); x.fill();
  if (noite) glow(x, px + 85, py - h - 20, 260, '#ffd890', 0.7);
}
function climaC(g, P) {
  g.fillStyle = P.tom; g.fillRect(0, 0, W, H);
  if (P.noite > 0) { g.fillStyle = 'rgba(4,8,30,' + (P.noite * 0.2) + ')'; g.fillRect(0, 0, W, H); }
}
const LUZ_INT = {manha: 'rgba(255,240,200,0.06)', dia: 'rgba(255,255,255,0.03)', tarde: 'rgba(255,200,120,0.10)', entardecer: 'rgba(255,140,100,0.14)', noite: 'rgba(40,60,160,0.16)'};

// ---------------------------------------------------------------- QUARTO do Ze (PC gamer, cama baguncada, pizza, janela)
scenes['quarto'] = {
  build(horaIn) {
    const pk = HORAM[horaIn] || 'noite', P = PALM[pk], noite = pk === 'noite' || pk === 'entardecer';
    _s = 5101 + pk.length * 7;
    const parede = mkC(0.3, -420, H + 600, (x, w, hh) => {
      x.fillStyle = lg(x, 0, 0, 0, hh, [[0, '#4a5a8a'], [1, '#2e3a5e']]); x.fillRect(0, 0, w, hh);
      x.strokeStyle = 'rgba(255,255,255,0.05)'; x.lineWidth = 3; for (let px = 0; px < w; px += 90) { x.beginPath(); x.moveTo(px, 0); x.lineTo(px, hh); x.stroke(); }
      // janela com a cidade
      const jx = w * 0.30, jy = 700;
      x.fillStyle = noite ? '#0c1434' : P.sky[1]; x.fillRect(jx - 230, jy, 460, 520);
      for (let i = 0; i < 9; i++) { const bx = jx - 230 + i * 52, bh = rr(160, 380); x.fillStyle = noite ? '#141c40' : '#9ab0c8'; x.fillRect(bx, jy + 520 - bh, 46, bh); if (noite) for (let k = 0; k < 6; k++) { x.fillStyle = rnd() < 0.5 ? '#ffd870' : '#1c2448'; x.fillRect(bx + 8 + (k % 2) * 18, jy + 540 - bh + Math.floor(k / 2) * 40, 12, 18); } }
      if (noite) { x.fillStyle = '#f4f0d8'; ell(x, jx + 140, jy + 90, 34, 34); x.fill(); }
      x.strokeStyle = '#e8e0d0'; x.lineWidth = 22; x.strokeRect(jx - 230, jy, 460, 520); x.lineWidth = 12; x.beginPath(); x.moveTo(jx, jy); x.lineTo(jx, jy + 520); x.stroke();
      // poster
      const px = w * 0.66; x.fillStyle = '#1a1a1a'; x.fillRect(px - 140, 640, 280, 380); x.fillStyle = '#e83a5a'; x.fillRect(px - 120, 660, 240, 220); x.fillStyle = '#ffd040'; ell(x, px, 770, 70, 70); x.fill();
      x.fillStyle = '#ffffff'; x.font = 'bold 54px sans-serif'; x.textAlign = 'center'; x.fillText('GAME', px, 960); x.fillText('OVER', px, 1010);
      // prateleira com bonecos
      x.fillStyle = '#6a4a2a'; x.fillRect(w * 0.48 - 160, 560, 320, 18); for (let k = 0; k < 4; k++) { x.fillStyle = pick(['#e83a3a', '#3a8ae8', '#ffd040', '#3ac87a']); rrect(x, w * 0.48 - 130 + k * 75, 490, 46, 70, 12); x.fill(); }
      glow(x, w * 0.5, 300, 700, noite ? '#7a5aff' : '#ffffff', noite ? 0.18 : 0.08);
    });
    const moveis = mkC(0.65, 820, 900, (x, w, hh) => {
      // cama baguncada (esquerda)
      const cx = w * 0.26; x.fillStyle = '#5a3a24'; rrect(x, cx - 360, 380, 720, 260, 30); x.fill();
      x.fillStyle = '#e8e4f0'; rrect(x, cx - 340, 330, 680, 140, 40); x.fill();
      x.fillStyle = '#3a8ae8'; x.beginPath(); x.moveTo(cx - 340, 380); x.quadraticCurveTo(cx - 100, 300, cx + 40, 400); x.quadraticCurveTo(cx + 200, 470, cx + 340, 380); x.lineTo(cx + 340, 480); x.lineTo(cx - 340, 480); x.closePath(); x.fill();
      x.fillStyle = '#f4f4f4'; rrect(x, cx - 320, 290, 190, 90, 40); x.fill();
      // mesa do PC (direita) com monitor brilhando
      const mx = w * 0.72; x.fillStyle = '#2a2a34'; x.fillRect(mx - 300, 330, 600, 34); x.fillRect(mx - 280, 364, 30, 300); x.fillRect(mx + 250, 364, 30, 300);
      x.fillStyle = '#111118'; rrect(x, mx - 200, 80, 400, 240, 14); x.fill();
      x.fillStyle = noite ? '#38c8ff' : '#5ad0ff'; x.fillRect(mx - 182, 98, 364, 196); glow(x, mx, 200, 420, '#38c8ff', noite ? 0.45 : 0.2);
      x.fillStyle = 'rgba(255,255,255,0.7)'; for (let k = 0; k < 5; k++) x.fillRect(mx - 160, 120 + k * 32, rr(120, 300), 12);
      x.fillStyle = '#222'; x.fillRect(mx - 20, 320, 40, 14);
      for (let k = 0; k < 6; k++) { x.fillStyle = ['#ff3a6a', '#ffd03a', '#3aff8a', '#3a8aff', '#c03aff', '#ff8a3a'][k]; x.fillRect(mx - 140 + k * 46, 340, 40, 10); }   // teclado RGB
      // cadeira gamer
      x.fillStyle = '#c8283a'; rrect(x, mx + 300, 180, 150, 380, 40); x.fill(); x.fillStyle = '#1a1a1a'; rrect(x, mx + 320, 220, 110, 200, 30); x.fill();
    });
    const chao = mkC(1.0, 1400, 820, (x, w, hh) => {
      x.fillStyle = lg(x, 0, 0, 0, hh, [[0, '#8a6a4a'], [1, '#5a4230']]); x.fillRect(0, 20, w, hh);
      x.strokeStyle = 'rgba(0,0,0,0.14)'; x.lineWidth = 4; for (let py = 60; py < hh; py += 70) { x.beginPath(); x.moveTo(0, py); x.lineTo(w, py); x.stroke(); }
      x.fillStyle = '#c8384a'; ell(x, w * 0.5, 240, 520, 150); x.fill(); x.fillStyle = 'rgba(255,255,255,0.12)'; ell(x, w * 0.5, 240, 420, 110); x.fill();   // tapete
      // caixas de pizza + latinha + meia
      for (const [px, py, r] of [[w * 0.18, 330, 0.2], [w * 0.21, 300, -0.1], [w * 0.80, 420, 0.3]]) { x.save(); x.translate(px, py); x.rotate(r); x.fillStyle = '#e8c890'; x.fillRect(-120, -26, 240, 52); x.fillStyle = '#c83a2a'; x.font = 'bold 30px sans-serif'; x.textAlign = 'center'; x.fillText('PIZZA', 0, 12); x.restore(); }
      x.fillStyle = '#d8d8e0'; rrect(x, w * 0.66, 320, 34, 60, 8); x.fill(); x.fillStyle = '#e83a3a'; x.fillRect(w * 0.66, 336, 34, 22);
      x.fillStyle = '#f4f4f4'; ell(x, w * 0.36, 470, 50, 18, 0.4); x.fill();
    });
    return {
      WW: WWC, yMin: -420, yMax: H, cyBase: 0, slots: SLOTSC,
      draw(g, t, cam, api) { api.layer(parede); api.layer(moveis); api.layer(chao); api.personagens(); g.fillStyle = LUZ_INT[pk] || LUZ_INT.dia; g.fillRect(0, 0, W, H); },
    };
  },
};

// ---------------------------------------------------------------- RUA (predios, calcada, ponto de onibus, poste, carro)
scenes['rua'] = {
  build(horaIn) {
    const pk = HORAM[horaIn] || 'dia', P = PALM[pk], noite = P.noite > 0.25;
    _s = 6203 + pk.length * 11;
    const ceu = ceuC(P);
    const longe = predios(P, 0.1, 300, 900, 26, 300, 700, 0.45);
    const perto = predios(P, 0.35, 420, 1000, 14, 500, 900, 0.12);
    const rua = mkC(0.7, 1050, 400, (x, w, hh) => {
      x.fillStyle = '#4a4a52'; x.fillRect(0, 120, w, hh); x.fillStyle = '#f4d040'; for (let px = 0; px < w; px += 180) x.fillRect(px, 230, 100, 14);
      const cx = w * 0.62; x.fillStyle = '#e83a3a'; rrect(x, cx - 230, 30, 460, 130, 50); x.fill(); x.fillStyle = '#b8e0f8'; rrect(x, cx - 150, -30, 300, 90, 30); x.fill();   // carrinho vermelho
      x.fillStyle = '#1a1a1a'; ell(x, cx - 140, 165, 46, 46); x.fill(); ell(x, cx + 140, 165, 46, 46); x.fill(); x.fillStyle = '#aaa'; ell(x, cx - 140, 165, 18, 18); x.fill(); ell(x, cx + 140, 165, 18, 18); x.fill();
      if (noite) { glow(x, cx + 228, 90, 160, '#fff4c0', 0.7); }
    });
    const calcada = mkC(1.0, 1400, 820, (x, w, hh) => {
      x.fillStyle = '#8a8a92'; x.fillRect(0, 0, w, 40);
      x.fillStyle = lg(x, 0, 30, 0, hh, [[0, '#c8c0b4'], [1, '#9a948a']]); x.fillRect(0, 40, w, hh);
      x.strokeStyle = 'rgba(0,0,0,0.12)'; x.lineWidth = 3; for (let px = 0; px < w; px += 120) { x.beginPath(); x.moveTo(px, 40); x.lineTo(px - 60, hh); x.stroke(); }
      for (let py = 120; py < hh; py += 110) { x.beginPath(); x.moveTo(0, py); x.lineTo(w, py); x.stroke(); }
    });
    const objetos = mkC(1.0, 700, 760, (x, w, hh) => {
      poste(x, w * 0.16, 720, 560, noite); poste(x, w * 0.86, 720, 560, noite);
      const bx = w * 0.30; x.fillStyle = '#2a6a9a'; x.fillRect(bx - 200, 330, 400, 22); x.fillStyle = 'rgba(180,220,255,0.35)'; x.fillRect(bx - 190, 352, 380, 260);   // ponto de onibus
      x.fillStyle = '#3a3a44'; x.fillRect(bx - 200, 352, 14, 370); x.fillRect(bx + 186, 352, 14, 370); x.fillStyle = '#6a4a2a'; x.fillRect(bx - 160, 560, 320, 26);
      x.fillStyle = '#f4f4f4'; x.font = 'bold 34px sans-serif'; x.textAlign = 'center'; x.fillText('ÔNIBUS', bx, 318);
      arvoreC(x, w * 0.74, 720, 560, '#6a4a2a', '#3a9a4a');
    });
    return {
      WW: WWC, yMin: -420, yMax: H, cyBase: 0, slots: SLOTSC,
      draw(g, t, cam, api) { api.layer(ceu); api.layer(longe); api.layer(perto); api.layer(rua); api.layer(calcada); api.layer(objetos); api.personagens(); climaC(g, P); },
    };
  },
};

// ---------------------------------------------------------------- PRACA (arvores, banco, fonte, carrinho de sorvete, pombos)
scenes['praca'] = {
  build(horaIn) {
    const pk = HORAM[horaIn] || 'tarde', P = PALM[pk], noite = P.noite > 0.25;
    _s = 7307 + pk.length * 13;
    const ceu = ceuC(P);
    const cidade = predios(P, 0.08, 420, 700, 22, 200, 520, 0.5);
    const verde = mkC(0.4, 700, 900, (x, w, hh) => {
      x.fillStyle = lg(x, 0, 300, 0, hh, [[0, P.chao[0]], [1, P.chao[1]]]); x.fillRect(0, 380, w, hh);
      for (let i = 0; i < 10; i++) arvoreC(x, rr(0, w), 460, rr(380, 560), '#6a4a2a', pick([P.mid, P.near, P.far]));
      const fx = w * 0.5; x.fillStyle = '#b8b0a8'; ell(x, fx, 500, 210, 50); x.fill(); x.fillStyle = '#6ac8e8'; ell(x, fx, 494, 180, 36); x.fill();   // fonte
      x.fillStyle = '#c8c0b8'; x.fillRect(fx - 20, 330, 40, 170); x.fillStyle = 'rgba(200,240,255,0.8)'; for (let k = -3; k <= 3; k++) { x.beginPath(); x.moveTo(fx, 330); x.quadraticCurveTo(fx + k * 40, 260, fx + k * 60, 480); x.lineWidth = 6; x.strokeStyle = 'rgba(200,240,255,0.7)'; x.stroke(); }
    });
    const chao = mkC(1.0, 1380, 840, (x, w, hh) => {
      x.fillStyle = lg(x, 0, 0, 0, hh, [[0, P.chao[0]], [1, P.chao[1]]]); x.fillRect(0, 20, w, hh);
      x.fillStyle = '#d8c8a8'; x.beginPath(); x.moveTo(w * 0.3, 20); x.lineTo(w * 0.7, 20); x.lineTo(w * 0.95, hh); x.lineTo(w * 0.05, hh); x.closePath(); x.fill();   // caminho
      x.strokeStyle = 'rgba(0,0,0,0.08)'; x.lineWidth = 3; for (let py = 60; py < hh; py += 60) { x.beginPath(); x.moveTo(0, py); x.lineTo(w, py); x.stroke(); }
      for (let i = 0; i < 6; i++) { const px = rr(0, w), py = rr(60, 400); x.fillStyle = '#8a8a9a'; ell(x, px, py, 22, 15); x.fill(); x.fillStyle = '#6a6a7a'; ell(x, px + 16, py - 12, 10, 10); x.fill(); x.fillStyle = '#e8a030'; ell(x, px + 26, py - 12, 5, 3); x.fill(); }   // pombos
    });
    const objetos = mkC(1.0, 820, 700, (x, w, hh) => {
      const bx = w * 0.30; x.fillStyle = '#7a4a2a'; for (let k = 0; k < 3; k++) rrect(x, bx - 260, 400 + k * 34, 520, 22, 8), x.fill(); rrect(x, bx - 260, 520, 520, 26, 8); x.fill();   // banco
      x.fillStyle = '#2a2a30'; x.fillRect(bx - 230, 546, 20, 130); x.fillRect(bx + 210, 546, 20, 130);
      // carrinho de sorvete com guarda-sol
      const sx = w * 0.74; x.fillStyle = '#f4f4f4'; rrect(x, sx - 150, 380, 300, 220, 24); x.fill(); x.fillStyle = '#ff8ab8'; x.fillRect(sx - 150, 420, 300, 50);
      x.fillStyle = '#e8486a'; x.font = 'bold 40px sans-serif'; x.textAlign = 'center'; x.fillText('SORVETE', sx, 540);
      x.fillStyle = '#1a1a1a'; ell(x, sx - 100, 615, 34, 34); x.fill(); ell(x, sx + 100, 615, 34, 34); x.fill();
      x.strokeStyle = '#ccc'; x.lineWidth = 10; x.beginPath(); x.moveTo(sx, 380); x.lineTo(sx, 140); x.stroke();
      for (let k = 0; k < 8; k++) { x.fillStyle = k % 2 ? '#ffd040' : '#3ac8e8'; x.beginPath(); x.moveTo(sx, 110); x.arc(sx, 190, 230, Math.PI + k * Math.PI / 8, Math.PI + (k + 1) * Math.PI / 8); x.closePath(); x.fill(); }
      for (const [dx, cor] of [[-70, '#ff8ab8'], [0, '#8a5a3a'], [70, '#f4f0d0']]) { x.fillStyle = '#e8b870'; x.beginPath(); x.moveTo(sx + dx - 22, 360); x.lineTo(sx + dx + 22, 360); x.lineTo(sx + dx, 410); x.closePath(); x.fill(); x.fillStyle = cor; ell(x, sx + dx, 350, 28, 26); x.fill(); }
      poste(x, w * 0.10, 690, 500, noite);
    });
    return {
      WW: WWC, yMin: -420, yMax: H, cyBase: 0, slots: SLOTSC,
      draw(g, t, cam, api) { api.layer(ceu); api.layer(cidade); api.layer(verde); api.layer(chao); api.layer(objetos); api.personagens(); climaC(g, P); },
    };
  },
};

// ---------------------------------------------------------------- ACADEMIA (espelho, halteres, esteira, supino)
scenes['academia'] = {
  build(horaIn) {
    const pk = HORAM[horaIn] || 'dia';
    _s = 8401 + pk.length * 5;
    const parede = mkC(0.3, -420, H + 600, (x, w, hh) => {
      x.fillStyle = lg(x, 0, 0, 0, hh, [[0, '#2a2a34'], [1, '#1a1a22']]); x.fillRect(0, 0, w, hh);
      x.fillStyle = '#e8c020'; x.fillRect(0, 1060, w, 26);
      x.fillStyle = 'rgba(200,230,255,0.16)'; x.fillRect(w * 0.15, 560, w * 0.7, 480); x.strokeStyle = '#8a8a9a'; x.lineWidth = 12; x.strokeRect(w * 0.15, 560, w * 0.7, 480);   // espelho
      x.fillStyle = 'rgba(255,255,255,0.10)'; for (let k = 0; k < 5; k++) { x.beginPath(); x.moveTo(w * 0.2 + k * 260, 560); x.lineTo(w * 0.2 + k * 260 + 120, 560); x.lineTo(w * 0.2 + k * 260 - 40, 1040); x.lineTo(w * 0.2 + k * 260 - 160, 1040); x.closePath(); x.fill(); }
      x.fillStyle = '#e8c020'; x.font = 'bold 90px sans-serif'; x.textAlign = 'center'; x.fillText('NO PAIN NO GAIN', w * 0.5, 470);
      for (let k = 0; k < 6; k++) glow(x, w * (0.1 + k * 0.16), 120, 260, '#ffffff', 0.22);
    });
    const aparelhos = mkC(0.65, 900, 820, (x, w, hh) => {
      // rack de halteres
      const rx = w * 0.24; x.fillStyle = '#3a3a44'; x.fillRect(rx - 300, 300, 600, 24); x.fillRect(rx - 300, 420, 600, 24); x.fillRect(rx - 300, 300, 20, 300); x.fillRect(rx + 280, 300, 20, 300);
      for (let k = 0; k < 7; k++) for (const yy of [280, 400]) { x.fillStyle = '#111'; ell(x, rx - 250 + k * 84, yy, 24 + k * 2, 24 + k * 2); x.fill(); x.fillStyle = '#555'; x.fillRect(rx - 270 + k * 84, yy - 6, 40, 12); }
      // esteira
      const ex = w * 0.74; x.fillStyle = '#2a2a2a'; x.beginPath(); x.moveTo(ex - 320, 560); x.lineTo(ex + 260, 560); x.lineTo(ex + 300, 520); x.lineTo(ex - 280, 520); x.closePath(); x.fill();
      x.fillStyle = '#444'; x.fillRect(ex + 200, 260, 26, 280); x.fillStyle = '#1a1a1a'; rrect(x, ex + 150, 220, 140, 70, 14); x.fill(); x.fillStyle = '#3aff8a'; x.fillRect(ex + 170, 236, 100, 34);
    });
    const chao = mkC(1.0, 1400, 820, (x, w, hh) => {
      x.fillStyle = lg(x, 0, 0, 0, hh, [[0, '#3a3a40'], [1, '#222228']]); x.fillRect(0, 20, w, hh);
      x.strokeStyle = 'rgba(255,255,255,0.05)'; x.lineWidth = 4; for (let px = 0; px < w; px += 160) { x.beginPath(); x.moveTo(px, 20); x.lineTo(px - 100, hh); x.stroke(); }
      // supino no chao
      const sx = w * 0.42; x.fillStyle = '#1a1a1a'; rrect(x, sx - 180, 120, 360, 50, 20); x.fill(); x.fillStyle = '#555'; x.fillRect(sx - 280, 40, 560, 14); x.fillStyle = '#111'; ell(x, sx - 290, 47, 26, 66); x.fill(); ell(x, sx + 290, 47, 26, 66); x.fill();
      x.fillStyle = '#e83a3a'; ell(x, w * 0.7, 300, 60, 60); x.fill(); x.fillStyle = '#2a8ae8'; rrect(x, w * 0.16, 360, 200, 40, 14); x.fill();   // bola + colchonete
    });
    return {
      WW: WWC, yMin: -420, yMax: H, cyBase: 0, slots: SLOTSC,
      draw(g, t, cam, api) { api.layer(parede); api.layer(aparelhos); api.layer(chao); api.personagens(); g.fillStyle = 'rgba(255,240,220,0.04)'; g.fillRect(0, 0, W, H); },
    };
  },
};

// ---------------------------------------------------------------- PREDIO (hall: elevador, caixas de correio, portaria)
scenes['predio'] = {
  build(horaIn) {
    const pk = HORAM[horaIn] || 'dia';
    _s = 9503 + pk.length * 3;
    const parede = mkC(0.3, -420, H + 600, (x, w, hh) => {
      x.fillStyle = lg(x, 0, 0, 0, hh, [[0, '#e8dcc8'], [1, '#c8b89c']]); x.fillRect(0, 0, w, hh);
      x.fillStyle = '#8a6a4a'; x.fillRect(0, 1030, w, 60);
      // elevador
      const ex = w * 0.56; x.fillStyle = '#9aa0a8'; x.fillRect(ex - 230, 440, 460, 640); x.fillStyle = lg(x, ex - 220, 0, ex + 220, 0, [[0, '#c8ccd4'], [0.5, '#f0f2f6'], [1, '#b8bcc4']]); x.fillRect(ex - 210, 470, 200, 610); x.fillRect(ex + 10, 470, 200, 610);
      x.fillStyle = '#1a1a1a'; rrect(x, ex - 80, 370, 160, 50, 10); x.fill(); x.fillStyle = '#ff3a3a'; x.font = 'bold 40px monospace'; x.textAlign = 'center'; x.fillText('3 ▲', ex, 410);
      x.fillStyle = '#c8c8d0'; rrect(x, ex + 260, 700, 50, 110, 10); x.fill(); x.fillStyle = '#ffd040'; ell(x, ex + 285, 730, 12, 12); x.fill(); ell(x, ex + 285, 780, 12, 12); x.fill();
      // caixas de correio
      const cx = w * 0.18; for (let i = 0; i < 4; i++) for (let k = 0; k < 3; k++) { x.fillStyle = '#b89a5a'; x.fillRect(cx - 200 + i * 100, 560 + k * 90, 90, 80); x.fillStyle = '#5a4a2a'; x.fillRect(cx - 190 + i * 100, 580 + k * 90, 70, 10); x.fillStyle = '#3a2a1a'; x.font = 'bold 22px sans-serif'; x.textAlign = 'center'; x.fillText(String(100 + (k + 1) * 100 + i + 1), cx - 155 + i * 100, 625 + k * 90); }
      // quadro de avisos
      x.fillStyle = '#c89a5a'; x.fillRect(w * 0.82 - 140, 560, 280, 220); for (let k = 0; k < 4; k++) { x.fillStyle = pick(['#fff4a0', '#a0e8ff', '#ffc0d8']); x.save(); x.translate(w * 0.82 - 70 + (k % 2) * 140, 620 + Math.floor(k / 2) * 100); x.rotate(rr(-0.1, 0.1)); x.fillRect(-55, -40, 110, 80); x.restore(); }
      glow(x, w * 0.5, 200, 800, '#fff6d8', 0.2);
    });
    const objetos = mkC(0.7, 1000, 700, (x, w, hh) => {
      const px = w * 0.86; x.fillStyle = '#7a4a2a'; rrect(x, px - 200, 260, 400, 260, 20); x.fill(); x.fillStyle = '#a86a3a'; x.fillRect(px - 220, 240, 440, 30);   // portaria
      const vx = w * 0.06; x.fillStyle = '#c86a3a'; rrect(x, vx - 70, 380, 140, 140, 20); x.fill(); for (let k = 0; k < 9; k++) { x.fillStyle = k % 2 ? '#2a8a4a' : '#3aa85a'; ell(x, vx + rr(-90, 90), 380 - rr(0, 220), 40, 90, rr(-0.6, 0.6)); x.fill(); }   // planta
    });
    const chao = mkC(1.0, 1400, 820, (x, w, hh) => {
      for (let py = 20; py < hh; py += 90) for (let px = 0; px < w; px += 90) { x.fillStyle = ((px + py) / 90) % 2 ? '#e8e4dc' : '#3a3a40'; x.fillRect(px, py, 90, 90); }
      x.fillStyle = 'rgba(255,255,255,0.10)'; x.fillRect(0, 20, w, 120);
    });
    return {
      WW: WWC, yMin: -420, yMax: H, cyBase: 0, slots: SLOTSC,
      draw(g, t, cam, api) { api.layer(parede); api.layer(objetos); api.layer(chao); api.personagens(); },
    };
  },
};
