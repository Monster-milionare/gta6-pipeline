// 30 DIAS PRA MUDAR (serie interativa, 30/11/2026): o Ze tem 30 dias pra conquistar a Bia e o publico decide cada dia.
// Carregado depois de ambiente_humor.js (usa os mesmos utilitarios: hParede, hMadeira, hQuadro, hCam, canvasTex...).
//   quarto    o quarto bagunçado do Ze: cama, PC com caixas de pizza, poster, janela
//   academia  espelho, halteres, supino, esteira, faixa "NO PAIN NO GAIN"
// (o restaurante do humor vira a lanchonete onde a Bia trabalha; escritorio = o trampo do Ze; elevador = o predio)

Object.assign(PAPEIS, {
  ze:    {roupa: 0xf08a24, pele: 0xf0c49a, cabelo: 0x3a2414, chapeu: 'bone', corChapeu: 0x1f3f7a, barba: 0x5a3a22, cinto: 0x2a2a3a, barrigao: true, mancha: true},
  bia:   {roupa: 0x7a3ad8, pele: 0xb97a52, vestido: true, cabelo: 0x2a1408, cabeloLongo: true, colar: 0xf2e6c8, flor: 0xffd23f, batom: true},
  tiao:  {roupa: 0x2f8a6a, pele: 0x8d5733, cabelo: 0x111111, cinto: 0x2a2a3a, oculos: true, botoes: 0xffffff},
  cida:  {roupa: 0xd84a7a, pele: 0xe3b48a, vestido: true, cabelo: 0x9a9aa2, chapeu: 'coque', palito: 0xd9b24a, oculos: true, colar: 0xf2e6c8},
  rafa:  {roupa: 0x15151a, pele: 0xc98a5a, cabelo: 0xd9b24a, cinto: 0x0a0a0a, escala: 1.14, regata: true},
});

(function () {
  const _ce = window.chapeuExtra;
  window.chapeuExtra = function (o, cab, g) {
    _ce(o, cab, g);
    if (o.barrigao) { const b = mesh(new THREE.SphereGeometry(0.62, 16, 12), M(o.roupa), 0, 0.78, 0.18, g); b.scale.set(1.12, 0.92, 0.95); }
    if (o.mancha) mesh(new THREE.CircleGeometry(0.11, 10), M(0x8a4a14), 0.18, 0.95, 0.75, g);
    if (o.cabeloLongo) {      // cabelo comprido e volumoso (cachos caindo nos ombros)
      const mc = M(o.cabelo, {flatShading: true});
      const topo = mesh(new THREE.SphereGeometry(0.66, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.36), mc, 0, 0.12, -0.1, cab); topo.scale.set(1.08, 1.0, 1.06); topo.rotation.x = -0.35;
      for (const s of [-1, 1]) for (let k = 0; k < 4; k++) mesh(new THREE.SphereGeometry(0.2, 8, 6), mc, s * (0.56 + k * 0.02), -0.12 - k * 0.2, -0.05 - k * 0.04, cab);
      for (let k = 0; k < 5; k++) mesh(new THREE.SphereGeometry(0.3, 8, 6), mc, -0.4 + k * 0.2, -0.35 - (k % 2) * 0.12, -0.38, cab);
    }
    if (o.regata) for (const s of [-1, 1]) { const m = mesh(new THREE.SphereGeometry(0.24, 10, 8), M(o.pele), 0.5 * s, 1.25, 0.05, g); m.scale.set(1, 0.9, 1); }
  };
})();

// ================================================================ 5) QUARTO DO ZE
(function () {
  const a = novoAmb('quarto', cfgInterior({hemiCeu: 0xf4f0ff, hemiChao: 0x4a3a30, hemiInt: 1.25, pontoCor: 0xfff0d8, pontoInt: 14, pontoDist: 12, pontoPos: [0, 3.2, -1.5],
    dirCor: 0xfff4e0, dirInt: 0.6, fundo: 0x1a1830, nevoa: [0x1a1830, 14, 40]}));
  a.g.position.x = 8200;
  const piso = hMadeira('#8a5a32', '50,28,12'); piso.wrapS = piso.wrapT = THREE.RepeatWrapping; piso.repeat.set(3, 4);
  mesh(new THREE.BoxGeometry(9, 0.3, 9), new THREE.MeshStandardMaterial({map: piso, roughness: 0.75}), 0, -0.15, -2.5, a.g).receiveShadow = true;
  hParede(a, 9, 3.6, -6.5, 0x4a6a9a); hParede(a, 9, 3.6, -2.5, 0x41608c, -4.5, Math.PI / 2); hParede(a, 9, 3.6, -2.5, 0x41608c, 4.5, Math.PI / 2);
  hJanelaNoite(a, 1.6, 2.2, -6.38, 1.8, 1.4);
  // poster de time e de jogo
  hQuadro(a, -1.8, 2.3, -6.38, 1.1, 1.5, (g, w, h) => { g.fillStyle = '#111'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd23f'; g.font = 'bold 34px sans-serif'; g.textAlign = 'center';
    g.fillText('GAME', w / 2, 70); g.fillText('OVER', w / 2, 110); g.fillStyle = '#e8203a'; g.beginPath(); g.arc(w / 2, 200, 40, 0, 7); g.fill(); });
  // cama baguncada
  mesh(new THREE.BoxGeometry(2.0, 0.5, 3.0), M(0x5a3a22), -3.2, 0.25, -4.6, a.g);
  mesh(new THREE.BoxGeometry(1.9, 0.25, 2.9), M(0xe8e4dc), -3.2, 0.62, -4.6, a.g);
  const lencol = mesh(new THREE.BoxGeometry(1.95, 0.18, 1.9), M(0x2f6a8a), -3.15, 0.8, -4.1, a.g); lencol.rotation.z = 0.05; lencol.rotation.y = 0.12;
  mesh(new THREE.BoxGeometry(0.9, 0.2, 0.5), M(0xf6f6f2), -3.2, 0.85, -5.7, a.g);
  // mesa do PC com caixas de pizza e latinhas
  mesh(new THREE.BoxGeometry(2.2, 0.08, 0.9), M(0x2a2a30), 3.0, 0.9, -5.6, a.g);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(0.06, 0.9, 0.8), M(0x2a2a30), 3.0 + s * 1.05, 0.45, -5.6, a.g);
  mesh(new THREE.BoxGeometry(1.0, 0.6, 0.05), M(0x111114), 3.0, 1.35, -5.95, a.g); mesh(new THREE.BoxGeometry(0.94, 0.54, 0.02), B(0x3ab0ff), 3.0, 1.35, -5.92, a.g);
  brilho(0x3ab0ff, 0.6, 3.0, 1.35, -5.6, a.g);
  for (let k = 0; k < 3; k++) { const p = mesh(new THREE.BoxGeometry(0.75, 0.07, 0.75), M(0xd8b07a), 3.2 + (k % 2) * 0.1, 0.98 + k * 0.07, -5.4, a.g); p.rotation.y = k * 0.3; }
  for (let k = 0; k < 4; k++) mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.16, 10), M([0xe8203a, 0x2a8a3a, 0xe8203a, 0xd9b24a][k]), 2.2 + k * 0.18, 1.02, -5.2, a.g);
  for (let k = 0; k < 5; k++) { const p = mesh(new THREE.BoxGeometry(0.75, 0.07, 0.75), M(0xd8b07a), -0.6 + rr(-0.4, 0.4), 0.04 + k * 0.07, -5.8, a.g); p.rotation.y = rr(-0.5, 0.5); }
  // guarda-roupa com porta aberta e roupa no chao
  mesh(new THREE.BoxGeometry(1.6, 3.0, 0.7), M(0x6a4a2a), 3.9, 1.5, -3.2, a.g);
  for (let k = 0; k < 4; k++) { const r = mesh(new THREE.BoxGeometry(0.6, 0.06, 0.4), M([0x8a1f2e, 0x1f3f7a, 0xe8e4dc, 0x2f6a3a][k]), 2.2 + rr(-0.8, 0.8), 0.03, -1.6 + rr(-0.8, 0.8), a.g); r.rotation.y = rr(0, 3); }
  a.pontos = {cama: {pos: [-3.2, 0.9, -4.6], cam: [-0.6, 2.2, -1.2]}, computador: {pos: [3.0, 1.35, -5.95], cam: [1.6, 1.8, -3.4]}, janela: {pos: [1.6, 2.2, -6.4], cam: [0.4, 1.9, -2.6]},
    espelho: {pos: [3.9, 1.8, -2.8], cam: [1.6, 1.9, -1.2]}};
  // Ze a esquerda, quem visita (mae/Tiao) a direita, os dois de frente pra camera, meio de lado um pro outro
  hCam(a, 'ampla', [0.0, 2.2, 3.6], [0, 1.4, -2.4], 58);
  hCam(a, 'grupo', [0.4, 2.0, 2.6], [0.1, 1.5, -2.0], 56);
  hCam(a, 'alto', [-2.6, 3.4, 0.8], [0.2, 0.8, -3.2], 66);
  hCam(a, 'eu-frente', [0.2, 1.95, 1.6], [-0.9, 1.6, -1.6], 50);
  hCam(a, 'eu-lado', [1.6, 2.0, 0.6], [-0.9, 1.55, -1.6], 52);
  hCam(a, 'f0c', [-0.3, 1.95, 0.5], [1.0, 1.6, -1.8], 50); hCam(a, 'f0', [-1.2, 2.0, 1.4], [1.0, 1.55, -1.8], 52);
  hCam(a, 'f1c', [0.0, 1.95, 0.9], [0.2, 1.6, -3.6], 50); hCam(a, 'f1', [-1.0, 2.0, 1.2], [0.2, 1.55, -3.6], 52);
  stdCams(a, [-0.9, -1.6], [0.2, 1.6, 3.0], [[1.0, -1.8, 0], [0.2, -3.6, 0]]);
})();

// ================================================================ 6) ACADEMIA
(function () {
  const a = novoAmb('academia', cfgInterior({hemiCeu: 0xf6f8ff, hemiChao: 0x3a3a40, hemiInt: 1.35, pontoCor: 0xf6f8ff, pontoInt: 20, pontoDist: 18, pontoPos: [0, 4.2, -3],
    dirCor: 0xffffff, dirInt: 0.7, fundo: 0x22242a, nevoa: [0x22242a, 16, 46]}));
  a.g.position.x = 8500;
  const borracha = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#26282e'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(255,255,255,${rnd() * 0.06})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
    g.strokeStyle = '#1a1c20'; g.lineWidth = 3; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, h); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke(); } });
  borracha.wrapS = borracha.wrapT = THREE.RepeatWrapping; borracha.repeat.set(4, 4);
  mesh(new THREE.BoxGeometry(14, 0.3, 12), new THREE.MeshStandardMaterial({map: borracha, roughness: 0.95}), 0, -0.15, -3, a.g).receiveShadow = true;
  hParede(a, 14, 4.5, -9, 0xe8e8ec); hParede(a, 12, 4.5, -3, 0xd8dce2, -7, Math.PI / 2); hParede(a, 12, 4.5, -3, 0xd8dce2, 7, Math.PI / 2);
  mesh(new THREE.BoxGeometry(9, 2.4, 0.05), new THREE.MeshStandardMaterial({color: 0xb8c4d4, metalness: 0.9, roughness: 0.06}), 0, 1.7, -8.92, a.g);   // espelhao
  mesh(new THREE.BoxGeometry(14, 0.5, 0.06), M(0xe8203a), 0, 3.7, -8.9, a.g);
  hQuadro(a, 0, 3.7, -8.85, 5.6, 0.5, (g, w, h) => { g.fillStyle = '#e8203a'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffffff'; g.font = 'bold 22px sans-serif'; g.textAlign = 'center'; g.fillText('NO PAIN NO GAIN', w / 2, h * 0.72); });
  // rack de halteres
  mesh(new THREE.BoxGeometry(4.2, 0.9, 0.7), M(0x15151a), -3.8, 0.45, -7.6, a.g);
  for (let k = 0; k < 8; k++) for (const s of [-1, 1]) { const d = mesh(new THREE.CylinderGeometry(0.13 + k * 0.012, 0.13 + k * 0.012, 0.1, 12), M(0x2a2a30), -5.6 + k * 0.5 + s * 0.14, 1.05, -7.6, a.g); d.rotation.z = Math.PI / 2; }
  // supino
  mesh(new THREE.BoxGeometry(0.5, 0.45, 1.8), M(0x15151a), 3.4, 0.45, -5.5, a.g); for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(0.08, 1.5, 0.08), M(0x8a8a92), 3.4 + s * 0.7, 0.75, -6.2, a.g);
  const barra = mesh(new THREE.CylinderGeometry(0.03, 0.03, 2.2, 8), M(0xc8ccd4, {metalness: 0.8}), 3.4, 1.45, -6.2, a.g); barra.rotation.z = Math.PI / 2;
  for (const s of [-1, 1]) { const p = mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.1, 18), M(0x15151a), 3.4 + s * 0.95, 1.45, -6.2, a.g); p.rotation.z = Math.PI / 2; }
  // esteira
  mesh(new THREE.BoxGeometry(0.9, 0.2, 2.2), M(0x2a2a30), -4.6, 0.12, -3.2, a.g); mesh(new THREE.BoxGeometry(0.7, 0.03, 2.0), M(0x111114), -4.6, 0.24, -3.2, a.g);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(0.06, 1.3, 0.06), M(0x8a8a92), -4.6 + s * 0.4, 0.8, -4.2, a.g);
  mesh(new THREE.BoxGeometry(0.9, 0.35, 0.12), M(0x15151a), -4.6, 1.45, -4.25, a.g); mesh(new THREE.BoxGeometry(0.5, 0.22, 0.02), B(0x3ae07a), -4.6, 1.47, -4.18, a.g);
  // bebedouro, toalhas e luzes
  mesh(new THREE.BoxGeometry(0.5, 1.2, 0.5), M(0xe8ecf0), 6.2, 0.6, -6.5, a.g);
  for (let k = 0; k < 4; k++) { mesh(new THREE.BoxGeometry(2.0, 0.05, 0.25), M(0xf6f6f2), -3 + k * 2.4, 4.45, -4, a.g); brilho(0xffffff, 1.0, -3 + k * 2.4, 4.3, -4, a.g); }
  a.pontos = {halteres: {pos: [-3.8, 1.05, -7.6], cam: [-1.6, 2.0, -4.6]}, supino: {pos: [3.4, 1.45, -6.2], cam: [1.4, 2.0, -3.4]}, esteira: {pos: [-4.6, 1.0, -3.2], cam: [-2.2, 1.9, -0.8]},
    espelho: {pos: [0, 1.7, -8.9], cam: [0, 2.0, -4.4]}};
  hCam(a, 'ampla', [0.0, 2.6, 4.4], [0, 1.4, -3.0], 60);
  hCam(a, 'grupo', [0.6, 2.2, 2.8], [0.1, 1.5, -2.2], 56);
  hCam(a, 'alto', [-3.4, 4.0, 1.0], [0.4, 0.8, -4.0], 66);
  hCam(a, 'eu-frente', [0.2, 1.95, 1.6], [-0.9, 1.6, -1.6], 50);
  hCam(a, 'eu-lado', [1.6, 2.0, 0.6], [-0.9, 1.55, -1.6], 52);
  hCam(a, 'f0c', [-0.3, 2.05, 0.5], [1.0, 1.7, -1.8], 50); hCam(a, 'f0', [-1.2, 2.1, 1.4], [1.0, 1.65, -1.8], 52);
  hCam(a, 'f1c', [1.4, 2.0, 0.6], [2.6, 1.65, -3.4], 50); hCam(a, 'f1', [0.4, 2.0, 1.0], [2.6, 1.6, -3.4], 52);
  stdCams(a, [-0.9, -1.6], [0.2, 1.6, 3.0], [[1.0, -1.8, 0], [2.6, -3.4, 0]]);
})();
