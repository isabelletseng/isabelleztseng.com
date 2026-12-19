import re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
src = open(os.path.join(HERE, 'src', 'Main.dc.html'), encoding='utf-8').read()
lines = src.split('\n')
helmet = src[src.index('<helmet>') + 8: src.index('</helmet>')]
body_tpl = src[src.index('</helmet>') + 9: src.index('</x-dc>')]
script = src[src.index('class Component extends DCLogic'): src.rindex('</script>')]

# local asset paths
EXT = {}
for ln in open(os.path.join(HERE, 'asset-types.txt')):
    i, s, e = ln.split()
    EXT[i] = '.' + e
body_tpl = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: 'assets/' + m.group(1) + EXT[m.group(1)], body_tpl)
script = script.replace("const b = (id) => '/_blob/' + id;", "const b = (id) => 'assets/' + id + (window.__EXT[id] || '');")
script = re.sub(r"'/_blob/([0-9a-f]{32})'", lambda m: "'assets/" + m.group(1) + EXT[m.group(1)] + "'", script)
script = re.sub(r'"/_blob/([0-9a-f]{32})"', lambda m: '"assets/' + m.group(1) + EXT[m.group(1)] + '"', script)
assert '/_blob/' not in body_tpl and '/_blob/' not in script.replace("'/_blob/' + id", ''), 'blob left'

import os
SPLIT = {}
CH = 3_500_000
for f in sorted(os.listdir('assets')):
    p = 'assets/' + f
    if '.part' in f:
        if f.endswith('.part1'):
            base = f.split('.')[0]; SPLIT[base] = len([g for g in os.listdir('assets') if g.startswith(base) and '.part' in g])
        continue
    if os.path.getsize(p) <= 3_700_000: continue
    data = open(p, 'rb').read(); n = (len(data) + CH - 1) // CH
    for i in range(n): open(f'{p}.part{i+1}', 'wb').write(data[i*CH:(i+1)*CH])
    os.remove(p); SPLIT[f.split('.')[0]] = n
print('split', SPLIT)
runtime = r'''
(function(){
window.__EXT = %EXT%;
window.__SPLIT = %SPLIT%;
class DCLogic { constructor(){ this.state = {}; } setState(p){ Object.assign(this.state, p || {}); schedule(); } }
window.DCLogic = DCLogic;
%SCRIPT%
const comp = new Component();
const tpl = document.getElementById('tpl');
const root = document.getElementById('root');
const HOLE = /\{\{\s*([\w$.]+)\s*\}\}/g, ONLY = /^\s*\{\{\s*([\w$.]+)\s*\}\}\s*$/;
function look(path, scope){ let v = scope; for (const k of path.split('.')) { if (v == null) return ''; v = v[k]; } return v; }
function interp(str, scope){ return str.replace(HOLE, (m, p) => { const v = look(p, scope); return v == null ? '' : String(v); }); }

const NL = [
 ['International Contemporary Ensemble','https://www.iceorg.org'],
 ['Boston University Tanglewood Institute','https://www.bu.edu/cfa/tanglewood/'],
 ['BUTI Young Artists Orchestra','https://www.bu.edu/cfa/tanglewood/'],
 ['American Composers Orchestra','https://www.americancomposers.org'],
 ['Ensemble for These Times','https://www.e4tt.org'],
 ['Mannes School of Music','https://www.newschool.edu/mannes/'],
 ['All-National Symphony Orchestra','https://nafme.org'],
 ['Honor Orchestra of America','https://www.musicforall.org'],
 ['Princeton University Orchestra','https://orchestra.princeton.edu'],
 ['Princeton Opera Company','https://opera.princeton.edu'],
 ['Luna Composition Lab','https://lunacompositionlab.org'],
 ['Patricia Kopatchinskaja','https://www.patriciakopatchinskaja.com'],
 ['Federal Reserve Bank of Dallas','https://www.dallasfed.org'],
 ['Federal Reserve Bank of New York','https://www.newyorkfed.org'],
 ['Kronos Quartet','https://kronosquartet.org'],
 ['Imani Winds','https://www.imaniwinds.com'],
 ['Sō Percussion','https://www.sopercussion.com'],
 ['Clara Warnaar','https://www.interlochen.org/person/clara-warnaar'],
 ['Whitney George','https://www.whitneygeorge.com'],
 ['Veronika Krausas','https://veronikakrausas.com'],
 ['Thomas Weaver','https://www.thomaseweaver.com'],
 ['Seunghee Lee','https://www.seungheeclarinet.com'],
 ['Edwin Hillier','https://rcm.ac.uk/composition/professors/details?id=94929'],
 ['Steven Mackey','https://www.stevenmackey.com'],
 
 ['Reena Esmail','https://www.reenaesmail.com'],
 ['Missy Mazzoli','https://www.missymazzoli.com'],
 ['Ellen Reid','https://ellenreidmusic.com'],
 ['Michael Plante','https://www.dallasfed.org/research/economists/plante'],
 ['M. Plante','https://www.dallasfed.org/research/economists/plante'],
 ['Kunal Patel','https://www.dallasfed.org/research/economists/patel'],
 ['K. Patel','https://www.dallasfed.org/research/economists/patel'],
 ['Atif Mian','https://atif.scholar.princeton.edu'],
 ['Aleksei Oskolkov','https://www.alekseioskolkov.com'],
 ['Ryo Mitsuhashi','https://rm-3284.github.io/'],
 ['R. Mitsuhashi','https://rm-3284.github.io/'],
 ['Patrick Chen','https://patrickchen.me/'],
 ['P. Chen','https://patrickchen.me/'],
 ['Jasin Cekinmez','https://jasincekinmez.github.io/'],
 ['J. Cekinmez','https://jasincekinmez.github.io/'],
 ['Addison J. Wu','https://addisonwu05.github.io/'],
 ['Addison Wu','https://addisonwu05.github.io/'],
 ['A. J. Wu','https://addisonwu05.github.io/'],
 ['Composers Now','https://www.composersnow.org'],
 ['E4TT','https://www.e4tt.org'],
 ['ASCAP','https://www.ascap.com'],
];
const NLRE = new RegExp('(' + NL.map((x) => x[0].replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'g');
const NLMAP = Object.fromEntries(NL);
const NOLINK = 'a,button,script,style,textarea,select,option,header,nav,h1,svg,title,[aria-hidden="true"]';
function linkText(str, tnode, out){
  const par = tnode.parentNode;
  if (!str || !par || !par.closest || par.closest(NOLINK)) { out.push(document.createTextNode(str)); return; }
  let last = 0; NLRE.lastIndex = 0; let m;
  while ((m = NLRE.exec(str))) {
    if (m.index > last) out.push(document.createTextNode(str.slice(last, m.index)));
    const a = document.createElement('a'); a.className = 'nl'; a.href = NLMAP[m[1]]; a.target = '_blank'; a.rel = 'noopener'; a.textContent = m[1]; a._h = {};
    out.push(a); last = m.index + m[1].length;
  }
  if (last < str.length || last === 0) out.push(document.createTextNode(str.slice(last)));
}
const EV = { onclick: ['click'], onchange: ['input'], oninput: ['input'], onkeydown: ['keydown'] };
function build(node, scope, out){
  if (node.nodeType === 3) { linkText(interp(node.data, scope), node, out); return; }
  if (node.nodeType !== 1) return;
  const tag = node.nodeName.toLowerCase();
  if (tag === 'sc-for') {
    const list = look((node.getAttribute('list').match(ONLY) || [])[1] || '', scope) || [];
    const as = node.getAttribute('as');
    list.forEach((it) => { const sc = Object.create(scope); sc[as] = it; node.childNodes.forEach((c) => build(c, sc, out)); });
    return;
  }
  if (tag === 'sc-if') {
    const v = look((node.getAttribute('value').match(ONLY) || [])[1] || '', scope);
    if (v && v !== 'false') node.childNodes.forEach((c) => build(c, scope, out));
    return;
  }
  const el = node.namespaceURI && node.namespaceURI !== 'http://www.w3.org/1999/xhtml' ? document.createElementNS(node.namespaceURI, node.nodeName) : document.createElement(tag);
  el._h = {};
  for (const a of node.attributes) {
    const n = a.name;
    if (n.startsWith('hint-')) continue;
    if (EV[n]) { const m = a.value.match(ONLY); const fn = m && look(m[1], scope); if (typeof fn === 'function') EV[n].forEach((t) => el._h[t] = fn); continue; }
    el.setAttribute(n, interp(a.value, scope));
  }
  if ((tag === 'audio' || tag === 'video') && el.getAttribute('src')) {
    const m = el.getAttribute('src').match(/assets\/([0-9a-f]{32})\.(\w+)$/);
    if (m && window.__SPLIT[m[1]]) { el.setAttribute('data-split', m[1] + '.' + m[2]); el.removeAttribute('src'); }
  }
  const kids = []; ((node.content && node.content.childNodes) ? node.content : node).childNodes.forEach((c) => build(c, scope, kids));
  kids.forEach((k) => el.appendChild(k));
  out.push(el);
}
function morph(parent, nodes){
  for (let i = 0; i < nodes.length; i++) {
    const nw = nodes[i], old = parent.childNodes[i];
    if (!old) { parent.appendChild(nw); continue; }
    if (old.nodeType !== nw.nodeType || old.nodeName !== nw.nodeName) { parent.replaceChild(nw, old); continue; }
    if (nw.nodeType === 3) { if (old.data !== nw.data) old.data = nw.data; continue; }
    const keepStyle = old._fit && (old._fitSrc === nw.getAttribute('style'));
    for (const a of Array.from(old.attributes)) if (!nw.hasAttribute(a.name) && !(a.name === 'src' && old.hasAttribute('data-split')) && !(keepStyle && a.name === 'style')) old.removeAttribute(a.name);
    for (const a of Array.from(nw.attributes)) { if (keepStyle && a.name === 'style') continue; if (old.getAttribute(a.name) !== a.value) old.setAttribute(a.name, a.value); }
    old._h = nw._h;
    if ((old.tagName === 'INPUT' || old.tagName === 'TEXTAREA') && nw.hasAttribute('value') && document.activeElement !== old) old.value = nw.getAttribute('value');
    if (old.hasAttribute('data-chick')) continue; // chicken parts are drawn from Component.CHICK, not the template
    morph(old, Array.from(nw.childNodes));
  }
  while (parent.childNodes.length > nodes.length) parent.removeChild(parent.lastChild);
}
const cache = {};
function joined(key){
  if (!cache[key]) { const id = key.split('.')[0], n = window.__SPLIT[id];
    cache[key] = Promise.all(Array.from({length: n}, (_, i) => fetch('assets/' + key + '.part' + (i + 1)).then((r) => r.blob())))
      .then((parts) => URL.createObjectURL(new Blob(parts, { type: key.endsWith('.mp4') ? 'video/mp4' : 'application/octet-stream' }))); }
  return cache[key];
}
function hydrate(){ root.querySelectorAll('[data-split]').forEach((el) => { if (el.src || el._loading) return; el._loading = true; joined(el.getAttribute('data-split')).then((u) => { el.src = u; }); }); }
function render(){ const cbe = window.__cbEl; if (cbe && cbe.parentNode && root.contains(cbe)) cbe.parentNode.removeChild(cbe); const vals = comp.renderVals(); const out = []; tpl.content.childNodes.forEach((c) => build(c, vals, out)); morph(root, out); hydrate(); if (window.__chickFill) window.__chickFill(); if (window.__cbPlace) window.__cbPlace(); }
let queued = false;
function schedule(){ if (queued) return; queued = true; requestAnimationFrame(() => { queued = false; render(); }); }
['click', 'input', 'change', 'keydown'].forEach((t) => root.addEventListener(t, (e) => {
  let el = e.target;
  let a = null;
  while (el && el !== root) { if (el._h && el._h[t]) el._h[t].call(el, e); if (!a && el.tagName === 'A') a = el; el = el.parentNode; }
  if (t === 'click' && a && (a.getAttribute('href') || '').startsWith('#') && a.getAttribute('href').length > 1) {
    e.preventDefault(); const id = a.getAttribute('href').slice(1);
    const go = () => { const tgt = document.getElementById(id); if (tgt) { tgt.scrollIntoView({ behavior: 'smooth', block: 'start' }); history.replaceState(null, '', '#' + id); } };
    requestAnimationFrame(() => requestAnimationFrame(go));
  }
}));
const cb = document.querySelector('.chickbar');
if (cb) {
  document.documentElement.classList.add('js-prog');
  const FOOT = 0.387; let drag = null;
  const cbw = document.createElement('div'); cbw.setAttribute('aria-hidden', 'true'); cbw.style.cssText = 'position:absolute;left:0;right:0;bottom:-1px;height:64px;overflow:hidden;pointer-events:none;z-index:25';
  cb.style.pointerEvents = 'auto';
  const span = () => Math.max(1, document.documentElement.scrollHeight - innerHeight);
  const place = () => {
    const h = document.querySelector('header'); if (!h) return;
    const p = Math.min(1, Math.max(0, scrollY / span()));
    document.documentElement.style.setProperty('--p', p);
    if (cbw.parentNode !== h) h.appendChild(cbw);
    if (cb.parentNode !== cbw) cbw.appendChild(cb);
    cb.style.position = 'absolute'; cb.style.top = 'auto'; cb.style.bottom = '0px';
    cb.style.transform = 'translateX(' + (h.clientWidth * p - FOOT * cb.offsetWidth) + 'px)';
  };
  window.__cbPlace = place; window.__cbEl = cbw;
  const ck = cb.querySelector('.chick'); let lastY = -1, idle = 0, dir = 1;
  const tick = () => {
    const y = window.pageYOffset || document.documentElement.scrollTop || 0;
    if (y !== lastY) {
      if (lastY >= 0 && Math.abs(y - lastY) > 0.5) { const nd = y < lastY ? -1 : 1; if (nd !== dir) { if (dir !== 0 && cb.classList.contains('on')) { cb.classList.remove('pop', 'turn'); void cb.offsetWidth; cb.classList.add('turn'); clearTimeout(window.__tt); window.__tt = setTimeout(() => cb.classList.remove('turn'), 520); } dir = nd; ck.style.transform = dir < 0 ? 'scaleX(-1)' : 'scaleX(1)'; ck.classList.toggle('back', dir < 0); } }
      lastY = y; place(); ck.classList.add('walk'); clearTimeout(idle); idle = setTimeout(() => ck.classList.remove('walk'), 200);
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  addEventListener('scroll', place, { passive: true });
  addEventListener('resize', place); new ResizeObserver(place).observe(document.body); place(); setTimeout(place, 600);
  cb.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, s: scrollY }; cb.setPointerCapture(e.pointerId); e.preventDefault(); e.stopPropagation(); });
  cb.addEventListener('pointermove', (e) => { if (!drag) return; scrollTo(0, drag.s + (e.clientX - drag.x) * span() / document.documentElement.clientWidth); });
  const end = () => { drag = null; }; cb.addEventListener('pointerup', end); cb.addEventListener('pointercancel', end);
}
if (location.hash.length > 1) setTimeout(() => { const t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); }, 300);
render();
})();
'''.replace('%SCRIPT%', script).replace('%SPLIT%', __import__('json').dumps(SPLIT)).replace('%EXT%', repr({k: v for k, v in EXT.items()}).replace("'", '"'))

import re as _re
_m = _re.search(r'<!--CB-->(.*?)<!--/CB-->', body_tpl, _re.S)
chickbar = (_m.group(1) if _m else '').replace(' onPointerDown="{{cbDown}}"', '')
body_tpl = body_tpl.replace(_m.group(0), '') if _m else body_tpl
html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Cache-Control" content="no-cache, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<title>Isabelle Tseng — Research &amp; Music</title>
<meta name="description" content="Isabelle Tseng studies mathematics and economics at Princeton and is a composer and violinist.">
<link rel="icon" type="image/png" href="assets/e9ee733ef6c7a14cb38f828d143b2197.png">
{helmet.strip()}
</head>
<body>
<div id="root"></div>
{chickbar}
<template id="tpl">{body_tpl}</template>
<script>{runtime}</script>
</body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(html)
print(len(html))
