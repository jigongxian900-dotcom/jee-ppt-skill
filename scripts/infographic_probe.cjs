'use strict';
// For a trusted document in an already open Playwright page. No network or file IO.
async function inspectGraphic(page, selector, { art = [], bars = [], tolerance = 0.6 } = {}) {
  if (!Number.isFinite(tolerance) || tolerance < 0) throw new Error('invalid tolerance');
  if (!art.every(a => a.length === 4 && a.every(Number.isFinite) && a[2] > 0 && a[3] > 0))
    throw new Error('expected artwork bounds [x,y,width,height]');
  const ids = new Set();
  for (const b of bars) {
    if (typeof b.id !== 'string' || !b.id || ids.has(b.id) ||
        ![b.value, b.zero, b.perUnit].every(Number.isFinite) || b.perUnit <= 0)
      throw new Error('expected unique id and finite value, zero, positive perUnit');
    ids.add(b.id);
  }
  const root = page.locator(selector);
  if (await root.count() !== 1) throw new Error('select one visible SVG');
  return root.evaluate(async (svg, { art, bars, eps }) => {
    await document.fonts.ready;
    const vb = svg.viewBox?.baseVal;
    const visible = node => node.checkVisibility({opacityProperty:true, visibilityProperty:true, checkOpacity:true, checkVisibilityCSS:true});
    if (!vb?.width || !vb.height || !visible(svg) || !svg.getBoundingClientRect().width)
      throw new Error('visible SVG with viewBox required');
    const inv = svg.getScreenCTM().inverse(), issues = [];
    const box = node => {
      const b = node.getBBox(), tx = inv.multiply(node.getScreenCTM());
      const corners = [0,1,2,3].map(i=>new DOMPoint(b.x+(i&1)*b.width,b.y+(i>>1)*b.height).matrixTransform(tx));
      const xs = corners.map(p=>p.x), ys = corners.map(p=>p.y);
      if (![...xs,...ys].every(Number.isFinite)) throw new Error('non-invertible transform');
      return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
    };
    const labels = [...svg.querySelectorAll('text')].filter(n=>!n.closest('defs,clipPath,mask') && n.textContent.trim() && visible(n))
      .map(n=>({name:n.textContent.trim().slice(0,64), b:box(n)}));
    if (!labels.length) issues.push({kind:'no-visible-svg-text'});
    const overlap = (a,b) => Math.min(a[2],b[2])-Math.max(a[0],b[0]) > eps &&
      Math.min(a[3],b[3])-Math.max(a[1],b[1]) > eps;
    for (let i=0;i<labels.length;i++) {
      const { name, b }=labels[i];
      if (b[0]<vb.x-eps || b[1]<vb.y-eps || b[2]>vb.x+vb.width+eps || b[3]>vb.y+vb.height+eps)
        issues.push({kind:'out-of-bounds',name});
      for (let j=0;j<i;j++) if (overlap(b,labels[j].b))
        issues.push({kind:'text-overlap',name,other:labels[j].name});
      art.forEach(([x,y,w,h],index)=>{if(overlap(b,[x,y,x+w,y+h]))issues.push({kind:'art-overlap',name,index})});
    }
    const marks = [...svg.querySelectorAll('rect[data-bar]')].filter(n=>visible(n) && !n.closest('defs,clipPath,mask'));
    let checked=0;
    for (const {id,value,zero,perUnit} of bars) {
      const found=marks.filter(n=>n.dataset.bar===id);
      if (found.length!==1) {issues.push({kind:'bar-count',id,found:found.length});continue}
      const [l,t,r,b]=box(found[0]), end=zero+value*perUnit;
      if (b<=t || (value!==0 && (r<=l || (value>0 ? (l+r)/2<=zero : (l+r)/2>=zero))) ||
          Math.abs(l-Math.min(zero,end))>eps || Math.abs(r-Math.max(zero,end))>eps)
        issues.push({kind:'bar-geometry',id,actual:[l,r],expected:[zero,end]});
      checked++;
    }
    return {text:labels.length, art:art.length, expected:bars.length, checked, issues};
  }, {art,bars,eps:tolerance});
}
module.exports = { inspectGraphic };
