// Los techos de España: web del cuaderno de montaña.
// Datos: data/picos.json (cumbres), data/excursiones.json (salidas, opcional), data/fotos.json (fotos del PDF por id),
// ilustraciones/<id>.svg y ilustraciones/creditos.json (dibujos y fotos HD, opcionales), rutas/<id>.geojson (recorridos, opcionales),
// data/ccaa.json y data/prov.json (contornos).
{
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const nf = n => (n == null || n === '' || isNaN(n)) ? (n ?? '') : Number(n).toLocaleString('es-ES', {maximumFractionDigits: 1}).replace(/^(\d)(\d{3})(?!\d)/, '$1.$2');
const norm = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z]/g, '');
const paras = t => String(t || '').split(/\n\s*\n|\n/).map(x => x.trim()).filter(Boolean).map(x => `<p>${esc(x)}</p>`).join('');
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
const fechaCorta = iso => { if (!iso) return ''; const [y, m, d] = iso.split('-'); return d ? `${+d} ${MESES[+m - 1]} ${y}` : m ? `${MESES[+m - 1]} ${y}` : y; };

// Comunidades: código del contorno -> nombre visible y alias para casar con los datos
const CCAA = {
  '01': ['Andalucía', ['andalucia']], '02': ['Aragón', ['aragon']], '03': ['Asturias', ['asturias', 'principadodeasturias']],
  '04': ['Islas Baleares', ['baleares', 'illesbalears', 'islasbaleares']], '05': ['Canarias', ['canarias', 'islascanarias']],
  '06': ['Cantabria', ['cantabria']], '07': ['Castilla y León', ['castillayleon', 'castillaleon']],
  '08': ['Castilla-La Mancha', ['castillalamancha']], '09': ['Cataluña', ['cataluna', 'catalunya']],
  '10': ['Comunidad Valenciana', ['valencia', 'comunidadvalenciana', 'cvalenciana']], '11': ['Extremadura', ['extremadura']],
  '12': ['Galicia', ['galicia']], '13': ['Madrid', ['madrid', 'comunidaddemadrid']], '14': ['Murcia', ['murcia', 'regiondemurcia']],
  '15': ['Navarra', ['navarra']], '16': ['País Vasco', ['paisvasco', 'euskadi']], '17': ['La Rioja', ['larioja', 'rioja']]
};
const aliasToCode = {};
for (const [c, [, al]] of Object.entries(CCAA)) al.forEach(a => aliasToCode[a] = c);
const codeOf = name => aliasToCode[norm(name)] || null;
const ccName = d => d.cc ? CCAA[d.cc][0] : (d.comunidad || '');

const COMPANEROS = ['Myriam', 'Jorge', 'Guillermo', 'María', 'Javier', 'Patti', 'Carlos', 'Paco V.', 'Manolo', 'Sonsoles E.', 'Miguel', 'Germán', 'Juan', 'Carlos Javier', 'Ángel Luís', 'Cristóbal', 'Paco B.', 'Nicky', 'Alberto', 'Mercedes', 'Isa', 'Iñigo', 'Irene', 'Iván', 'Pedro', 'Puri', 'Mamen', 'Piti', 'Sonsoles M.G.', 'Susana', 'Arturo', 'Josep', 'Juanrra', 'Miguel Ángel', 'José Antonio', 'Juan Carlos', 'José Mª', 'Carlos', 'Jesús', 'Ángela', 'Turbón'];
const TIPO = {autonomico: 'Techo autonómico', provincial: 'Techo provincial', emblematico: 'Cumbre emblemática'};

// ---------- Dibujo a línea ----------
const hash = str => { let h = 2166136261; for (const c of String(str)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; };
const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function topoPaths(w, h, seed, levels = 14) {
  // Curvas de nivel decorativas a partir de un relieve suave
  const r = rng(seed), nx = 90, ny = Math.max(20, Math.round(90 * h / Math.max(w, 1))), v = new Array(nx * ny);
  const waves = Array.from({length: 6}, () => [r() * 6 + 1.5, r() * 6 + 1.5, r() * 6.28, r() * 6.28, r() * .7 + .3]);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    let z = 0; const x = i / nx, y = j / ny;
    for (const [a, b, p, q, m] of waves) z += m * Math.sin(a * x * 3.1 + p) * Math.cos(b * y * 3.1 + q);
    v[j * nx + i] = z;
  }
  const cs = d3.contours().size([nx, ny]).thresholds(levels)(v);
  const pr = d3.geoPath(d3.geoTransform({point(x, y) { this.stream.point(x * w / (nx - 1), y * h / (ny - 1)); }}));
  return cs.map(c => `<path d="${pr(c)}"/>`).join('');
}
// Silueta generada (de reserva mientras no haya ilustración propia). Devuelve los puntos de la cresta.
function ridgePts(d, W = 600, H = 300) {
  const r = rng(hash(d.id)), base = H;
  const peakY = 30 + (1 - Math.min(d.altitud, 3800) / 3800) * 90;
  const px = W * (.38 + r() * .24);
  let pts = [[0, base - 10 - r() * 25], [px * .28, base - 60 - r() * 50], [px * .55, peakY + 80 + r() * 40], [px * .82, peakY + 30 + r() * 25], [px, peakY],
    [px + (W - px) * .18, peakY + 24 + r() * 22], [px + (W - px) * .45, peakY + 75 + r() * 40], [px + (W - px) * .75, base - 65 - r() * 40], [W, base - 12 - r() * 20]];
  for (const amp of [11, 5.5, 2.7]) {
    const out = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
      out.push([(x0 + x1) / 2 + (r() - .5) * amp * .5, Math.max((y0 + y1) / 2 + (r() - .5) * amp * 2, peakY + 5)], pts[i]);
    }
    pts = out;
  }
  return {pts, px, peakY, r};
}
function mountainArt(d, W = 600, H = 300) {
  const {pts, px, peakY, r} = ridgePts(d, W, H);
  const line = d3.line();
  const iTop = pts.findIndex(p => p[1] === peakY);
  const ar = [[px, peakY]]; let ax = px, ay = peakY;
  for (let i = 0; i < 6; i++) { ax += (r() - .35) * 18; ay += 20 + r() * 16; ar.push([ax, ay]); }
  const hatch = [];
  for (let i = iTop + 2; i < Math.min(pts.length - 1, iTop + 22); i += 2) { const [x, y] = pts[i]; hatch.push(`M${x} ${y}l${-6 - r() * 6} ${11 + r() * 15}`); }
  const flag = d.estado === 'hecho' ? `<path class="flag" d="M${px} ${peakY}V${peakY - 28}"/><path class="flagf" d="M${px} ${peakY - 28}l15 5.5-15 5.5z"/>` : '';
  return `<svg class="art" viewBox="0 -40 ${W} ${H + 40}" preserveAspectRatio="xMidYMax meet" aria-hidden="true"><path d="${line(pts)}"/><path class="hatch" d="${line(ar)}"/><path class="hatch" d="${hatch.join('')}"/>${flag}</svg>`;
}
const GLYPH = 'M-12 6-4-5 0 0 5-8 12 6';
const glyphSvg = d => `<svg class="glyph${d.tipo === 'autonomico' ? ' aut' : ''}${d.estado === 'pendiente' ? ' pend' : ''}" viewBox="-15 -9 30 18" aria-hidden="true"><path d="${GLYPH}"/></svg>`;
const coordTxt = d => `${Math.abs(d.lat).toFixed(4)}° ${d.lat >= 0 ? 'N' : 'S'} · ${Math.abs(d.lon).toFixed(4)}° ${d.lon >= 0 ? 'E' : 'W'}`;

// Ilustraciones propias (ilustraciones/<id>.svg): se cargan si existen y se limpian antes de insertarlas
const illCache = new Map();
let illIndex = null, illInfo = {};
function loadIll(id) {
  if (illIndex && !illIndex.has(id)) return Promise.resolve(null);
  if (!illCache.has(id)) illCache.set(id, fetch(`ilustraciones/${encodeURIComponent(id)}.svg`).then(r => r.ok ? r.text() : null).then(t => {
    if (!t || !/<svg[\s>]/i.test(t)) return null;
    const doc = new DOMParser().parseFromString(t, 'image/svg+xml');
    const s = doc.querySelector('svg'); if (!s) return null;
    s.querySelectorAll('script,foreignObject,image,use,a,style').forEach(n => n.remove());
    s.querySelectorAll('*').forEach(n => [...n.attributes].forEach(a => { if (/^on/i.test(a.name) || /href/i.test(a.name)) n.removeAttribute(a.name); }));
    [...s.attributes].forEach(a => { if (/^on/i.test(a.name)) s.removeAttribute(a.name); });
    s.removeAttribute('width'); s.removeAttribute('height');
    if (!s.getAttribute('preserveAspectRatio')) s.setAttribute('preserveAspectRatio', 'xMidYMax meet');
    s.setAttribute('aria-hidden', 'true'); s.setAttribute('class', 'art own');
    return s.outerHTML;
  }).catch(() => null));
  return illCache.get(id);
}
function illInto(el, d) {
  el.innerHTML = mountainArt(d);
  loadIll(d.id).then(t => { if (t && el.isConnected) { el.innerHTML = t; el.parentNode?.classList.add('has-own'); } });
}

// ---------- Estado y carga ----------
let picos = [], byId = {}, fotos = {}, creditos = {}, excursiones = [], exById = {}, gastro = null;
const getJSON = u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.json(); });
const opt = u => getJSON(u).catch(() => null);

$('#comp').innerHTML = COMPANEROS.map(n => `<li>${esc(n)}</li>`).join('');

Promise.all([getJSON('data/ccaa.json'), getJSON('data/prov.json'), getJSON('data/picos.json'), opt('data/fotos.json'), opt('ilustraciones/creditos.json'), opt('data/excursiones.json'), opt('ilustraciones/manifest.json'), opt('data/gastronomia.json')])
  .then(([ccaa, prov, p, f, cr, ex, ix, ga]) => {
    fotos = f || {}; creditos = cr || {}; gastro = ga?.picos ? ga : null;
    if (ix?.picos) { illIndex = new Set(Object.keys(ix.picos)); illInfo = ix.picos; }
    picos = p.filter(x => x && x.id && x.lat != null && x.lon != null);
    picos.forEach(x => {
      byId[x.id] = x;
      x.ccs = [...new Set([x.comunidad, ...(x.comunidades || [])].map(codeOf).filter(Boolean))]; x.cc = x.ccs[0] || null;
      x.primera = (x.rutas || []).map(r => r.fechaISO).filter(Boolean).sort()[0] || null;
    });
    buildExcursiones(ex);
    $('#stHechos').textContent = picos.filter(x => x.estado === 'hecho').length;
    $('#loading').remove();
    drawMap(ccaa, prov);
    renderList();
    $('#ccSel').innerHTML += Object.entries(CCAA).sort((a, b) => a[1][0].localeCompare(b[1][0], 'es')).map(([c, [n]]) => `<option value="${c}">${esc(n)}</option>`).join('');
    new ResizeObserver(() => { if (!$('#v-mapa').hidden) fitMap(); }).observe($('#mapbox'));
    let skyW = 0;
    new ResizeObserver(() => { const w = $('.plate').clientWidth; if (!$('#v-alturas').hidden && w !== skyW) { skyW = w; renderSky(); } }).observe($('.plate'));
    route();
  })
  .catch(err => { const l = $('#loading'); if (l) l.textContent = 'No se pudieron cargar los datos.'; console.error(err); });

function buildExcursiones(ex) {
  // Si hay data/excursiones.json se usa; si no, cada ruta del cuaderno es una excursión
  if (Array.isArray(ex) && ex.length) {
    excursiones = ex.filter(e => e && e.id).map(e => {
      const ref = e.rutaRef && byId[e.rutaRef.pico] && (byId[e.rutaRef.pico].rutas || [])[e.rutaRef.indice];
      return {...e, picos: e.picos || [], perfil: e.perfil || ref?.perfil || null, acceso: e.acceso ?? ref?.acceso, descripcion: e.descripcion || ref?.descripcion || '', nota: e.nota ?? ref?.nota};
    });
  } else {
    excursiones = picos.flatMap(p => (p.rutas || []).map((r, i) => ({
      id: `${p.id}-${i + 1}`, titulo: r.nombre || `Ascensión a ${p.nombre}`, fecha: r.fecha, fechaISO: r.fechaISO || null,
      tipo: /esqu/i.test(`${r.fecha} ${r.nota || ''}`) ? 'esqui' : 'cumbre', picos: [p.id], rutaRef: {pico: p.id, indice: i},
      distanciaKm: null, desnivel: r.desnivel, tiempo: r.tiempo, dificultad: r.dificultad, exigencia: r.exigencia,
      descripcion: r.descripcion, acceso: r.acceso, nota: r.nota, perfil: r.perfil, track: null, fuente: 'pdf'
    })));
  }
  excursiones.forEach(e => exById[e.id] = e);
}
const excDePico = id => excursiones.filter(e => (e.picos || []).includes(id));

// ---------- Rutas (hash) ----------
const VIEWS = ['mapa', 'cumbres', 'pico', 'excursiones', 'exc', 'alturas', 'reto'];
const shown = new Set();
function route() {
  const h = decodeURIComponent(location.hash.slice(1));
  let v = 'mapa', arg = null;
  let sub = null;
  if (h.startsWith('pico-')) { v = 'pico'; [arg, sub] = h.slice(5).split('/'); }
  else if (h.startsWith('exc-')) { v = 'exc'; arg = h.slice(4); }
  else if (VIEWS.includes(h)) v = h;
  if (v === 'pico' && !byId[arg]) v = 'cumbres';
  if (v === 'exc' && !exById[arg]) v = 'excursiones';
  VIEWS.forEach(x => { const el = $(`#v-${x}`); if (el) el.hidden = x !== v; });
  const tab = v === 'pico' ? 'cumbres' : v === 'exc' ? 'excursiones' : v;
  $$('#tabs a').forEach(a => a.dataset.v === tab ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  if (v === 'mapa') fitMap();
  if (v === 'cumbres') renderCards();
  if (v === 'pico') renderPico(arg, sub);
  if (v === 'excursiones') renderExList();
  if (v === 'exc') renderExc(arg);
  if (v === 'alturas') renderSky();
  if (v === 'reto' && !shown.has('reto')) { renderYears(); renderTable(); }
  shown.add(v);
  if (v !== 'mapa') scrollTo({top: 0, behavior: 'instant'});
}
addEventListener('hashchange', route);
const go = h => { if (location.hash === h) route(); else location.hash = h; };

// ---------- Mapa ----------
const svg = d3.select('#map');
const root = svg.append('g');
const gLand = root.append('g'), gProv = root.append('g'), gInset = root.append('g'), gPk = root.append('g');
let projection, path, k = 1, glyphK = 1, ccaaGeo, provGeo, zoomed = null, sel = null, filtro = 'todos', query = '';
const lblOff = d => !(k >= 5 || (k >= 1.8 && d.tipo === 'autonomico'));
const zoom = d3.zoom().scaleExtent([1, 40]).on('zoom', e => {
  root.attr('transform', e.transform); k = e.transform.k;
  gPk.selectAll('.pk').attr('transform', d => `translate(${d.x},${d.y}) scale(${1 / k})`).classed('lbl-off', lblOff);
});
svg.call(zoom).on('dblclick.zoom', null);
function drawMap(ccaa, prov) {
  ccaaGeo = {type: 'FeatureCollection', features: ccaa.features.filter(f => CCAA[f.properties.cod_ccaa])};
  provGeo = prov;
  projection = d3.geoConicConformalSpain();
  path = d3.geoPath(projection);
}
let lastSize = '';
function fitMap() {
  if (!ccaaGeo) return;
  const box = $('#mapbox').getBoundingClientRect(), w = box.width, h = box.height;
  if (!w || !h || `${w}x${h}` === lastSize) return;
  lastSize = `${w}x${h}`;
  svg.attr('viewBox', `0 0 ${w} ${h}`);
  const t = $('#topo'); t.setAttribute('viewBox', `0 0 ${w} ${h}`); t.innerHTML = topoPaths(w, h, 7, 16);
  glyphK = Math.max(.45, Math.min(1, w / 820));
  projection.fitExtent(w < 600 ? [[10, 20], [w - 56, h - 10]] : [[24, 70], [w - 70, h - 24]], ccaaGeo);
  path = d3.geoPath(projection);
  gLand.selectAll('path').data(ccaaGeo.features).join('path').attr('class', 'ccaa').attr('d', path)
    .on('click', (e, d) => { e.stopPropagation(); zoomCCAA(d.properties.cod_ccaa); })
    .on('mousemove', (e, d) => tip(e, CCAA[d.properties.cod_ccaa][0])).on('mouseleave', () => tip());
  gProv.selectAll('path').data(provGeo.features).join('path').attr('class', 'prov').attr('d', path);
  gInset.selectAll('path').data([0]).join('path').attr('class', 'inset').attr('d', projection.getCompositionBorders());
  picos.forEach(d => { const p = projection([d.lon, d.lat]); d.x = p ? p[0] : -999; d.y = p ? p[1] : -999; });
  drawPeaks(); markCCAA();
}
function visible() {
  return picos.filter(d => {
    if (filtro === 'pendiente' && d.estado !== 'pendiente') return false;
    if (TIPO[filtro] && d.tipo !== filtro) return false;
    if (query && !norm([d.nombre, d.comunidad, (d.provincias || []).join(' '), d.sistema].join(' ')).includes(norm(query))) return false;
    return true;
  });
}
function drawPeaks() {
  const data = visible().slice().sort((a, b) => a.altitud - b.altitud);
  const s = gPk.selectAll('.pk').data(data, d => d.id).join(enter => {
    const g = enter.append('g');
    g.append('circle').attr('class', 'hit').attr('r', 14);
    g.append('path').attr('class', 'm'); g.append('path').attr('class', 'flag');
    g.append('text').attr('y', 20).attr('text-anchor', 'middle');
    g.on('click', (e, d) => { e.stopPropagation(); selectPico(d.id, true); })
     .on('mousemove', (e, d) => tip(e, `${d.nombre} · ${nf(d.altitud)} m`)).on('mouseleave', () => tip());
    return g;
  });
  s.attr('class', d => `pk ${d.tipo} ${d.estado}${sel === d.id ? ' sel' : ''}`)
    .attr('transform', d => `translate(${d.x},${d.y}) scale(${1 / k})`).classed('lbl-off', lblOff);
  s.select('.m').attr('d', d => { const q = (d.tipo === 'autonomico' ? 1.1 : d.tipo === 'provincial' ? .85 : .7) * glyphK; return `M${-12 * q} ${6 * q}L${-4 * q} ${-5 * q}L0 0L${5 * q} ${-8 * q}L${12 * q} ${6 * q}Z`; });
  s.select('.flag').attr('d', d => { const q = glyphK; return d.tipo === 'autonomico' && d.estado === 'hecho' ? `M${5.5 * q} ${-8.8 * q}v${-11 * q}l${7 * q} ${2.6 * q}-${7 * q} ${2.6 * q}` : ''; });
  s.select('text').text(d => d.nombre);
}
function tip(e, text) {
  const t = $('#tip');
  if (!e) { t.style.opacity = 0; return; }
  const b = $('#mapbox').getBoundingClientRect();
  t.textContent = text; t.style.opacity = 1;
  t.style.left = Math.min(e.clientX - b.left + 14, b.width - t.offsetWidth - 8) + 'px';
  t.style.top = (e.clientY - b.top + 14) + 'px';
}
function markCCAA() { gLand.selectAll('.ccaa').classed('off', d => zoomed && zoomed !== d.properties.cod_ccaa); }
function zoomCCAA(code) {
  const f = ccaaGeo.features.find(f => f.properties.cod_ccaa === code); if (!f) return;
  zoomed = code; markCCAA();
  const box = $('#mapbox').getBoundingClientRect(), [[x0, y0], [x1, y1]] = path.bounds(f);
  const s = Math.min(14, .85 / Math.max((x1 - x0) / box.width, (y1 - y0) / box.height));
  svg.transition().duration(reduced() ? 0 : 900).call(zoom.transform, d3.zoomIdentity.translate(box.width / 2, box.height / 2).scale(s).translate(-(x0 + x1) / 2, -(y0 + y1) / 2));
  $('#crumb').hidden = false; $('#crumbName').textContent = CCAA[code][0];
}
function resetZoom() {
  zoomed = null; sel = null; markCCAA(); $('#crumb').hidden = true; $('#peek').hidden = true; drawPeaks(); renderList();
  svg.transition().duration(reduced() ? 0 : 700).call(zoom.transform, d3.zoomIdentity);
}
svg.on('click', () => { if (zoomed || sel) resetZoom(); });
$('#back').onclick = resetZoom; $('#zreset').onclick = resetZoom;
$('#zin').onclick = () => svg.transition().duration(300).call(zoom.scaleBy, 1.6);
$('#zout').onclick = () => svg.transition().duration(300).call(zoom.scaleBy, 1 / 1.6);
function selectPico(id, fly) {
  const d = byId[id]; if (!d) return;
  sel = id; drawPeaks(); renderList();
  const pk = $('#peek'); pk.hidden = false;
  pk.innerHTML = `<button class="x" aria-label="Cerrar">×</button><div class="eyebrow">${esc(TIPO[d.tipo])}${d.estado === 'pendiente' ? ' · pendiente' : ''}</div>
    <div class="ill" id="peekIll"></div>
    <div class="nm">${esc(d.nombre)}</div><div class="al">${nf(d.altitud)} m · ${esc(ccName(d))}</div>
    <a class="btn" href="#pico-${esc(d.id)}">Ver ficha →</a>`;
  illInto($('#peekIll'), d);
  pk.querySelector('.x').onclick = e => { e.stopPropagation(); pk.hidden = true; sel = null; drawPeaks(); renderList(); };
  if (fly && d.x > -999) {
    zoomed = d.cc; markCCAA();
    if (d.cc) { $('#crumb').hidden = false; $('#crumbName').textContent = CCAA[d.cc][0]; }
    const box = $('#mapbox').getBoundingClientRect(), s = Math.max(k, 4.5);
    const dx = innerWidth > 900 ? -Math.min(170, box.width * .15) : 0, dy = innerWidth > 900 ? 0 : -box.height * .18;
    svg.transition().duration(reduced() ? 0 : 1100).call(zoom.transform, d3.zoomIdentity.translate(box.width / 2 + dx, box.height / 2 + dy).scale(s).translate(-d.x, -d.y));
  }
}
function renderList() {
  const groups = {};
  visible().forEach(d => (d.ccs.length ? d.ccs.map(c => CCAA[c][0]) : [d.comunidad || 'Otras']).forEach(g => (groups[g] ||= []).push(d)));
  $('#list').innerHTML = Object.keys(groups).sort((a, b) => a.localeCompare(b, 'es')).map(n => `<li class="grp">${esc(n)}</li>` +
    groups[n].sort((a, b) => (b.tipo === 'autonomico') - (a.tipo === 'autonomico') || b.altitud - a.altitud).map(d =>
      `<li><button data-id="${esc(d.id)}" class="${sel === d.id ? 'on' : ''}">${glyphSvg(d)}<span><span class="n">${esc(d.nombre)}</span><br><span class="s">${esc(TIPO[d.tipo] || '')}${d.estado === 'pendiente' ? ' · pendiente' : ''}</span></span><span class="a">${nf(d.altitud)} m</span></button></li>`).join('')).join('')
    || '<li class="grp">Ninguna cumbre coincide</li>';
}
$('#list').addEventListener('click', e => { const b = e.target.closest('button[data-id]'); if (b) selectPico(b.dataset.id, true); });
$$('#mf .chip').forEach(c => c.onclick = () => { filtro = c.dataset.f; $$('#mf .chip').forEach(x => x.setAttribute('aria-pressed', x === c)); renderList(); drawPeaks(); });
$('#q').addEventListener('input', e => { query = e.target.value.trim(); renderList(); drawPeaks(); });

// ---------- Cumbres (tarjetas) ----------
let cFiltro = 'todos';
function cumbresOrdenadas() {
  const cc = $('#ccSel').value, ord = $('#ordSel').value;
  return picos.filter(d => (cFiltro === 'todos' || (cFiltro === 'pendiente' ? d.estado === 'pendiente' : d.tipo === cFiltro)) && (!cc || d.ccs.includes(cc)))
    .sort(ord === 'nombre' ? (a, b) => a.nombre.localeCompare(b.nombre, 'es') : ord === 'fecha' ? (a, b) => (b.primera || '').localeCompare(a.primera || '') : ord === 'cc' ? (a, b) => ccName(a).localeCompare(ccName(b), 'es') || b.altitud - a.altitud : (a, b) => b.altitud - a.altitud);
}
function renderCcGastro() {
  const el = $('#ccGastro'), cc = $('#ccSel').value;
  if (!cc || !gastro?.comunidades) { el.innerHTML = ''; return; }
  const nombre = CCAA[cc][0], key = Object.keys(gastro.comunidades).find(k => codeOf(k) === cc || norm(k).endsWith(norm(nombre)));
  const c = key && gastro.comunidades[key];
  const ids = (c?.picos || []).filter(id => gastro.picos[id]);
  if (!ids.length) { el.innerHTML = ''; return; }
  el.innerHTML = `<details class="ccg"><summary>Gastronomía en ${esc(nombre)}</summary>
    ${listaAutor('Recomendaciones de Agustín', c.recomendacionesAutor)}${listaAutor('Dónde dormir', c.alojamientos)}
    ${ids.map(id => `<h3 class="sec" style="margin-top:22px"><a href="#pico-${esc(id)}">${esc(byId[id]?.nombre || id)}</a></h3>${gastroHtml(id)}`).join('')}</details>`;
}
function renderCards() {
  renderCcGastro();
  const list = cumbresOrdenadas();
  $('#cards').innerHTML = list.map(d => `<a class="card${d.estado === 'pendiente' ? ' pend' : ''}" href="#pico-${esc(d.id)}">
    <span class="badge ${d.tipo === 'autonomico' ? 'acc' : ''} ${d.estado === 'pendiente' ? 'pend' : ''}">${d.estado === 'pendiente' ? 'Pendiente' : d.tipo === 'autonomico' ? 'Autonómico' : d.tipo === 'provincial' ? 'Provincial' : 'Emblemática'}</span>
    <div class="ill" data-ill="${esc(d.id)}"></div>
    <div class="nm">${esc(d.nombre)}</div><div class="al">${nf(d.altitud)} m</div>
    <div class="meta"><span>${esc(ccName(d))}</span><span>${d.primera ? d.primera.slice(0, 4) : ''}</span></div></a>`).join('') || '<p class="muted" style="padding:20px">Ninguna cumbre coincide.</p>';
  $$('#cards [data-ill]').forEach(el => illInto(el, byId[el.dataset.ill]));
}
$$('#cf .chip').forEach(c => c.onclick = () => { cFiltro = c.dataset.f; $$('#cf .chip').forEach(x => x.setAttribute('aria-pressed', x === c)); renderCards(); });
$('#ccSel').onchange = renderCards; $('#ordSel').onchange = renderCards;

// ---------- Ficha de pico ----------
const deArt = t => (/^(Península|Cordillera|Sierra|Isla) /.test(t) ? 'de la ' : /^(Picos|Montes|Pirineos)\b/.test(t) ? 'de los ' : /^(Sistema|Valle|Pirineo) /.test(t) ? 'del ' : 'de ') + t;
let provSet = null;
function isAdmin(t) {
  provSet ||= new Set(picos.flatMap(x => x.provincias || []).map(norm));
  const n = norm(t);
  return !!(codeOf(t) || aliasToCode[n.replace(/^(comunidadautonomade|comunidadde|regionde|principadode)/, '')] || provSet.has(n));
}
const ENT = [['emplazamiento', 'Emplazamiento'], ['geologia', 'Geología'], ['vegetacion', 'Vegetación'], ['poblaciones', 'Pueblos cercanos'], ['cultura', 'Interés cultural'], ['gastronomia', 'Gastronomía']];
const FACT = r => [['Fecha', r.fechaISO ? fechaCorta(r.fechaISO) : r.fecha], ['Desnivel +', r.desnivel != null && r.desnivel !== '' ? (isNaN(r.desnivel) ? r.desnivel : nf(r.desnivel) + ' m') : ''], ['Distancia', r.distanciaKm ? nf(r.distanciaKm) + ' km' : ''], ['Tiempo total', r.tiempo], ['Dificultad técnica', r.dificultad], ['Exigencia física', r.exigencia]]
  .filter(([, v]) => v).map(([l, v]) => `<div><b>${esc(v)}</b><span>${l}</span></div>`).join('');
function fotosDe(d) {
  const hd = (creditos[d.id]?.fotos || []).map(f => ({src: f.file, cap: 'Foto: ' + [f.autor, f.licencia, 'Wikimedia Commons'].filter(Boolean).join(' · '), url: f.url}));
  const pdf = (fotos[d.id] || []).map(f => ({src: /^img\//.test(f) ? f : `img/${f}`, cap: 'Foto del cuaderno'}));
  return [...hd, ...pdf];
}
// Gastronomía: texto de Agustín primero; restaurantes de ejemplo con valoraciones públicas debajo
const urlOk = u => /^https:\/\//i.test(u || '') ? u : null;
function gastroDe(id) {
  if (!gastro) return null;
  if (gastro.picos[id]) return {g: gastro.picos[id], via: null};
  const v = gastro.zonaCompartida?.[id];
  return v && gastro.picos[v] ? {g: gastro.picos[v], via: v} : null;
}
function restHtml(rs) {
  if (!rs?.length) return '';
  const fuentes = [...new Set(rs.map(r => r.valoracion?.fuente).filter(Boolean))];
  return `<h4 style="margin-top:28px">Restaurantes de ejemplo en la zona</h4><div class="rests">${rs.map(r => `<div class="rest"><b>${esc(r.nombre)}</b><span class="loc">${esc(r.localidad || '')}</span>${r.destaca ? `<p>${esc(r.destaca)}</p>` : ''}
    <div class="rl">${r.valoracion ? `<span class="val">${esc(nf(r.valoracion.nota))}${r.valoracion.nota <= 10 ? "/10" : ""} · ${esc(r.valoracion.fuente)}${r.valoracion.opiniones ? ` · ${nf(r.valoracion.opiniones)} opiniones` : ''}${/^\d{4}-\d{2}/.test(r.valoracion.consultado || '') ? ` · ${MESES[+r.valoracion.consultado.slice(5, 7) - 1]}. ${r.valoracion.consultado.slice(0, 4)}` : ''}</span>` : ''}${urlOk(r.web) ? `<a href="${esc(r.web)}" target="_blank" rel="noopener">Web</a>` : ''}${urlOk(r.mapa) ? `<a href="${esc(r.mapa)}" target="_blank" rel="noopener">Mapa</a>` : ''}${urlOk(r.fuente) ? `<a href="${esc(r.fuente)}" target="_blank" rel="noopener">Fuente</a>` : ''}</div></div>`).join('')}</div>
    <p class="credit">Son ejemplos con buenas valoraciones públicas${fuentes.length ? ` (${fuentes.map(esc).join(', ')})` : ''}, no recomendaciones del autor.</p>`;
}
function listaAutor(t, arr) { return arr?.length ? `<h4 style="margin-top:24px">${t}</h4><ul class="plain">${arr.map(x => `<li>${esc(typeof x === 'string' ? x : [x.nombre, x.localidad, x.nota].filter(Boolean).join(' · '))}</li>`).join('')}</ul>` : ''; }
function gastroHtml(id) {
  const r = gastroDe(id); if (!r) return '';
  const {g, via} = r;
  return `${via ? `<p class="eyebrow" style="margin:0 0 14px">Zona de ${esc(byId[via]?.nombre || via)}</p>` : ''}${g.zona ? `<p class="muted small" style="margin:0 0 10px">${esc(g.zona)}</p>` : ''}
    ${g.textoAutor ? `<blockquote>${paras(g.textoAutor)}</blockquote>` : ''}
    ${listaAutor('Recomendaciones de Agustín', g.recomendacionesAutor)}${listaAutor('Dónde dormir', g.alojamientos)}
    ${!g.recomendacionesAutor?.length ? '<p class="muted small">Próximamente: recomendaciones de Agustín.</p>' : ''}
    ${restHtml(g.restaurantes)}`;
}

let lbList = [], lbI = 0;
function openLb(list, i) { lbList = list; lbI = i; showLb(); $('#lightbox').hidden = false; $('#lbClose').focus(); }
function showLb() { const f = lbList[lbI]; $('#lbImg').src = f.src; $('#lbImg').alt = f.alt || ''; $('#lbCap').textContent = f.cap || ''; }
$('#lbClose').onclick = () => $('#lightbox').hidden = true;
$('#lbPrev').onclick = () => { lbI = (lbI - 1 + lbList.length) % lbList.length; showLb(); };
$('#lbNext').onclick = () => { lbI = (lbI + 1) % lbList.length; showLb(); };
addEventListener('keydown', e => {
  if ($('#lightbox').hidden) return;
  if (e.key === 'Escape') $('#lightbox').hidden = true;
  if (e.key === 'ArrowLeft') $('#lbPrev').click();
  if (e.key === 'ArrowRight') $('#lbNext').click();
});
function locator(d) {
  // Mapa de situación pequeño
  const p = d3.geoConicConformalSpain().fitSize([240, 200], ccaaGeo), g = d3.geoPath(p), xy = p([d.lon, d.lat]) || [0, 0];
  return `<svg class="loc" viewBox="0 0 240 200" aria-hidden="true">${ccaaGeo.features.map(f => `<path class="${d.ccs.includes(f.properties.cod_ccaa) ? 'on' : ''}" d="${g(f)}"/>`).join('')}<circle cx="${xy[0]}" cy="${xy[1]}" r="3.5"/><circle class="ring" cx="${xy[0]}" cy="${xy[1]}" r="9"/></svg>`;
}
function renderPico(id, sub) {
  const d = byId[id];
  const ordered = picos.slice().sort((a, b) => b.altitud - a.altitud), i = ordered.indexOf(d);
  const prev = ordered[(i - 1 + ordered.length) % ordered.length], next = ordered[(i + 1) % ordered.length];
  const ph = fotosDe(d), exs = excDePico(d.id), ent = d.entorno ? ENT.filter(([key]) => d.entorno[key] && !(key === 'gastronomia' && gastroDe(d.id))) : [];
  const near = picos.filter(x => x.id !== d.id && x.ccs.some(c => d.ccs.includes(c))).sort((a, b) => b.altitud - a.altitud);
  const tags = [
    `<span class="tag ${d.tipo === 'autonomico' ? 'acc' : ''}">${esc(TIPO[d.tipo] || 'Cumbre')}</span>`,
    d.estado === 'pendiente' ? '<span class="tag pend">Pendiente</span>' : '<span class="tag">Coronado</span>',
    ...(d.techoDe || []).map(t => isAdmin(t) ? `<span class="tag">Techo de ${esc(t)}</span>` : `<span class="tag soft">Cumbre más alta ${esc(deArt(t))}</span>`)
  ].join('');
  const gas = gastroDe(d.id);
  const tabs = [['resumen', 'Resumen'], ent.length && ['entorno', 'Entorno'], ['rutas', `Excursiones (${exs.length})`], gas && ['gastro', 'Gastronomía'], ['fotos', `Fotos (${ph.length})`]].filter(Boolean);
  const v = $('#v-pico');
  v.innerHTML = `<div class="wrap page" style="padding-top:0">
    <div class="crumbs"><a href="#cumbres">← Todas las cumbres</a><a href="#mapa" id="verMapa">Ver en el mapa</a></div>
    <div class="hero">
      <div class="stage"><svg class="topo" id="htopo" aria-hidden="true"></svg><div class="ill" id="hill"></div>${illInfo[d.id]?.descripcion ? `<div class="figcap">${esc(illInfo[d.id].descripcion)}</div>` : ''}</div>
      <div class="info">
        <div class="eyebrow">${esc(ccName(d))}${d.sistema ? ' · ' + esc(d.sistema) : ''}</div>
        <h2 class="name">${esc(d.nombre)}</h2>
        <div class="alt">${nf(d.altitud)} m</div>
        <div class="coord">${esc(coordTxt(d))}<br>${esc((d.provincias || []).join(' · '))}</div>
        <div class="tags">${tags}</div>
        ${locator(d)}
      </div>
    </div>
    <div class="ptabs" role="tablist">${tabs.map(([key, l], j) => `<button role="tab" data-t="${key}" aria-selected="${j === 0}">${l}</button>`).join('')}</div>
    <div class="pbody" id="pbody"></div>
    <div class="pnav"><a href="#pico-${esc(prev.id)}">← Más alta<b>${esc(prev.nombre)}</b></a><a href="#pico-${esc(next.id)}" style="text-align:right">Más baja →<b>${esc(next.nombre)}</b></a></div>
  </div>`;
  illInto($('#hill'), d);
  requestAnimationFrame(() => { const t = $('#htopo'); if (!t) return; const b = t.parentNode.getBoundingClientRect(); t.setAttribute('viewBox', `0 0 ${b.width} ${b.height}`); t.innerHTML = topoPaths(b.width, b.height, hash(d.id), 11); });
  $('#verMapa').onclick = e => { e.preventDefault(); location.hash = 'mapa'; setTimeout(() => selectPico(d.id, true), 60); };
  const body = {
    resumen: () => {
      const r0 = exs[0];
      const hd = (creditos[d.id]?.fotos || [])[0];
      return `${hd ? `<figure class="hdfig"><button data-i="0" aria-label="Ampliar foto"><img src="${esc(hd.file)}" alt="${esc(d.nombre)}" loading="lazy"></button><figcaption>Foto: ${esc(hd.autor || '')}${hd.licencia ? ' · ' + esc(hd.licencia) : ''}${urlOk(hd.url) ? ` · <a href="${esc(hd.url)}" target="_blank" rel="noopener">Wikimedia Commons</a>` : ''}</figcaption></figure>` : ''}
        ${d.comentarioAutor ? `<blockquote>${paras(d.comentarioAutor)}</blockquote>` : ''}
        ${r0 ? `<div class="facts">${FACT(r0)}</div>` : ''}
        <div class="cols"><div class="block">${d.resumen ? paras(d.resumen) : d.entorno?.emplazamiento ? paras(d.entorno.emplazamiento) : d.estado === 'pendiente' ? '<p>Todavía pendiente de ascensión. Aquí aparecerá la excursión en cuanto se corone.</p>' : ''}</div>
        <div class="block">${exs.length ? `<h4>Excursiones</h4>${exs.map(e => `<p><a href="#exc-${esc(e.id)}">${esc(exTitulo(e))}</a><br><span class="muted small">${esc([e.fechaISO ? fechaCorta(e.fechaISO) : e.fecha, e.desnivel ? nf(e.desnivel) + ' m+' : '', e.tiempo].filter(Boolean).join(' · '))}</span></p>`).join('')}` : ''}
        ${near.length ? `<h4 style="margin-top:22px">Más cumbres en ${esc(ccName(d))}</h4><div class="rel">${near.map(x => `<a href="#pico-${esc(x.id)}">${esc(x.nombre)} · ${nf(x.altitud)} m</a>`).join('')}</div>` : ''}</div></div>`;
    },
    gastro: () => `<div class="gastro">${gastroHtml(d.id)}</div>`,
    entorno: () => `<div class="cols">${ent.map(([key, l]) => `<div class="block"><h4>${l}</h4>${paras(d.entorno[key])}</div>`).join('')}</div>`,
    rutas: () => exs.length ? exs.map(e => `<div class="ruta"><h4><a href="#exc-${esc(e.id)}" style="text-decoration:none">${esc(exTitulo(e))} →</a></h4>
        <div><div class="facts">${FACT(e)}</div>${e.nota ? `<p class="nota">${esc(e.nota)}</p>` : ''}${e.acceso ? `<details class="more"><summary>Acceso al punto de inicio</summary>${paras(e.acceso)}</details>` : ''}
        ${e.descripcion ? `<details class="more"><summary>Descripción de la ruta</summary>${paras(e.descripcion)}</details>` : ''}</div>
        <div>${e.perfil && e.perfil.length > 1 ? `<svg class="prof" data-e="${esc(e.id)}" role="img" aria-label="Perfil de altitud"></svg>` : ''}<a class="btn ghost" href="#exc-${esc(e.id)}">Ver recorrido</a></div></div>`).join('')
      : '<p class="muted">Sin excursiones registradas todavía.</p>',
    fotos: () => ph.length ? `<div class="photos">${ph.map((f, j) => `<button data-i="${j}" aria-label="Ampliar foto ${j + 1}"><img src="${esc(f.src)}" alt="Foto de ${esc(d.nombre)}" loading="lazy"></button>`).join('')}</div>
      ${ph.some(f => f.url) ? `<p class="credit">Fotos de terceros: ${ph.filter(f => f.url).map(f => `<a href="${esc(f.url)}">${esc((f.cap || 'fuente').replace(/^Foto: /, ''))}</a>`).join(' · ')}</p>` : ''}` : '<p class="muted">Sin fotos todavía.</p>'
  };
  const show = key => {
    $$('#v-pico .ptabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.t === key));
    $('#pbody').innerHTML = body[key]();
    $$('#pbody .prof').forEach(s => drawProfile(s, exById[s.dataset.e].perfil));
    $$('#pbody .photos button, #pbody .hdfig button').forEach(b => b.onclick = () => openLb(ph.map(f => ({...f, alt: `Foto de ${d.nombre}`})), +b.dataset.i));
  };
  $$('#v-pico .ptabs button').forEach(b => b.onclick = () => show(b.dataset.t));
  show(tabs.some(t => t[0] === sub) ? sub : 'resumen');
}

// Perfil de altitud: puntos {km, alt, punto}; completa los PK que faltan interpolando
function cleanPerfil(pts) {
  const all = (pts || []).map(q => ({...q, km: q.km == null || q.km === '' ? null : +q.km, alt: q.alt == null || q.alt === '' ? null : +q.alt}));
  all.forEach((q, i) => {
    if (q.km != null) return;
    let a = i - 1; while (a >= 0 && all[a].km == null) a--;
    let b = i + 1; while (b < all.length && all[b].km == null) b++;
    if (a >= 0 && b < all.length) q.km = all[a].km + (all[b].km - all[a].km) * (i - a) / (b - a);
    else if (a < 0 && b < all.length) q.km = 0;
  });
  return all.filter(q => q.km != null && q.alt != null && !isNaN(q.km) && !isNaN(q.alt)).sort((a, b) => a.km - b.km);
}
function drawProfile(el, pts, opts = {}) {
  const p = opts.raw ? pts : cleanPerfil(pts);
  if (p.length < 2) { el.remove(); return; }
  const w = el.clientWidth || 500, h = el.clientHeight || 180, m = {l: 44, r: 16, t: 26, b: 24};
  el.setAttribute('viewBox', `0 0 ${w} ${h}`);
  const x = d3.scaleLinear().domain(d3.extent(p, q => q.km)).range([m.l, w - m.r]);
  const lo = d3.min(p, q => q.alt), hi = d3.max(p, q => q.alt);
  const y = d3.scaleLinear().domain([Math.floor((lo - 60) / 100) * 100, Math.ceil((hi + 40) / 100) * 100]).range([h - m.b, m.t]);
  const line = d3.line().x(q => x(q.km)).y(q => y(q.alt)).curve(opts.raw ? d3.curveLinear : d3.curveMonotoneX);
  const top = p.reduce((a, b) => b.alt > a.alt ? b : a);
  el.innerHTML = `${y.ticks(3).map(v => `<line class="grid" x1="${m.l}" x2="${w - m.r}" y1="${y(v)}" y2="${y(v)}"/><text x="${m.l - 8}" y="${y(v) + 4}" text-anchor="end">${nf(v)}</text>`).join('')}
    <line class="base" x1="${m.l}" x2="${w - m.r}" y1="${h - m.b}" y2="${h - m.b}"/><path class="ln" d="${line(p)}"/>
    ${(opts.raw ? [top] : p).map(q => `<circle class="${q === top ? 'top' : 'pt'}" cx="${x(q.km)}" cy="${y(q.alt)}" r="${q === top ? 4.5 : 3}"/>`).join('')}
    <text class="lb" x="${Math.max(m.l + 60, Math.min(x(top.km), w - 80))}" y="${y(top.alt) - 10}" text-anchor="middle">${esc(top.punto || '')} ${nf(Math.round(top.alt))} m</text>
    <text x="${m.l}" y="${h - 6}">km ${nf(+p[0].km.toFixed(1))}${p[0].punto ? ' · ' + esc(p[0].punto) : ''}</text>
    <text x="${w - m.r}" y="${h - 6}" text-anchor="end">km ${nf(+p[p.length - 1].km.toFixed(1))}</text>`;
}

// ---------- Excursiones ----------
let eFiltro = 'todas', eQuery = '';
const exTitulo = e => /^ascensi[oó]n\.?$/i.test((e.titulo || '').trim()) && byId[e.picos?.[0]] ? `Ascensión a ${byId[e.picos[0]].nombre}` : e.titulo;
const exYear = e => e.fechaISO ? e.fechaISO.slice(0, 4) : 'Sin fecha';
const altaEx = e => /alta/i.test(e.exigencia || '');
function spark(perfil) {
  const p = cleanPerfil(perfil); if (p.length < 2) return '<svg aria-hidden="true"></svg>';
  const x = d3.scaleLinear().domain(d3.extent(p, q => q.km)).range([2, 118]), y = d3.scaleLinear().domain(d3.extent(p, q => q.alt)).range([32, 4]);
  return `<svg viewBox="0 0 120 34" aria-hidden="true"><path d="${d3.line().x(q => x(q.km)).y(q => y(q.alt))(p)}"/></svg>`;
}
function renderExList() {
  const list = excursiones.filter(e => (eFiltro === 'todas' || (eFiltro === 'alta' && altaEx(e)) || (eFiltro === 'esqui' && e.tipo === 'esqui') || (eFiltro === 'track' && e.track))
    && (!eQuery || norm([e.titulo, ...(e.picos || []).map(id => byId[id]?.nombre)].join(' ')).includes(norm(eQuery))));
  const dated = excursiones.filter(e => e.fechaISO);
  const des = d3.sum(excursiones, e => +e.desnivel || 0);
  $('#exStats').innerHTML = `<div><b>${excursiones.length}</b><span>Excursiones</span></div><div><b>${nf(des)} m</b><span>Desnivel acumulado</span></div>
    <div><b>${dated.length ? dated.map(e => e.fechaISO).sort()[0].slice(0, 4) : '—'}</b><span>La primera</span></div><div><b>${excursiones.filter(e => e.track).length}</b><span>Con recorrido en mapa</span></div>`;
  const groups = d3.groups(list, exYear).sort((a, b) => a[0] === 'Sin fecha' ? 1 : b[0] === 'Sin fecha' ? -1 : b[0].localeCompare(a[0]));
  $('#exList').innerHTML = groups.map(([y, es]) => `<div class="year"><div class="y">${esc(y)}<span>${es.length} ${es.length === 1 ? 'salida' : 'salidas'}</span></div><div>${
    es.sort((a, b) => (b.fechaISO || '').localeCompare(a.fechaISO || '')).map(e => `<a class="exrow" href="#exc-${esc(e.id)}">
      <span class="d">${esc(e.fechaISO ? fechaCorta(e.fechaISO).replace(/ \d{4}$/, '') : '')}</span>
      <span><span class="t">${esc(exTitulo(e))}</span><br><span class="p">${(e.picos || []).map(id => esc(byId[id]?.nombre || id)).join(' · ')}${e.tipo === 'esqui' ? ' · esquí' : ''}${e.track ? ' · recorrido' : ''}</span></span>
      <span class="n">${esc([e.desnivel ? nf(e.desnivel) + ' m+' : '', e.tiempo].filter(Boolean).join(' · '))}</span>
      ${spark(e.perfil)}</a>`).join('')}</div></div>`).join('') || '<p class="muted">Ninguna excursión coincide.</p>';
}
$$('#ef .chip').forEach(c => c.onclick = () => { eFiltro = c.dataset.f; $$('#ef .chip').forEach(x => x.setAttribute('aria-pressed', x === c)); renderExList(); });
$('#eq').addEventListener('input', e => { eQuery = e.target.value.trim(); renderExList(); });

function renderExc(id) {
  const e = exById[id], ps = (e.picos || []).map(x => byId[x]).filter(Boolean), d = ps[0];
  const ph = [...(e.fotos || []).map(f => ({src: f, cap: e.titulo})), ...(d ? fotosDe(d) : [])];
  const v = $('#v-exc');
  v.innerHTML = `<div class="wrap page" style="padding-top:0">
    <div class="crumbs"><a href="#excursiones">← Todas las excursiones</a>${d ? `<a href="#pico-${esc(d.id)}">Ficha de ${esc(d.nombre)} →</a>` : ''}</div>
    <div class="phead" style="border-bottom:0;padding-bottom:10px"><div><div class="eyebrow">${esc(e.fechaISO ? fechaCorta(e.fechaISO) : e.fecha || '')}${e.tipo === 'esqui' ? ' · Esquí de montaña' : ''}</div><h2 style="margin-top:8px">${esc(exTitulo(e))}</h2></div>
    <div class="tags" style="justify-content:flex-end">${ps.map(p => `<a class="tag${p.tipo === 'autonomico' ? ' acc' : ''}" style="text-decoration:none" href="#pico-${esc(p.id)}">${esc(p.nombre)} · ${nf(p.altitud)} m</a>`).join('')}</div></div>
    <div class="facts">${FACT(e)}</div>
    <div class="trackmap" id="tmap"><svg id="tsvg" role="img" aria-label="Mapa del recorrido"></svg><div class="north"><svg viewBox="0 0 16 26"><path d="M8 1 14 22 8 17 2 22Z" fill="none" stroke="currentColor"/></svg>N</div><div class="note" id="tnote"></div></div>
    <svg class="prof" id="tprof" style="height:200px;margin-top:18px" role="img" aria-label="Perfil de altitud de la excursión"></svg>
    <div class="cols" style="margin-top:34px"><div class="block">${e.descripcion ? `<h4>La ruta</h4>${paras(e.descripcion)}` : ''}${e.nota ? `<p class="nota">${esc(e.nota)}</p>` : ''}</div>
    <div class="block">${e.acceso ? `<h4>Acceso al punto de inicio</h4>${paras(e.acceso)}` : ''}${(e.companeros || []).length ? `<h4 style="margin-top:20px">Compañeros</h4><p>${e.companeros.map(esc).join(', ')}</p>` : ''}</div></div>
    ${ph.length ? `<h3 class="sec">Fotos</h3><div class="photos">${ph.slice(0, 8).map((f, j) => `<button data-i="${j}" aria-label="Ampliar foto ${j + 1}"><img src="${esc(f.src)}" alt="Foto de la excursión" loading="lazy"></button>`).join('')}</div>` : ''}
  </div>`;
  $$('#v-exc .photos button').forEach(b => b.onclick = () => openLb(ph, +b.dataset.i));
  drawTrack(e, ps);
}
async function drawTrack(e, ps) {
  const box = $('#tmap').getBoundingClientRect(), w = box.width, s = $('#tsvg'); let h = box.height;
  s.setAttribute('viewBox', `0 0 ${w} ${h}`);
  let gj = null, rel = null;
  if (e.track) [gj, rel] = await Promise.all([opt(e.track), opt(e.relieve || e.track.replace(/\.geojson$/, '-relieve.geojson'))]);
  if (!s.isConnected) return;
  const line = gj?.features?.find(f => /LineString/.test(f.geometry?.type));
  const hitos = (gj?.features || []).filter(f => f.geometry?.type === 'Point');
  const pr = $('#tprof');
  if (!line) {
    // Sin recorrido todavía: situación de la cumbre sobre curvas de nivel y el perfil del cuaderno
    s.innerHTML = `<g class="rel">${topoPaths(w, h, hash(e.id), 18)}</g>` + ps.map(p => `<g class="hito cima" transform="translate(${w / 2},${h / 2})"><circle r="6"/><text x="12" y="4">${esc(p.nombre)} · ${nf(p.altitud)} m</text></g>`).join('');
    $('#tmap').classList.add('empty'); $('#tnote').textContent = 'Recorrido pendiente de cargar';
    if (e.perfil?.length > 1) drawProfile(pr, e.perfil); else pr.remove();
    return;
  }
  // Encuadre: el recorrido con margen, o la caja del relieve
  const bb = rel?.properties?.bbox;
  const frame = bb ? {type: 'Feature', geometry: {type: 'Polygon', coordinates: [[[bb[0], bb[1]], [bb[0], bb[3]], [bb[2], bb[3]], [bb[2], bb[1]], [bb[0], bb[1]]]]}} : {type: 'FeatureCollection', features: [line, ...hitos]};
  if (bb) {
    // Ajusta la altura del mapa a la forma de la zona con relieve
    const t = d3.geoMercator().fitWidth(w - 40, frame), [[, y0], [, y1]] = d3.geoPath(t).bounds(frame);
    h = Math.round(Math.max(320, Math.min(innerHeight * .78, y1 - y0 + 40)));
    $('#tmap').style.height = h + 'px'; s.setAttribute('viewBox', `0 0 ${w} ${h}`);
  }
  const pj = d3.geoMercator().fitExtent([[20, 20], [w - 20, h - 20]], frame);
  const lp = d3.geoMercator().fitExtent([[60, 50], [w - 60, h - 50]], {type: 'FeatureCollection', features: [line, ...hitos]});
  const use = bb && lp.scale() < pj.scale() * 1.05 ? pj : lp; // si el relieve se queda corto, prima ver el recorrido entero
  const gp = d3.geoPath(use);
  let relSvg;
  if (rel?.features?.length) {
    relSvg = rel.features.map(f => `<path class="${f.properties?.maestra ? 'idx' : ''}" d="${gp(f)}"/>`).join('')
      + rel.features.filter(f => f.properties?.maestra).map(f => { const c = f.geometry.coordinates.flat ? (f.geometry.type === 'MultiLineString' ? f.geometry.coordinates.reduce((a, b) => b.length > a.length ? b : a, []) : f.geometry.coordinates) : []; const m = c[Math.floor(c.length / 2)]; if (!m) return ''; const [x, y] = use(m); return x > 30 && x < w - 30 && y > 20 && y < h - 20 ? `<text class="cl" x="${x}" y="${y}">${nf(f.properties.ele)}</text>` : ''; }).join('');
  } else relSvg = topoPaths(w, h, hash(e.id), 18);
  const q = e.trackCalidad === 'gps' ? 'Track GPS del Garmin' : e.trackCalidad === 'esquematico' ? 'Recorrido esquemático, reconstruido a partir del texto' : 'Recorrido aproximado, reconstruido a partir del texto';
  s.innerHTML = `<defs><clipPath id="tclip"><rect width="${w}" height="${h}"/></clipPath></defs><g clip-path="url(#tclip)"><g class="rel deco">${topoPaths(w, h, hash(e.id), 14)}</g>${bb ? (() => { const [x0, y0] = use([bb[0], bb[3]]), [x1, y1] = use([bb[2], bb[1]]); return `<rect class="relbox" x="${x0}" y="${y0}" width="${x1 - x0}" height="${y1 - y0}"/>`; })() : ''}<g class="rel">${relSvg}</g><path class="trk${e.tipo === 'esqui' ? ' esq' : ''}" d="${gp(line)}"/>` +
    hitos.map(f => { const [x, y] = use(f.geometry.coordinates); const t = f.properties?.tipo || ''; const left = x > w - 160; return `<g class="hito ${esc(t)}" transform="translate(${x},${y})"><circle r="${t === 'cima' ? 6 : 4.5}"/><text x="${left ? -10 : 10}" y="4" text-anchor="${left ? 'end' : 'start'}">${esc(f.properties?.nombre || '')}${f.properties?.ele && t === 'cima' ? ' · ' + nf(f.properties.ele) + ' m' : ''}</text></g>`; }).join('') + '</g>';
  $('#tnote').textContent = q + (rel?.properties?.equidistancia ? ` · curvas cada ${rel.properties.equidistancia} m` : '');
  if (e.gpx) $('#tmap').insertAdjacentHTML('afterend', `<p class="small muted" style="margin:10px 0 0">${e.idaYVuelta ? 'En el mapa se dibuja la ida; distancia y desnivel incluyen la vuelta. ' : ''}<a href="${esc(e.gpx)}" download>Descargar GPX</a></p>`);
  // Perfil: el que trae el recorrido, o calculado de sus cotas, o el del cuaderno
  const gpf = gj.properties?.perfil;
  const coords = line.geometry.type === 'MultiLineString' ? line.geometry.coordinates.flat() : line.geometry.coordinates;
  if (gpf?.km?.length > 1) drawProfile(pr, gpf.km.map((k, i) => ({km: k, alt: gpf.ele[i]})).filter(p => p.alt != null), {raw: true});
  else if (coords.length > 1 && coords.every(c => c.length > 2 && c[2] != null)) {
    let dist = 0; const pts = coords.map((c, i) => { if (i) dist += d3.geoDistance(coords[i - 1], c) * 6371; return {km: dist, alt: c[2]}; });
    const stepN = Math.max(1, Math.floor(pts.length / 400));
    drawProfile(pr, pts.filter((_, i) => i % stepN === 0 || i === pts.length - 1), {raw: true});
  } else if (e.perfil?.length > 1) drawProfile(pr, e.perfil); else pr.remove();
}

// ---------- Alturas comparadas (lámina) ----------
let aFiltro = 'autonomico';
$$('#af .chip').forEach(c => c.onclick = () => { aFiltro = c.dataset.f; $$('#af .chip').forEach(x => x.setAttribute('aria-pressed', x === c)); renderSky(); });
// Forma de cada cumbre para la lámina: trazos de la ilustración propia (silueta y crestas) y su contorno superior para tapar las de detrás
const formaCache = new Map();
const nums = d => (d.match(/-?\d+(\.\d+)?/g) || []).map(Number);
function polysDe(d) {
  // Solo comandos M/L con coordenadas absolutas, que es lo que traen las ilustraciones
  return d.split(/(?=M)/).map(seg => { const n = nums(seg), out = []; for (let i = 0; i + 1 < n.length; i += 2) out.push([n[i], n[i + 1]]); return out; }).filter(x => x.length > 1);
}
function envolvente(polys) {
  const step = 4, bins = new Array(600 / step + 1).fill(null);
  for (const pl of polys) for (let i = 1; i < pl.length; i++) {
    const [x0, y0] = pl[i - 1], [x1, y1] = pl[i];
    const a = Math.ceil(Math.min(x0, x1) / step), b = Math.floor(Math.max(x0, x1) / step);
    for (let k = Math.max(0, a); k <= Math.min(bins.length - 1, b); k++) { const x = k * step, t = x1 === x0 ? 0 : (x - x0) / (x1 - x0), y = y0 + t * (y1 - y0); if (bins[k] == null || y < bins[k]) bins[k] = y; }
  }
  // Rellena huecos interpolando; los extremos bajan al suelo
  const known = bins.map((y, k) => y == null ? null : k).filter(k => k != null);
  if (!known.length) return null;
  return bins.map((y, k) => {
    if (y != null) return [k * step, y];
    const l = known.filter(j => j < k).pop(), r = known.find(j => j > k);
    if (l == null) return [k * step, 300 - (300 - bins[r]) * (k / r)];
    if (r == null) return [k * step, bins[l] + (300 - bins[l]) * ((k - l) / (bins.length - 1 - l))];
    return [k * step, bins[l] + (bins[r] - bins[l]) * (k - l) / (r - l)];
  });
}
async function formaDe(d) {
  if (formaCache.has(d.id)) return formaCache.get(d.id);
  let polys = [], trazo = '', propia = false;
  const t = await loadIll(d.id);
  if (t) {
    const doc = new DOMParser().parseFromString(t, 'image/svg+xml');
    const sil = [...doc.querySelectorAll('.silueta path')].map(p => p.getAttribute('d') || '');
    const cre = [...doc.querySelectorAll('.crestas path')].map(p => p.getAttribute('d') || '');
    polys = sil.flatMap(polysDe);
    if (polys.length) { propia = true; trazo = cre.join(' '); }
  }
  if (!propia) { const {pts} = ridgePts(d, 600, 300); polys = [pts]; }
  const env = envolvente(polys) || [[0, 300], [600, 300]];
  const top = env.reduce((a, b) => b[1] < a[1] ? b : a);
  const f = {crestas: trazo, env, topX: top[0], topY: top[1], propia};
  formaCache.set(d.id, f);
  return f;
}
let skyTok = 0;
async function renderSky() {
  const el = $('#sky'); if (!picos.length || $('#v-alturas').hidden) return;
  const tok = ++skyTok;
  const list = picos.filter(d => d.tipo === aFiltro).sort((a, b) => b.altitud - a.altitud);
  const formas = await Promise.all(list.map(formaDe));
  if (tok !== skyTok) return;
  const pl = $('.plate'), cs = getComputedStyle(pl), W = Math.max(280, (pl.clientWidth || 948) - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight));
  el.style.width = '100%';
  const maxA = 3800, n = list.length;
  const env = f => `M0 300L${f.env.map(p => p.join(' ')).join('L')}L600 300Z`;
  const pieza = (f, x0, base, sx, sy, d) => {
    // Perfil superior real (de la ilustración) como línea; las crestas interiores, recortadas por dentro y suaves; bordes desvanecidos
    const id = 'k-' + d.id.replace(/[^a-z0-9-]/gi, '');
    const ln = 'M' + f.env.filter(p => p[1] < 299).map(p => p.map(v => +v.toFixed(1)).join(' ')).join('L');
    return `<g class="m${d.estado === 'pendiente' ? ' pend' : ''}" data-id="${esc(d.id)}" tabindex="0" role="link" aria-label="${esc(d.nombre)}, ${nf(d.altitud)} metros"><title>${esc(d.nombre)} · ${nf(d.altitud)} m</title>
      <g transform="translate(${x0} ${base}) scale(${sx} ${sy}) translate(0 -300)" mask="url(#fade)"><clipPath id="${id}"><path d="${env(f)}"/></clipPath>
      <path class="fill" d="${env(f)}"/>${f.crestas ? `<g clip-path="url(#${id})"><path class="c" d="${f.crestas}"/></g>` : ''}<path class="s" d="${ln}"/></g></g>`;
  };
  const defs = `<defs><linearGradient id="fadeG" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".16" stop-color="#fff"/><stop offset=".84" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="fade" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#fadeG)"/></mask></defs>`;
  let out = '';
  const cols = W >= 980 ? 3 : W >= 620 ? 2 : 1;
  if (cols > 1) {
    // Láminas pequeñas, todas a la misma escala: la línea de puntos es 3.800 m en cada una
    const gap = 28, cw = (W - gap * (cols - 1)) / cols, maxH = 150, cellH = maxH + 78, rows = Math.ceil(n / cols), H = rows * cellH;
    el.setAttribute('viewBox', `0 0 ${W} ${H}`);
    out += list.map((d, i) => {
      const f = formas[i], c = i % cols, r = Math.floor(i / cols), x = c * (cw + gap), base = r * cellH + maxH + 14;
      const hgt = maxH * d.altitud / maxA, sy = hgt / (300 - f.topY), sx = Math.min(sy * 1.5, cw / 600), x0 = x + (cw - 600 * sx) / 2;
      const ty = base - hgt, tx = x0 + f.topX * sx;
      return `<line class="axis" x1="${x}" x2="${x + cw}" y1="${base - maxH * 3000 / maxA}" y2="${base - maxH * 3000 / maxA}"/><line class="axis" x1="${x}" x2="${x + cw}" y1="${base - maxH * 2000 / maxA}" y2="${base - maxH * 2000 / maxA}"/><line class="axis" x1="${x}" x2="${x + cw}" y1="${base - maxH * 1000 / maxA}" y2="${base - maxH * 1000 / maxA}"/>
        ${pieza(f, x0, base, sx, sy, d)}<circle class="ldt" cx="${tx}" cy="${ty}" r="2.5"/><line class="ground" x1="${x}" x2="${x + cw}" y1="${base}" y2="${base}"/>
        <g class="m lab" data-id="${esc(d.id)}"><text class="lbl" x="${x}" y="${base + 24}">${esc(d.nombre.replace(/\s*\(.*\)/, ''))}</text><text class="lal" x="${x + cw}" y="${base + 24}" text-anchor="end">${nf(d.altitud)} m</text></g>`;
    }).join('');
    if (cols) out += '';
  } else {
    // Móvil: una fila por cumbre, todas sobre la misma escala de altura
    const rowH = 92, labW = 122, H = n * rowH + 30, maxH = rowH - 14;
    el.setAttribute('viewBox', `0 0 ${W} ${H}`);
    out += list.map((d, i) => {
      const f = formas[i], base = 10 + (i + 1) * rowH, hgt = maxH * d.altitud / maxA, sy = hgt / (300 - f.topY);
      const sx = Math.min(sy * 1.1, (W - labW - 8) / 600), x0 = labW + (W - labW - 600 * sx) / 2;
      const nm = d.nombre.replace(/\s*\(.*\)/, '');
      return `${[1000, 2000, 3000].map(v => `<line class="axis" x1="${labW}" x2="${W}" y1="${base - maxH * v / maxA}" y2="${base - maxH * v / maxA}"/>`).join('')}${pieza(f, x0, base, sx, sy, d)}<line class="ground" x1="0" x2="${W}" y1="${base}" y2="${base}"/>
        <g class="m lab" data-id="${esc(d.id)}"><text class="lbl" x="0" y="${base - 30}">${esc(nm.length > 15 ? nm.slice(0, 14) + '…' : nm)}</text><text class="lal" x="0" y="${base - 12}">${nf(d.altitud)} m</text></g>`;
    }).join('');
  }
  el.innerHTML = defs + out;
  el.querySelectorAll('.m').forEach(g => { g.onclick = () => go('#pico-' + g.dataset.id); g.onkeydown = ev => { if (ev.key === 'Enter') go('#pico-' + g.dataset.id); }; });
}

// ---------- El reto ----------
function renderYears() {
  const hechos = picos.filter(d => d.primera);
  const ys = d3.groups(hechos, d => d.primera.slice(0, 4)).sort((a, b) => a[0].localeCompare(b[0]));
  const sinFecha = picos.filter(d => d.estado === 'hecho' && !d.primera);
  $('#years').innerHTML = ys.map(([y, ds]) => `<div class="ybar"><span class="y">${esc(y)}</span><span class="tr">${ds.sort((a, b) => a.primera.localeCompare(b.primera)).map(d => `<a href="#pico-${esc(d.id)}" title="${esc(d.nombre)} · ${esc(fechaCorta(d.primera))}">${glyphSvg(d)}</a>`).join('')}</span><span class="c">${ds.length}</span></div>`).join('')
    + (sinFecha.length ? `<div class="ybar"><span class="y">Sin fecha</span><span class="tr">${sinFecha.map(d => `<a href="#pico-${esc(d.id)}" title="${esc(d.nombre)}">${glyphSvg(d)}</a>`).join('')}</span><span class="c">${sinFecha.length}</span></div>` : '');
}
function renderTable() {
  const rows = picos.filter(d => d.tipo === 'autonomico' || d.tipo === 'provincial')
    .sort((a, b) => ccName(a).localeCompare(ccName(b), 'es') || (a.tipo === 'autonomico' ? -1 : 1) - (b.tipo === 'autonomico' ? -1 : 1) || b.altitud - a.altitud);
  $('#tabla').innerHTML = `<table class="stack"><thead><tr><th>Estado</th><th>Comunidad</th><th>Provincia</th><th>Sistema montañoso</th><th>Cumbre</th><th style="text-align:right">Altitud</th></tr></thead><tbody>${
    rows.map(d => `<tr class="cl" data-id="${esc(d.id)}"><td>${d.estado === 'hecho' ? '<span class="ok">✓</span> Coronado' : 'Pendiente'}</td><td>${esc(ccName(d))}</td><td>${esc((d.provincias || []).join(', '))}</td><td>${esc(d.sistema)}</td><td><b style="font-weight:500">${esc(d.nombre)}</b></td><td class="num">${nf(d.altitud)} m</td></tr>`).join('')}</tbody></table>`;
  $$('#tabla tr[data-id]').forEach(r => r.onclick = () => go('#pico-' + r.dataset.id));
}
addEventListener('claude:export', e => e.detail.setRows('#tabla', picos.map(d => ({Cumbre: d.nombre, Altitud: d.altitud, Comunidad: ccName(d), Provincias: (d.provincias || []).join(', '), Tipo: TIPO[d.tipo] || '', Estado: d.estado}))));
}

// ---------- Modo claro / oscuro ----------
{
  const btn = document.querySelector('#theme'), mq = matchMedia('(prefers-color-scheme: dark)');
  const actual = () => document.documentElement.dataset.theme || (mq.matches ? 'dark' : 'light');
  const label = () => btn.setAttribute('aria-label', actual() === 'dark' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro');
  btn.onclick = () => {
    const t = actual() === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = t;
    try { localStorage.setItem('techos-tema', t); } catch (e) {}
    label();
  };
  mq.addEventListener('change', label); label();
}
