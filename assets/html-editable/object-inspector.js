/* Slide-Master object inspector. Independently implemented; no Dashi code included. */
(function () {
  'use strict';
  if (window.SlideMasterInspector) return;
  const ROOT = '#deck.slides-offset';
  const UI = '[data-sm-editor-chrome],[data-deck-chrome-surface]';
  const id = () => 'sm-style-' + (crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2));
  let selected = null, target = null, frame = null, picking = false, openState = false, dirty = new Set(), fields = new Map();
  let panel, launcher, form, caption, message, parts, chartAction, geometryNote;
  const active = () => document.body.classList.contains('deck-edit-mode');
  const q = (s, root) => (root || document).querySelector(s);
  const make = (tag, attrs, text) => {
    const el = document.createElement(tag);
    Object.entries(attrs || {}).forEach(([key, value]) => el.setAttribute(key, value));
    if (text !== undefined) el.textContent = text;
    return el;
  };
  function ensureIdentity(el) {
    if (!el.dataset.smStyleId) el.dataset.smStyleId = id();
    return '[data-sm-style-id="' + CSS.escape(el.dataset.smStyleId) + '"]';
  }
  function cssValue(el, prop) { return getComputedStyle(el)[prop]; }
  function number(value, fallback) {
    const parsed = parseFloat(value);
    return Number.isFinite(parsed) ? parsed : fallback;
  }
  function status(text, error) {
    message.textContent = text || '';
    message.classList.toggle('is-error', !!error);
  }
  function group(title) {
    const fs = make('fieldset');
    fs.appendChild(make('legend', {}, title));
    form.appendChild(fs);
    return fs;
  }
  function field(host, key, label, value, type, options, limits) {
    const row = make('label', {class:'sm-inspector-field'});
    row.appendChild(make('span', {}, label));
    const input = make(type === 'select' ? 'select' : 'input', {id:'smProp-' + key, name:key, 'data-sm-prop':key});
    if (type === 'select') {
      (options || []).forEach(option => {
        const item = Array.isArray(option) ? option : [option, option];
        input.appendChild(make('option', {value:String(item[0])}, item[1]));
      });
    } else {
      input.type = type || 'text';
      if (type === 'number') input.step = 'any';
    }
    Object.entries(limits || {}).forEach(([k, v]) => input.setAttribute(k, String(v)));
    input.value = value == null ? '' : String(value);
    input.addEventListener('input', () => { dirty.add(key); status('有未应用的属性修改'); });
    input.addEventListener('change', () => { dirty.add(key); status('有未应用的属性修改'); });
    row.appendChild(input);
    host.appendChild(row);
    fields.set(key, input);
    return input;
  }
  function resolvePick(node) {
    if (!(node instanceof Element) || node.closest(UI)) return null;
    const slide = node.closest(ROOT + ' > section.slide');
    if (!slide) return null;
    const chart = node.closest('[data-sm-chart]');
    if (chart) return chart;
    if (node.closest('script,style,defs,clipPath,mask,pattern,symbol')) return null;
    if (node.matches('.slide-object-move,.slide-object-delete,[data-resize-handle]')) return node.closest('[data-slide-object]');
    if (picking) return node;
    return node.closest('[data-edit-slot],[data-slide-object]') || (node.matches('section.slide') ? node : null);
  }
  function setSelected(el) {
    if (!el || !el.isConnected) return;
    document.querySelectorAll('.sm-inspector-selected').forEach(n => n.classList.remove('sm-inspector-selected'));
    selected = el;
    selected.classList.add('sm-inspector-selected');
    ensureIdentity(selected);
    frame = selected.closest('[data-slide-object]') || selected;
    if (frame.matches('[data-slide-object]') && window.SlideMasterEditable?.selectObject) {
      window.SlideMasterEditable.selectObject(frame);
    }
    if (openState) rebuild();
  }
  function currentSlide() {
    return window.SlideMasterEditable?.currentSlide?.() ||
      [...document.querySelectorAll(ROOT + ' > section.slide')].find(s => {
        const r = s.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0;
      });
  }
  function textTarget(el) {
    if (el.matches('[data-slide-object]')) return el.querySelector('[data-edit-slot],.slide-object-text,.slide-object-graphic') || el;
    return el;
  }
  function svgParts(el) {
    if (el.closest('[data-sm-chart]') || el.querySelector('[data-sm-chart]')) return [];
    const svg = el.matches('svg') ? el : el.closest('svg') || el.querySelector('svg');
    return svg ? [...svg.querySelectorAll('path,rect,circle,ellipse,line,polyline,polygon,text')].filter(n => !n.closest('defs,clipPath,mask,pattern,symbol')) : [];
  }
  function rebuild(partOverride) {
    if (!selected?.isConnected) { close(); return; }
    dirty.clear(); fields.clear(); form.replaceChildren(); status('');
    target = partOverride || textTarget(selected);
    const chart = target.closest('[data-sm-chart]') || target.querySelector('[data-sm-chart]');
    const isPage = selected.matches('section.slide');
    const svg = target instanceof SVGElement;
    const leafText = target.tagName.toLowerCase() === 'text';
    const isText = !chart && !isPage && (!svg || leafText) && !target.matches('img,video,picture,canvas') && !target.querySelector('svg');
    caption.textContent = isPage ? '页面属性' : chart ? '图表外框属性' : svg ? '矢量部件属性' : '对象属性';
    const allParts = svgParts(textTarget(selected));
    parts.replaceChildren(make('option', {value:''}, '整个对象'));
    allParts.forEach((part, index) => {
      const key = ensureIdentity(part);
      const name = part.getAttribute('aria-label') || part.id || (part.textContent || '').trim().slice(0,18) || part.tagName;
      parts.appendChild(make('option', {value:key}, (index + 1) + '. ' + name));
    });
    parts.hidden = allParts.length === 0;
    if (partOverride) parts.value = ensureIdentity(partOverride);
    chartAction.hidden = !chart;
    chartAction.onclick = () => { close(); window.SlideMasterCharts?.openEditor(chart); };
    const cs = getComputedStyle(target);
    if (isText) {
      const typography = group('文字');
      field(typography,'fontFamily','字体',cs.fontFamily,'text');
      field(typography,'fontSize','字号 · px',number(cs.fontSize,24),'number',null,{min:1,max:500});
      field(typography,'fontWeight','字重',cs.fontWeight,'select',[['100','100 · 极细'],['200','200'],['300','300'],['400','400 · 常规'],['500','500'],['600','600'],['700','700 · 粗体'],['800','800'],['900','900 · 极粗']]);
      field(typography,'fontStyle','字形',cs.fontStyle,'select',[['normal','常规'],['italic','斜体'],['oblique','倾斜']]);
      if (!svg) field(typography,'lineHeight','行高 · 倍',cs.lineHeight === 'normal' ? 1.2 : +(number(cs.lineHeight,24)/number(cs.fontSize,24)).toFixed(3),'number',null,{min:.2,max:10});
      field(typography,'letterSpacing','字距 · px',number(cs.letterSpacing,0),'number',null,{min:-50,max:100});
      if (svg) field(typography,'textAnchor','文字锚点',cs.textAnchor,'select',[['start','起始'],['middle','中间'],['end','末端']]);
      else {
        field(typography,'textAlign','对齐',cs.textAlign,'select',[['start','起始'],['left','左'],['center','中'],['right','右'],['justify','两端'],['end','末端']]);
        field(typography,'color','文字颜色',cs.color,'text');
      }
    }
    const appearance = group(svg ? '矢量外观' : '外观');
    if (svg) {
      field(appearance,'fill','填充',cs.fill || 'none','text');
      field(appearance,'stroke','描边',cs.stroke || 'none','text');
      field(appearance,'strokeWidth','描边宽 · px',number(cs.strokeWidth,1),'number',null,{min:0,max:100});
    } else {
      field(appearance,'backgroundColor','背景 / 填充',cs.backgroundColor,'text');
      field(appearance,'borderColor','边框颜色',cs.borderTopColor,'text');
      field(appearance,'borderWidth','边框宽 · px',number(cs.borderTopWidth,0),'number',null,{min:0,max:100});
      field(appearance,'borderStyle','边框',cs.borderTopStyle,'select',[['none','无'],['solid','实线'],['dashed','虚线'],['dotted','点线'],['double','双线']]);
      field(appearance,'borderRadius','圆角 · px',number(cs.borderTopLeftRadius,0),'number',null,{min:0,max:1000});
      if (isPage) field(appearance,'backgroundImage','原背景图层',cs.backgroundImage === 'none' ? 'none' : 'keep','select',[['keep','保留'],['none','移除背景图 / 渐变']]);
    }
    field(appearance,'opacity','不透明度',number(cs.opacity,1),'number',null,{min:0,max:1});
    if (!isPage) field(appearance,'rotate','额外旋转 · 度',number(cs.rotate,0),'number',null,{min:-3600,max:3600});
    if (target.matches('img,video')) {
      const media = group('图片 / 视频');
      field(media,'objectFit','适配',cs.objectFit,'select',[['fill','拉伸'],['contain','完整显示'],['cover','填满裁切'],['none','原尺寸'],['scale-down','仅缩小']]);
      field(media,'objectPosition','裁切位置',cs.objectPosition,'text');
    }
    const free = frame?.matches('[data-slide-object]');
    geometryNote.hidden = !!free;
    if (free) {
      const geo = group('位置与尺寸 · 画布百分比');
      const parent = frame.offsetParent || frame.parentElement;
      const fr = getComputedStyle(frame), pw = parent.clientWidth || 1, ph = parent.clientHeight || 1;
      const pc = (v, dim) => String(v).trim().endsWith('%') ? parseFloat(v) : number(v,0)/dim*100;
      field(geo,'x','X · %',+pc(frame.style.left || fr.left,pw).toFixed(3),'number',null,{min:-100,max:200});
      field(geo,'y','Y · %',+pc(frame.style.top || fr.top,ph).toFixed(3),'number',null,{min:-100,max:200});
      field(geo,'width','宽 · %',+(frame.offsetWidth/pw*100).toFixed(3),'number',null,{min:.1,max:200});
      field(geo,'height','高 · %',+(frame.offsetHeight/ph*100).toFixed(3),'number',null,{min:.1,max:200});
      field(geo,'zIndex','层级',number(fr.zIndex,0),'number',null,{min:-10000,max:10000,step:1});
    }
  }
  const ranges = {
    fontSize:[1,500],lineHeight:[.2,10],letterSpacing:[-50,100],
    borderWidth:[0,100],borderRadius:[0,1000],strokeWidth:[0,100],
    opacity:[0,1],rotate:[-3600,3600],x:[-100,200],y:[-100,200],
    width:[.1,200],height:[.1,200],zIndex:[-10000,10000]
  };
  const pixel = new Set(['fontSize','letterSpacing','borderWidth','borderRadius','strokeWidth']);
  const cssNames = {textAnchor:'text-anchor',fontFamily:'font-family',fontSize:'font-size',fontWeight:'font-weight',fontStyle:'font-style',lineHeight:'line-height',letterSpacing:'letter-spacing',textAlign:'text-align',backgroundColor:'background-color',borderColor:'border-color',borderWidth:'border-width',borderStyle:'border-style',borderRadius:'border-radius',strokeWidth:'stroke-width',backgroundImage:'background-image',objectFit:'object-fit',objectPosition:'object-position',zIndex:'z-index'};
  function apply() {
    if (!target?.isConnected || !dirty.size) { status('没有待应用的修改'); return; }
    if (!window.SlideMasterEditable?.commitAttributes) { status('编辑历史接口未就绪，尚未应用',true); return; }
    try {
      const operations = [];
      dirty.forEach(key => {
        const fieldEl = fields.get(key), raw = fieldEl.value.trim();
        if (!raw) throw new Error('“' + fieldEl.parentElement.firstElementChild.textContent + '”不能为空。');
        let value = raw, node = target, property = cssNames[key] || key;
        if (ranges[key]) {
          const v = Number(raw), [min,max] = ranges[key];
          if (!Number.isFinite(v) || v < min || v > max || (key === 'zIndex' && !Number.isInteger(v))) throw new Error(fieldEl.parentElement.firstElementChild.textContent + ' 需要 ' + min + ' 至 ' + max + (key === 'zIndex' ? ' 的整数。' : ' 的数值。'));
          value = String(v) + (pixel.has(key) ? 'px' : key === 'rotate' ? 'deg' : '');
        }
        if (['x','y','width','height','zIndex'].includes(key)) {
          if (!frame?.matches('[data-slide-object]')) throw new Error('位置尺寸需要先解锁对象布局。');
          node = frame; property = {x:'left',y:'top',width:'width',height:'height',zIndex:'z-index'}[key];
          if (key !== 'zIndex') value += '%';
        }
        if (key === 'backgroundImage' && value === 'keep') return;
        if (/url\s*\(|[;{}]/i.test(value) || !CSS.supports(property,value)) throw new Error('“' + fieldEl.parentElement.firstElementChild.textContent + '”不是有效属性值。');
        operations.push({node,property,value});
        if (node === target && !(node instanceof SVGElement) && ['fontFamily','fontSize','fontWeight','fontStyle','lineHeight','letterSpacing','color'].includes(key)) {
          node.querySelectorAll('span,b,strong,i,em,font,small,a,mark,code').forEach(child => {
            if (!child.closest('[data-sm-chart],svg,[data-sm-editor-chrome]')) operations.push({node:child,property,value});
          });
        }
        if (key === 'borderWidth' && Number(raw) > 0 && !dirty.has('borderStyle') && getComputedStyle(node).borderTopStyle === 'none') operations.push({node,property:'border-style',value:'solid'});
      });
      const records = new Map();
      operations.forEach(({node}) => {
        if (!records.has(node)) records.set(node,{selector:ensureIdentity(node),before:{style:node.getAttribute('style')}});
      });
      operations.forEach(({node,property,value}) => node.style.setProperty(property,value));
      const changes = [...records.entries()].map(([node,record]) => ({...record,after:{style:node.getAttribute('style')}})).filter(record=>record.before.style!==record.after.style);
      if (changes.length) window.SlideMasterEditable.commitAttributes(changes);
      const currentPart = target !== textTarget(selected) ? target : null;
      rebuild(currentPart);
      status(changes.length ? '属性已应用；可撤销并保存 HTML' : '属性值没有变化');
    } catch (error) { status(error.message,true); }
  }
  function open(el) {
    if (!active()) return;
    window.SlideMasterCharts?.closeEditor?.();
    if (el) setSelected(el);
    if (!el && selected?.closest('section.slide') !== currentSlide()) selected = null;
    if (!selected?.isConnected) setSelected(currentSlide());
    if (!selected) return;
    openState = true; panel.hidden = false; rebuild();
  }
  function close() {
    openState = false; picking = false;
    if (panel) panel.hidden = true;
    document.body.classList.remove('sm-inspector-picking');
    document.querySelectorAll('.sm-inspector-selected').forEach(n=>n.classList.remove('sm-inspector-selected'));
  }
  function refresh() {
    if (openState && selected?.isConnected) rebuild(target && target !== textTarget(selected) ? target : null);
  }
  function init() {
    ['smObjectInspector','smInspectorLauncher'].forEach(name=>document.getElementById(name)?.remove());
    launcher = make('div',{id:'smInspectorLauncher','data-sm-editor-chrome':'','data-deck-chrome-surface':'',hidden:''});
    const objectBtn = make('button',{id:'smObjectProperties',type:'button'},'对象属性');
    const pageBtn = make('button',{id:'smPageProperties',type:'button'},'页面属性');
    const pickBtn = make('button',{id:'smPickElement',type:'button'},'选取元素');
    objectBtn.addEventListener('click',()=>open());
    pageBtn.addEventListener('click',()=>open(currentSlide()));
    pickBtn.addEventListener('click',()=>{
      close(); picking=true; document.body.classList.add('sm-inspector-picking');
      pickBtn.textContent='点击页面中的元素';
    });
    launcher.append(objectBtn,pageBtn,pickBtn); document.body.appendChild(launcher);
    panel=make('aside',{id:'smObjectInspector','data-sm-editor-chrome':'','data-deck-chrome-surface':'',hidden:'','aria-label':'对象属性'});
    const head=make('header'); caption=make('strong',{},'对象属性');
    const closeBtn=make('button',{type:'button',id:'smInspectorClose','aria-label':'关闭属性'},'×');
    closeBtn.addEventListener('click',close);head.append(caption,closeBtn);panel.appendChild(head);
    parts=make('select',{id:'smInspectorPart','aria-label':'选择矢量部件',hidden:''});
    parts.addEventListener('change',()=>rebuild(parts.value?q(parts.value):null));
    panel.appendChild(parts);
    chartAction=make('button',{type:'button',id:'smInspectorChart',hidden:''},'编辑图表数据、颜色与字体');
    panel.appendChild(chartAction);
    geometryNote=make('p',{class:'sm-inspector-note'},'当前保留原位排版；需要自由移动和调整尺寸时，先“解锁本页”。');
    panel.appendChild(geometryNote);
    form=make('form',{id:'smInspectorForm'});form.addEventListener('submit',e=>{e.preventDefault();apply();});panel.appendChild(form);
    const footer=make('footer');message=make('p',{id:'smInspectorMessage',role:'status','aria-live':'polite'});
    const applyBtn=make('button',{type:'button',id:'smInspectorApply'},'应用属性');
    applyBtn.addEventListener('click',apply);footer.append(message,applyBtn);panel.appendChild(footer);
    document.body.appendChild(panel);
    document.addEventListener('pointerdown',e=>{
      if(!active()||e.target.closest(UI))return;
      const candidate=resolvePick(e.target);if(!candidate)return;
      if(picking){
        e.preventDefault();e.stopImmediatePropagation();
        picking=false;document.body.classList.remove('sm-inspector-picking');pickBtn.textContent='选取元素';
        setSelected(candidate);open(candidate);
      }else {setSelected(candidate);if(candidate.closest('[data-sm-chart]'))close();}
    },true);
    document.addEventListener('pointerup',e=>{
      if(openState&&!dirty.size&&!e.target.closest(UI))setTimeout(refresh,0);
    });
    document.addEventListener('click',e=>{
      if(e.target.closest('#smInspectorLauncher,#smObjectInspector'))return;
      if(!picking)pickBtn.textContent='选取元素';
    });
    document.addEventListener('sm:edit-mode',e=>{
      launcher.hidden=!e.detail.active;if(!e.detail.active)close();
    });
    document.addEventListener('sm:deck-restored',close);
    document.addEventListener('sm:before-export',()=>{close();launcher.hidden=true;setTimeout(()=>{launcher.hidden=!active();},0);});
    document.addEventListener('keydown',e=>{
      if(active()&&(openState||picking)&&e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();close();}
    },true);
    launcher.hidden=!active();
  }
  window.SlideMasterInspector={open,close,refresh};
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
