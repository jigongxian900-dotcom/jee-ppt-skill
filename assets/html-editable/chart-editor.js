/* Slide-Master native editable charts. Original implementation, no dependencies. */
(function () {
  'use strict';
  if (window.SlideMasterCharts) return;
  var NS = 'http://www.w3.org/2000/svg';
  var PALETTE = ['#2563eb', '#f97316', '#14b8a6', '#a855f7', '#e11d48', '#64748b'];
  var DEFAULT = {fontFamily:'Microsoft YaHei, Arial, sans-serif',fontSize:18,titleSize:26,legendSize:16,textColor:'#172033',background:'#ffffff',gridColor:'#dce3ec',showLegend:true,showAxes:true,showValues:true,decimals:0,unit:'',lineWidth:3,barGap:0.22,donutHole:0.62};
  var activeId = null, panel = null, draft = null, raf = 0, observer = null;
  var dimensions = new WeakMap(), rendered = new WeakMap();
  function json(x) { return JSON.stringify(x).replace(/</g, '\\u003c'); }
  function clone(x) { return JSON.parse(JSON.stringify(x)); }
  function own(x, key) { return Object.prototype.hasOwnProperty.call(x, key); }
  function color(value, fallback) { return typeof value === 'string' && /^#[0-9a-f]{6}$/i.test(value) ? value : fallback; }
  function fail(message) { throw new Error(message); }
  function finite(x, name) { if (typeof x !== 'number' || !Number.isFinite(x) || Math.abs(x) > 1e15) fail(name + '必须是有限数字，且绝对值不大于 10^15。'); return x; }
  function bounded(x, fallback, min, max, name) { if (x === undefined) return fallback; finite(x, name); if (x < min || x > max) fail(name + '须在 ' + min + '–' + max + ' 之间。'); return x; }
  function textValue(x, fallback, max, name) { if (x === undefined) return fallback; if (typeof x !== 'string' || x.length > max) fail(name + '须为不超过 ' + max + ' 字符的文字。'); return x; }
  function validate(input) {
    var x = typeof input === 'string' ? JSON.parse(input) : input;
    if (!x || typeof x !== 'object' || Array.isArray(x)) fail('图表数据必须是对象。');
    if (x.schema !== undefined && x.schema !== 1) fail('不支持此图表数据版本。');
    if (!['bar','line','donut'].includes(x.type)) fail('图表类型须为 bar、line 或 donut。');
    var orientation=x.orientation===undefined?'vertical':x.orientation;
    if(x.type==='bar'&&!['vertical','horizontal'].includes(orientation))fail('柱形方向须为 vertical 或 horizontal。');
    var axisName=x.type==='bar'&&orientation==='horizontal'?'横向数值轴':'纵轴';
    if (!Array.isArray(x.categories) || x.categories.length < 1 || x.categories.length > 24) fail('图表须有 1–24 个类别。');
    var cats = x.categories.map(function(c, i) { var s = textValue(c, '', 100, '第 ' + (i + 1) + ' 个类别'); if (!s.trim()) fail('类别名称不能为空。'); return s; });
    if (!Array.isArray(x.series) || x.series.length < 1 || x.series.length > 6) fail('图表须有 1–6 个系列。');
    if (x.type === 'donut' && x.series.length !== 1) fail('环形图须有一个系列；请先删除多余系列。');
    var ids = new Set();
    var series = x.series.map(function(s, i) {
      if (!s || typeof s !== 'object') fail('系列格式不正确。');
      var id = textValue(s.id, 'series-' + (i + 1), 120, '系列标识');
      if (!id || ids.has(id)) fail('系列标识不能为空或重复。'); ids.add(id);
      if (!Array.isArray(s.values) || s.values.length !== cats.length) fail('系列 ' + (i + 1) + ' 的数值数量必须与类别一致。');
      var values = s.values.map(function(v,j) { finite(v, cats[j] + ' 的数值'); if (x.type === 'donut' && v < 0) fail('环形图不接受负数。'); return v; });
      return {id:id,name:textValue(s.name,'系列 ' + (i+1),100,'系列名称'),color:color(s.color,PALETTE[i % PALETTE.length]),values:values};
    });
    var s = x.style || {}, style = {};
    ['fontFamily','unit'].forEach(function(k) { style[k] = textValue(s[k],DEFAULT[k],k==='unit'?32:256,k==='unit'?'单位':'字体'); });
    ['textColor','background','gridColor'].forEach(function(k) { if(k==='background'&&s[k]==='transparent'){style[k]='transparent';return;}if (s[k] !== undefined && !/^#[0-9a-f]{6}$/i.test(s[k])) fail('颜色须使用六位十六进制值，背景也可设为 transparent。'); style[k] = color(s[k],DEFAULT[k]); });
    ['showLegend','showAxes','showValues'].forEach(function(k) { if (s[k] !== undefined && typeof s[k] !== 'boolean') fail('图表显示选项须为布尔值。'); style[k] = s[k] === undefined ? DEFAULT[k] : s[k]; });
    style.fontSize = bounded(s.fontSize,18,8,72,'标签字号');
    style.titleSize = bounded(s.titleSize,26,8,96,'标题字号');
    style.legendSize = bounded(s.legendSize,16,8,64,'图例字号');
    style.decimals = bounded(s.decimals,0,0,6,'小数位'); if (!Number.isInteger(style.decimals)) fail('小数位须为整数。');
    style.lineWidth = bounded(s.lineWidth,3,1,12,'线宽');
    style.barGap = bounded(s.barGap,0.22,0,0.75,'柱间距');
    style.donutHole = bounded(s.donutHole,0.62,0.2,0.85,'环形内径');
    style.yMin = s.yMin === undefined || s.yMin === null ? null : finite(s.yMin,axisName+'下界');
    style.yMax = s.yMax === undefined || s.yMax === null ? null : finite(s.yMax,axisName+'上界');
    if(style.yMin!==null&&style.yMax!==null&&style.yMin>=style.yMax)fail(axisName+'下界必须小于上界。');
    if(x.type!=='donut'){
      var allValues=series.flatMap(function(a){return a.values;}),minValue=Math.min(...allValues),maxValue=Math.max(...allValues);
      if(style.yMin!==null&&style.yMin>minValue)fail(axisName+'下界必须覆盖最小数据值 '+minValue+'。');
      if(style.yMax!==null&&style.yMax<maxValue)fail(axisName+'上界必须覆盖最大数据值 '+maxValue+'。');
      if(x.type==='bar'&&(style.yMin!==null&&style.yMin>0||style.yMax!==null&&style.yMax<0))fail('柱形图'+axisName+'必须包含零基线。');
    }
    var colors = x.categoryColors || cats.map(function(_,i) { return PALETTE[i % PALETTE.length]; });
    if (!Array.isArray(colors) || colors.length !== cats.length) fail('类别颜色数量必须与类别一致。');
    colors = colors.map(function(c,i) { return color(c,PALETTE[i % PALETTE.length]); });
    var model={schema:1,type:x.type,title:textValue(x.title,'',240,'标题'),categories:cats,series:series,categoryColors:colors,style:style,source:textValue(x.source,'',1000,'来源')};
    if(x.type==='bar')model.orientation=orientation;
    return model;
  }
  function chartRoot() { return document.querySelector('#deck.slides-offset'); }
  function hostById(id) { var root=chartRoot();return root?Array.from(root.querySelectorAll('[data-sm-chart]')).find(function(el) { return el.getAttribute('data-sm-chart') === id; }) || null:null; }
  function modelNode(host) { return host.querySelector(':scope > script[data-sm-chart-model]'); }
  function readModel(host) { var n = modelNode(host); if (!n) fail('图表缺少内嵌数据模型。'); return validate(n.textContent); }
  function node(name, attrs, parent, value) { var el = document.createElementNS(NS,name); Object.keys(attrs || {}).forEach(function(k) { el.setAttribute(k,String(attrs[k])); }); if (value !== undefined) el.textContent = value; if (parent) parent.appendChild(el); return el; }
  function fmt(v, s) { return new Intl.NumberFormat('zh-CN',{minimumFractionDigits:s.decimals,maximumFractionDigits:s.decimals}).format(Object.is(v,-0)?0:v); }
  function roughWidth(str, size) { return Array.from(str).reduce(function(n,c) { return n + (/[^\u0000-\u00ff]/.test(c) ? 1 : 0.57); },0) * size; }
  function lines(str, width, size) { var out=[],line=''; Array.from(str).forEach(function(c) { if (line && roughWidth(line+c,size)>width) {out.push(line); line='';} line+=c; }); if (line) out.push(line); return out.length?out:['']; }
  function label(svg, str, x, y, attrs) { return node('text',Object.assign({x:x,y:y},attrs||{}),svg,str); }
  function wrapped(svg,str,x,y,width,size,anchor,colorValue) { var rows=lines(str,width,size); var t=node('text',{x:x,y:y,'text-anchor':anchor||'start','font-size':size,fill:colorValue||'currentColor'},svg); rows.forEach(function(row,i) {node('tspan',{x:x,dy:i?size*1.2:0},t,row);}); return rows.length*size*1.2; }
  function niceDomain(values) { var lo=Math.min(0,...values),hi=Math.max(0,...values); if(lo===hi) hi=lo+1; var rough=(hi-lo)/4,power=Math.pow(10,Math.floor(Math.log10(rough))),step=[1,2,2.5,5,10].map(function(k){return k*power;}).find(function(v){return v>=rough;}); return {lo:Math.floor(lo/step)*step,hi:Math.ceil(hi/step)*step,step:step}; }
  function horizontalBar(svg,m,W,H,top,d) {
    var s=m.style,f=s.fontSize,all=m.series.flatMap(function(a){return a.values;});
    var categoryWidth=s.showAxes?Math.min(W*.28,Math.max(f,...m.categories.map(function(c){return roughWidth(c,f);}))):0;
    var negativeSpace=s.showValues?Math.max(0,...all.filter(function(v){return v<0;}).map(function(v){return roughWidth(fmt(v,s),f)+8;})):0;
    var positiveSpace=s.showValues?Math.max(0,...all.filter(function(v){return v>=0;}).map(function(v){return roughWidth(fmt(v,s),f)+8;})):0;
    var leftTick=s.showAxes?roughWidth(fmt(d.lo,s),f)/2:0,rightTick=s.showAxes?roughWidth(fmt(d.hi,s),f)/2:0;
    var x0=18+categoryWidth+(s.showAxes?12:0)+Math.max(negativeSpace,leftTick),x1=W-18-Math.max(positiveSpace,rightTick);
    var y0=top+12,y1=H-(s.showAxes?f*1.2+22:24),rowHeight=(y1-y0)/m.categories.length;
    var group=rowHeight*(1-s.barGap),slot=group/m.series.length;
    if(y1-y0<90||x1-x0<100)fail('图表空间不足，无法保持当前字号；请增大对象或调小字号。');
    if(slot<2||s.showValues&&slot<f*1.2)fail('横向柱形数值行高不足，无法保持 '+f+'px；请增加图表高度、减少类别或系列、调小字号或关闭数值。');
    if(s.showAxes&&m.categories.some(function(c){return lines(c,categoryWidth,f).length*f*1.2>rowHeight-8||Array.from(c).some(function(ch){return roughWidth(ch,f)>categoryWidth;});}))fail('类别文字空间不足，无法保持 '+f+'px；请增大图表、减少类别或调小字号。');
    var x=function(v){return x0+(v-d.lo)/(d.hi-d.lo)*(x1-x0);},zero=x(0),ticks=[];
    for(var n=Math.ceil(d.lo/d.step-1e-9),last=Math.floor(d.hi/d.step+1e-9);n<=last&&ticks.length<20;n++)ticks.push(n*d.step);
    if(s.showAxes){
      if(ticks.some(function(v,i){return i>0&&x(v)-x(ticks[i-1])<(roughWidth(fmt(v,s),f)+roughWidth(fmt(ticks[i-1],s),f))/2+8;}))fail('横向数值轴刻度空间不足，无法保持 '+f+'px；请增加图表宽度或调小字号。');
      ticks.forEach(function(v){var xx=x(v);node('line',{x1:xx,x2:xx,y1:y0,y2:y1,stroke:s.gridColor,'stroke-width':1},svg);label(svg,fmt(v,s),xx,y1+f+9,{'text-anchor':'middle','font-size':f,fill:s.textColor,'data-chart-axis-label':true,'data-axis-value':v});});
      m.categories.forEach(function(c,i){var center=y0+(i+.5)*rowHeight,rows=lines(c,categoryWidth,f);wrapped(svg,c,x0-Math.max(negativeSpace,leftTick)-12,center-(rows.length-1)*f*.6+f*.34,categoryWidth,f,'end',s.textColor);svg.lastChild.setAttribute('data-chart-category-label',i);svg.lastChild.setAttribute('data-category-center-y',center);});
    }
    node('line',{x1:zero,x2:zero,y1:y0,y2:y1,stroke:s.textColor,'stroke-width':1.5,'data-chart-zero-line':true},svg);
    var plot=node('g',{'data-sm-chart-plot':'true','data-chart-orientation':'horizontal','data-plot-left':x0,'data-plot-right':x1,'data-plot-top':y0,'data-plot-bottom':y1,'data-zero-x':zero,'data-category-row-height':rowHeight},svg);
    m.categories.forEach(function(c,i){
      var center=y0+(i+.5)*rowHeight,row=node('g',{'data-chart-category-row':i,'data-category-index':i,'data-category-name':c,'data-category-center-y':center},plot);
      m.series.forEach(function(ser,si){var value=ser.values[i],end=x(value),cy=y0+i*rowHeight+(rowHeight-group)/2+(si+.5)*slot;node('rect',{x:Math.min(end,zero),y:cy-slot/2+1,width:Math.abs(end-zero),height:slot-2,fill:ser.color,'data-series-index':si,'data-category-index':i,'data-value':value},row);if(s.showValues)label(row,fmt(value,s),value<0?end-7:end+7,cy+f*.34,{'font-size':f,'text-anchor':value<0?'end':'start',fill:s.textColor,'data-value-label':si+':'+i,'data-series-index':si,'data-category-index':i,'data-value':value});});
    });
  }
  function cartesian(svg,m,W,H,top) {
    var s=m.style, f=s.fontSize, all=m.series.flatMap(function(a){return a.values;}), d=niceDomain(all);
    if(s.yMin!==null)d.lo=s.yMin;if(s.yMax!==null)d.hi=s.yMax;
    if(d.lo>=d.hi)fail((m.type==='bar'&&m.orientation==='horizontal'?'横向数值轴':'纵轴')+'范围无效；请同时设置合适上下界或恢复自动。');
    var spacing=(d.hi-d.lo)/4,power=Math.pow(10,Math.floor(Math.log10(spacing)));d.step=[1,2,2.5,5,10].map(function(k){return k*power;}).find(function(v){return v>=spacing;});
    if(m.type==='bar'&&m.orientation==='horizontal'){horizontalBar(svg,m,W,H,top,d);return;}
    var yText=[d.lo,d.hi].map(function(v){return fmt(v,s);});
    var left=s.showAxes?Math.max(48,...yText.map(function(t){return roughWidth(t,f)+20;})):26;
    var right=28,catWidth=(W-left-right)/m.categories.length;
    if(s.showAxes&&m.categories.some(function(c){return Array.from(c).some(function(ch){return roughWidth(ch,f)>catWidth-8;});}))fail('类别文字空间不足，无法保持 '+f+'px；请增大图表、减少类别或调小字号。');
    var maxRows=Math.max(...m.categories.map(function(c){return lines(c,catWidth-8,f).length;}));
    var negativeValueSpace=s.showValues&&m.type==='bar'&&d.lo<0?f+8:0;
    var bottom=(s.showAxes?maxRows*f*1.2+22:24)+negativeValueSpace;
    var valueSpace=s.showValues?f+12+(m.type==='line'?(m.series.length-1)*f*1.25:0):12;
    var x0=left,x1=W-right,y0=top+valueSpace,y1=H-bottom;
    if(y1-y0<90||x1-x0<100)fail('图表空间不足，无法保持当前字号；请增大对象或调小字号。');
    var y=function(v){return y1-(v-d.lo)/(d.hi-d.lo)*(y1-y0);};
    var zero=y(0),ticks=[];for(var v=d.lo,n=0;v<=d.hi+d.step*.001&&n<20;v+=d.step,n++)ticks.push(v);
    if(Math.abs(ticks[ticks.length-1]-d.hi)>d.step*.001)ticks.push(d.hi);
    if(s.showAxes){
      if(ticks.some(function(v,i){return i>0&&Math.abs(y(v)-y(ticks[i-1]))<f*1.15;}))fail('纵轴刻度空间不足，无法保持 '+f+'px；请增加图表高度或调小字号。');
      ticks.forEach(function(v){var yy=y(v);node('line',{x1:x0,x2:x1,y1:yy,y2:yy,stroke:s.gridColor,'stroke-width':v===0?1.5:1},svg);label(svg,fmt(v,s),x0-10,yy+f*.34,{'text-anchor':'end','font-size':f,fill:s.textColor,'data-chart-axis-label':true});});
      m.categories.forEach(function(c,i){var height=wrapped(svg,c,x0+(i+.5)*catWidth,y1+negativeValueSpace+f+9,catWidth-8,f,'middle',s.textColor);svg.lastChild.setAttribute('data-chart-category-label',i);});
    }else if(d.lo<=0&&d.hi>=0)node('line',{x1:x0,x2:x1,y1:zero,y2:zero,stroke:s.gridColor,'stroke-width':1},svg);
    var plot=node('g',{'data-sm-chart-plot':'true'},svg);
    if(m.type==='bar'){
      var group=catWidth*(1-s.barGap),bw=group/m.series.length;
      if(s.showValues&&all.some(function(value){return roughWidth(fmt(value,s),f)>bw-4;}))fail('柱形数值空间不足，无法保持 '+f+'px；请增大图表、减少系列、调小字号或关闭数值。');
      m.series.forEach(function(ser,si){ser.values.forEach(function(value,i){var xx=x0+i*catWidth+(catWidth-group)/2+si*bw,yy=y(value),height=Math.abs(yy-zero);node('rect',{x:xx+1,y:Math.min(yy,zero),width:Math.max(1,bw-2),height:height,fill:ser.color,'data-series-index':si,'data-category-index':i,'data-value':value},plot);if(s.showValues)label(svg,fmt(value,s),xx+bw/2,value<0?yy+f+3:yy-7,{'font-size':f,'text-anchor':'middle',fill:s.textColor,'data-value-label':si+':'+i});});});
    }else{
      if(s.showValues&&all.some(function(value){return roughWidth(fmt(value,s),f)>catWidth-8;}))fail('折线数值空间不足，无法保持 '+f+'px；请增大图表、减少类别、调小字号或关闭数值。');
      var placed=[];
      m.series.forEach(function(ser,si){var pts=ser.values.map(function(value,i){return[x0+(i+.5)*catWidth,y(value)];});node('polyline',{points:pts.map(function(p){return p.join(',');}).join(' '),fill:'none',stroke:ser.color,'stroke-width':s.lineWidth,'stroke-linejoin':'round','stroke-linecap':'round','data-series-index':si},plot);pts.forEach(function(p,i){node('circle',{cx:p[0],cy:p[1],r:Math.max(3,s.lineWidth+1),fill:ser.color,'data-series-index':si,'data-category-index':i,'data-value':ser.values[i]},plot);if(!s.showValues)return;var valueText=fmt(ser.values[i],s),width=roughWidth(valueText,f),candidates=[];for(var step=0;step<=m.series.length;step++){candidates.push(p[1]-10-step*f*1.25);candidates.push(p[1]+f+10+step*f*1.25);}var chosen=candidates.find(function(yy){var b={left:p[0]-width/2-3,right:p[0]+width/2+3,top:yy-f,bottom:yy+3};return b.top>=top&&b.bottom<=H-bottom+f*.2&&!placed.some(function(q){return b.left<q.right&&b.right>q.left&&b.top<q.bottom&&b.bottom>q.top;});});if(chosen===undefined)fail('折线数值标签空间不足，无法保持 '+f+'px；请增加图表高度、调小字号或关闭数值。');placed.push({left:p[0]-width/2-3,right:p[0]+width/2+3,top:chosen-f,bottom:chosen+3});if(Math.abs(chosen-(p[1]-10))>f*.5)node('line',{x1:p[0],x2:p[0],y1:p[1],y2:chosen>p[1]?chosen-f:chosen+3,stroke:ser.color,'stroke-width':1,opacity:.55},svg);label(svg,valueText,p[0],chosen,{'font-size':f,'text-anchor':'middle',fill:ser.color,'data-value-label':si+':'+i});});});
    }
  }
  function donut(svg,m,W,H,top) {
    var s=m.style,values=m.series[0].values,total=values.reduce(function(a,b){return a+b;},0);
    var legendW=s.showLegend?Math.min(W*.45,390):0,cx=(W-legendW)/2,cy=top+(H-top)/2;
    var r=Math.min((W-legendW)*.36,(H-top)*.38),inner=r*s.donutHole;
    if(r<36)fail('图表空间不足，请增大对象或调小字号。');
    var totalText=total?fmt(total,s):'0',unitText=total?(s.unit||'总计'):'总计 · 无占比';
    if(Math.hypot(roughWidth(totalText,s.titleSize)/2,s.titleSize*.85)>inner-5||Math.hypot(roughWidth(unitText,s.fontSize)/2,s.fontSize*1.7)>inner-5)fail('环形中心文字空间不足，无法保持当前字号；请增大图表或内径，或调小字号。');
    var start=-Math.PI/2;
    if(total===0)node('circle',{cx:cx,cy:cy,r:(r+inner)/2,fill:'none',stroke:s.gridColor,'stroke-width':r-inner},svg);
    values.forEach(function(value,i){if(!value||!total)return;var angle=value/total*Math.PI*2,end=start+angle;var p=function(rad,rr){return[cx+Math.cos(rad)*rr,cy+Math.sin(rad)*rr];};var a=p(start,r),b=p(end,r),c=p(end,inner),d=p(start,inner);if(angle>=Math.PI*2-1e-9)node('circle',{cx:cx,cy:cy,r:(r+inner)/2,fill:'none',stroke:m.categoryColors[i],'stroke-width':r-inner,'data-category-index':i,'data-value':value},svg);else node('path',{d:'M '+a.join(' ')+' A '+r+' '+r+' 0 '+(angle>Math.PI?1:0)+' 1 '+b.join(' ')+' L '+c.join(' ')+' A '+inner+' '+inner+' 0 '+(angle>Math.PI?1:0)+' 0 '+d.join(' ')+' Z',fill:m.categoryColors[i],'data-category-index':i,'data-value':value},svg);if(s.showValues&&!s.showLegend){var valueText=(value/total*100).toFixed(1)+'%',midRadius=(r+inner)/2;if(r-inner<s.fontSize*1.3||roughWidth(valueText,s.fontSize)+6>angle*midRadius*.85)fail('环形数值空间不足，无法保持 '+s.fontSize+'px；请开启图例、增大图表或调小字号。');var pos=p(start+angle/2,midRadius);label(svg,valueText,pos[0],pos[1]+s.fontSize*.32,{'font-size':s.fontSize,'text-anchor':'middle',fill:'#ffffff','data-value-label':'0:'+i});}start=end;});
    label(svg,totalText,cx,cy,{'text-anchor':'middle','font-size':s.titleSize,fill:s.textColor,'font-weight':'700','data-chart-total':true});
    label(svg,unitText,cx,cy+s.fontSize*1.5,{'text-anchor':'middle','font-size':s.fontSize,fill:s.textColor,'data-chart-unit':true});
    if(s.showLegend){
      var fs=s.legendSize,available=legendW-30,iconSpace=fs+8;
      if(available-iconSpace<fs)fail('环形图例空间不足，无法保持 '+fs+'px；请增大图表或调小图例字号。');
      var rows=m.categories.map(function(c,i){var valueText=s.showValues?fmt(values[i],s)+(total?' · '+(values[i]/total*100).toFixed(1)+'%':''):'';var valueW=roughWidth(valueText,fs),nameW=available-iconSpace-(valueText?valueW+12:0),stacked=!!valueText&&nameW<fs*3;if(stacked)nameW=available-iconSpace;if(valueText&&valueW>available-iconSpace)fail('环形图例数值空间不足，无法保持 '+fs+'px；请增大图表、减少小数位或调小图例字号。');var textRows=lines(c,nameW,fs);if(Array.from(c).some(function(ch){return roughWidth(ch,fs)>nameW;}))fail('环形图例类别空间不足，无法保持 '+fs+'px；请增大图表或调小图例字号。');return{name:c,nameW:nameW,valueText:valueText,stacked:stacked,height:(textRows.length+(stacked?1:0))*fs*1.2+fs*.45};});
      var totalHeight=rows.reduce(function(n,row){return n+row.height;},0);if(totalHeight>H-top-20)fail('环形图例高度不足，无法保持 '+fs+'px；请增大图表、减少类别或调小图例字号。');
      var yy=top+(H-top-totalHeight)/2+fs;rows.forEach(function(row,i){var xx=W-legendW+12;node('rect',{x:xx,y:yy-fs*.75,width:fs*.65,height:fs*.65,rx:2,fill:m.categoryColors[i]},svg);var used=wrapped(svg,row.name,xx+iconSpace,yy,row.nameW,fs,'start',s.textColor);svg.lastChild.setAttribute('data-chart-legend-label',i);if(row.valueText)label(svg,row.valueText,row.stacked?xx+iconSpace:W-18,row.stacked?yy+used:yy,{'font-size':fs,'text-anchor':row.stacked?'start':'end',fill:s.textColor,'data-chart-legend-value':i});yy+=row.height;});
    }
  }
  function draw(host,m) {
    var W=host.clientWidth,H=host.clientHeight,s=m.style;
    if(W<120||H<120)fail('图表空间不足；请显示页面，并为图表设置至少 120px 的宽度和高度。');
    var svg=node('svg',{xmlns:NS,viewBox:'0 0 '+W+' '+H,width:'100%',height:'100%',role:'img','aria-label':m.title||'可编辑图表',style:'display:block;overflow:visible'});
    svg.style.fontFamily=s.fontFamily;
    node('title',{},svg,m.title||'图表');
    node('desc',{},svg,m.series.map(function(a){return a.name+'：'+m.categories.map(function(c,i){return c+' '+a.values[i]+s.unit;}).join('；');}).join('。'));
    node('rect',{x:0,y:0,width:W,height:H,fill:s.background},svg);
    var top=18;
    if(m.title){var titleRows=wrapped(svg,m.title,18,top+s.titleSize,W-36,s.titleSize,'start',s.textColor);top+=titleRows+14;}
    if(m.type!=='donut'&&s.showLegend){var x=18,y=top+s.legendSize,rowHeight=s.legendSize*1.2; m.series.forEach(function(ser,i){var width=Math.min(W-36,roughWidth(ser.name,s.legendSize)+32);if(x+width>W-18&&x>18){x=18;y+=rowHeight+8;rowHeight=s.legendSize*1.2;}if(width-24<s.legendSize)fail('图例空间不足，无法保持当前字号；请增大图表或调小字号。');node('rect',{x:x,y:y-s.legendSize*.7,width:12,height:12,rx:2,fill:ser.color},svg);var height=wrapped(svg,ser.name,x+19,y,width-24,s.legendSize,'start',s.textColor);svg.lastChild.setAttribute('data-chart-legend-label',i);rowHeight=Math.max(rowHeight,height);x+=width;});top=y-s.legendSize+rowHeight+12;}
    if(m.type!=='donut'&&s.unit){label(svg,s.unit,W-20,top+s.fontSize,{'font-size':s.fontSize,'text-anchor':'end',fill:s.textColor,'data-chart-unit':true});top+=s.fontSize+12;}
    if(m.type==='donut')donut(svg,m,W,H,top);else cartesian(svg,m,W,H,top);
    var old=host.querySelector(':scope > [data-sm-chart-output]');var output=document.createElement('div');output.setAttribute('data-sm-chart-output','');output.className='sm-chart-output';output.appendChild(svg);if(old)old.replaceWith(output);else host.appendChild(output);
    host.classList.add('sm-chart');host.removeAttribute('data-sm-chart-error');
    dimensions.set(host,[host.clientWidth,host.clientHeight]);rendered.set(host,modelNode(host).textContent);
  }
  function render(host) {
    if(typeof host==='string')host=hostById(host);if(!host)return false;
    if(observer)observer.observe(host);
    try {var m=readModel(host);draw(host,m);return true;}
    catch(e){host.setAttribute('data-sm-chart-error',e.message);var old=host.querySelector(':scope > [data-sm-chart-output]');var p=document.createElement('p');p.className='sm-chart-error';p.setAttribute('data-sm-chart-output','');p.textContent='图表未绘制：'+e.message;if(old)old.replaceWith(p);else host.appendChild(p);return false;}
  }
  function refreshAll() { var root=chartRoot();if(!root)return;root.querySelectorAll('[data-sm-chart]').forEach(function(host){var n=modelNode(host);if(n&&(!rendered.has(host)||rendered.get(host)!==n.textContent))render(host);});if(activeId&&!hostById(activeId))closeEditor(); }
  function references(id) { var root=chartRoot();return root?Array.from(root.querySelectorAll('[data-chart-ref]')).filter(function(el){return el.getAttribute('data-chart-ref')===id;}):[]; }
  function dataSignature(m) { return json({categories:m.categories,series:m.series.map(function(s){return {id:s.id,name:s.name,values:s.values};}),unit:m.style.unit,source:m.source}); }
  function reviewPending(id) { return references(id).some(function(el){return el.getAttribute('data-sm-review-required')==='true';}); }
  function reviewCount(id) { return references(id).filter(function(el){return el.getAttribute('data-sm-review-required')==='true';}).length; }
  function reviewMessage(id) { return '数据已变更，'+reviewCount(id)+' 处关联标题或说明需复核。图表已更新；图外文字、读数及跨图共用指标须逐项复核。'; }
  function updateReviewButton() { var b=document.getElementById('smChartMarkReviewed');if(!b)return;var n=activeId?reviewCount(activeId):0;b.disabled=!n;b.textContent='已复核关联说明'+(n?'（'+n+' 处）':''); }
  function applyModel(id,input,options) {
    var host=typeof id==='string'?hostById(id):id;if(!host)fail('图表已不存在，请重新选择。');
    var normalized=validate(input),previous=readModel(host),before=json(previous),after=json(normalized);
    if(before===after)return normalized;
    var n=modelNode(host),old=n.textContent;n.textContent=after;
    try {draw(host,normalized);}catch(e){n.textContent=old;draw(host,validate(old));throw e;}
    var chartId=host.getAttribute('data-sm-chart'), dataChanged=dataSignature(previous)!==dataSignature(normalized);
    if(dataChanged)references(chartId).forEach(function(el){el.setAttribute('data-sm-review-required','true');});
    var detail={chartId:chartId,before:before,after:after,model:clone(normalized),dataChanged:dataChanged,reviewRequired:reviewPending(chartId)};
    if(!options||options.notify!==false)document.dispatchEvent(new CustomEvent('sm:chart-commit',{detail:detail}));
    document.dispatchEvent(new CustomEvent('sm:chart-updated',{detail:detail}));
    if(activeId===detail.chartId&&panel&&!panel.hidden){draft=clone(normalized);fillForm();}
    return normalized;
  }
  function elt(tag,attrs,parent,content) {var e=document.createElement(tag);Object.keys(attrs||{}).forEach(function(k){if(k==='class')e.className=attrs[k];else if(k==='checked')e.checked=attrs[k];else e.setAttribute(k,attrs[k]);});if(content!==undefined)e.textContent=content;if(parent)parent.appendChild(e);return e;}
  function field(parent,labelText,key,type,value,extra) {var l=elt('label',{class:'sm-chart-field'},parent);elt('span',{},l,labelText);var input=elt('input',Object.assign({type:type,'data-chart-field':key},extra||{}),l);if(type==='checkbox')input.checked=!!value;else input.value=value;return input;}
  function fieldSelect(parent,labelText,key,value,choices) {var l=elt('label',{class:'sm-chart-field'},parent);elt('span',{},l,labelText);var select=elt('select',{'data-chart-field':key},l);choices.forEach(function(c){elt('option',{value:c[0]},select,c[1]);});select.value=value;return select;}
  function initPanel() {
    var old=document.getElementById('smChartPanel');if(old)old.remove();
    panel=elt('aside',{id:'smChartPanel',class:'sm-chart-panel','data-sm-editor-chrome':'','aria-label':'图表编辑面板'},document.body);panel.hidden=true;
    var head=elt('header',{class:'sm-chart-panel-head'},panel);elt('strong',{},head,'图表编辑');var close=elt('button',{type:'button',id:'smChartClose','aria-label':'关闭图表编辑'},head,'×');close.addEventListener('click',closeEditor);
    elt('div',{id:'smChartForm',class:'sm-chart-form'},panel);
    var foot=elt('footer',{class:'sm-chart-panel-foot'},panel);elt('div',{id:'smChartStatus',role:'status','aria-live':'polite'},foot,'');
    var reviewed=elt('button',{type:'button',id:'smChartMarkReviewed'},foot,'已复核关联说明');reviewed.disabled=true;
    reviewed.addEventListener('click',function(){try{var targets=references(activeId).filter(function(el){return el.getAttribute('data-sm-review-required')==='true';});if(!targets.length)return;if(!window.SlideMasterEditable||!window.SlideMasterEditable.commitAttributes)fail('页面编辑器尚未就绪，关联说明仍保留待复核标记。');var changes=targets.map(function(el){var id=el.getAttribute('data-sm-style-id');if(!id){id='chart-note-'+Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,9);el.setAttribute('data-sm-style-id',id);}return {selector:'#deck.slides-offset [data-sm-style-id="'+CSS.escape(id)+'"]',before:{'data-sm-review-required':'true'},after:{'data-sm-review-required':null}};});window.SlideMasterEditable.commitAttributes(changes);updateReviewButton();setStatus('已记录人工复核；可撤销。',false);}catch(e){setStatus(e.message,true);}});
    var apply=elt('button',{type:'button',id:'smChartApply',class:'sm-chart-primary'},foot,'应用图表');apply.addEventListener('click',function(){try{var next=collectForm();applyModel(activeId,next);setStatus(reviewPending(activeId)?reviewMessage(activeId):'已应用；可撤销，保存 HTML 后随文件保留。',reviewPending(activeId));}catch(e){setStatus(e.message,true);}});
    panel.addEventListener('keydown',function(e){if(e.key==='Escape'){e.preventDefault();closeEditor();}e.stopPropagation();});
    panel.addEventListener('pointerdown',function(e){e.stopPropagation();});
  }
  function setStatus(message,error) {var s=document.getElementById('smChartStatus');if(s){s.textContent=message;s.classList.toggle('is-error',!!error);}}
  function collectForm() {
    var next=clone(draft), fields=panel.querySelectorAll('[data-chart-field]');
    fields.forEach(function(input){var key=input.getAttribute('data-chart-field'),value=input.type==='checkbox'?input.checked:input.type==='number'?(input.value.trim()===''?null:Number(input.value)):input.value;if(key.startsWith('style.'))next.style[key.slice(6)]=value;else next[key]=value;});
    if(panel.querySelector('[data-chart-transparent]').checked)next.style.background='transparent';
    next.categories=Array.from(panel.querySelectorAll('[data-chart-category]')).map(function(input){return input.value;});
    next.categoryColors=Array.from(panel.querySelectorAll('[data-chart-category-color]')).map(function(input){return input.value;});
    next.series.forEach(function(ser,i){ser.name=panel.querySelector('[data-chart-series-name="'+i+'"]').value;ser.color=panel.querySelector('[data-chart-series-color="'+i+'"]').value;ser.values=Array.from(panel.querySelectorAll('[data-chart-value-series="'+i+'"]')).map(function(input){return input.value.trim()===''?null:Number(input.value);});});
    return next;
  }
  function fillForm() {
    var form=document.getElementById('smChartForm');form.replaceChildren();
    field(form,'标题','title','text',draft.title,{maxlength:240});
    var grid=elt('div',{class:'sm-chart-grid'},form);
    var typeSelect=fieldSelect(grid,'图表类型','type',draft.type,[['bar','分组柱形图'],['line','折线图'],['donut','环形图']]);
    var orientationSelect=fieldSelect(grid,'柱形方向','orientation',draft.orientation||'vertical',[['vertical','纵向（竖柱）'],['horizontal','横向（条形）']]);
    field(grid,'数值单位','style.unit','text',draft.style.unit,{maxlength:32});
    field(form,'来源说明','source','text',draft.source,{maxlength:1000});
    var style=elt('details',{open:''},form);elt('summary',{},style,'文字与图形样式');var styles=elt('div',{class:'sm-chart-grid'},style);
    field(styles,'字体','style.fontFamily','text',draft.style.fontFamily,{list:'smChartFonts'});var fonts=elt('datalist',{id:'smChartFonts'},style);['Microsoft YaHei, Arial, sans-serif','Arial, sans-serif','SimSun, serif','Georgia, serif','Noto Sans CJK SC, sans-serif'].forEach(function(f){elt('option',{value:f},fonts);});
    field(styles,'标题字号','style.titleSize','number',draft.style.titleSize,{min:8,max:96});
    field(styles,'标签字号','style.fontSize','number',draft.style.fontSize,{min:8,max:72});
    field(styles,'图例字号','style.legendSize','number',draft.style.legendSize,{min:8,max:64});
    field(styles,'文字颜色','style.textColor','color',draft.style.textColor);
    field(styles,'背景颜色','style.background','color',draft.style.background==='transparent'?'#ffffff':draft.style.background);
    var transparent=elt('label',{class:'sm-chart-field'},styles);elt('span',{},transparent,'背景透明');var ti=elt('input',{type:'checkbox','data-chart-transparent':'','aria-label':'背景透明'},transparent);ti.checked=draft.style.background==='transparent';
    field(styles,'网格颜色','style.gridColor','color',draft.style.gridColor);
    field(styles,'小数位数','style.decimals','number',draft.style.decimals,{min:0,max:6,step:1});
    var axisMin=field(styles,'纵轴下界（空为自动）','style.yMin','number',draft.style.yMin===null?'':draft.style.yMin,{step:'any',placeholder:'自动'});
    var axisMax=field(styles,'纵轴上界（空为自动）','style.yMax','number',draft.style.yMax===null?'':draft.style.yMax,{step:'any',placeholder:'自动'});
    function axisFields(){orientationSelect.disabled=typeSelect.value!=='bar';var name=typeSelect.value==='bar'&&orientationSelect.value==='horizontal'?'横向数值轴':'纵轴';axisMin.parentNode.querySelector('span').textContent=name+'下界（空为自动）';axisMax.parentNode.querySelector('span').textContent=name+'上界（空为自动）';}
    typeSelect.addEventListener('change',axisFields);orientationSelect.addEventListener('change',axisFields);axisFields();
    field(styles,'折线宽度','style.lineWidth','number',draft.style.lineWidth,{min:1,max:12,step:0.5});
    field(styles,'柱间距比例','style.barGap','number',draft.style.barGap,{min:0,max:0.75,step:0.05});
    field(styles,'环形内径比例','style.donutHole','number',draft.style.donutHole,{min:0.2,max:0.85,step:0.05});
    var checks=elt('div',{class:'sm-chart-checks'},style);field(checks,'显示图例','style.showLegend','checkbox',draft.style.showLegend);field(checks,'显示坐标轴','style.showAxes','checkbox',draft.style.showAxes);field(checks,'显示数值','style.showValues','checkbox',draft.style.showValues);
    var data=elt('section',{class:'sm-chart-data'},form);elt('h3',{},data,'数据与配色');
    draft.series.forEach(function(ser,i){var line=elt('div',{class:'sm-chart-series'},data);var name=elt('input',{type:'text','data-chart-series-name':i,'aria-label':'系列 '+(i+1)+' 名称'},line);name.value=ser.name;var c=elt('input',{type:'color','data-chart-series-color':i,'aria-label':'系列 '+(i+1)+' 颜色'},line);c.value=ser.color;var rm=elt('button',{type:'button','data-chart-remove-series':i,'aria-label':'删除系列 '+(i+1)},line,'删除');rm.disabled=draft.series.length===1;rm.addEventListener('click',function(){draft=collectForm();draft.series.splice(i,1);fillForm();setStatus('尚未应用；确认后点击应用图表。',false);});});
    var tableWrap=elt('div',{class:'sm-chart-table-wrap'},data),table=elt('table',{},tableWrap),tr=elt('tr',{},elt('thead',{},table));elt('th',{},tr,'类别');elt('th',{},tr,'环形颜色');draft.series.forEach(function(ser,i){elt('th',{},tr,'系列 '+(i+1));});elt('th',{},tr,'');var body=elt('tbody',{},table);
    draft.categories.forEach(function(cat,ci){var row=elt('tr',{},body),c=elt('input',{type:'text','data-chart-category':ci,'aria-label':'类别 '+(ci+1)},elt('td',{},row));c.value=cat;var cc=elt('input',{type:'color','data-chart-category-color':ci,'aria-label':'类别 '+(ci+1)+' 颜色'},elt('td',{},row));cc.value=draft.categoryColors[ci];draft.series.forEach(function(ser,si){var inp=elt('input',{type:'number',step:'any','data-chart-value-series':si,'data-chart-value-category':ci,'aria-label':ser.name+' / '+cat},elt('td',{},row));inp.value=ser.values[ci]===null?'':ser.values[ci];});var del=elt('button',{type:'button','data-chart-remove-category':ci,'aria-label':'删除类别 '+(ci+1)},elt('td',{},row),'×');del.disabled=draft.categories.length===1;del.addEventListener('click',function(){draft=collectForm();draft.categories.splice(ci,1);draft.categoryColors.splice(ci,1);draft.series.forEach(function(s){s.values.splice(ci,1);});fillForm();setStatus('尚未应用；确认后点击应用图表。',false);});});
    var actions=elt('div',{class:'sm-chart-data-actions'},data);var addCat=elt('button',{type:'button',id:'smChartAddCategory'},actions,'添加类别');addCat.disabled=draft.categories.length>=24;addCat.addEventListener('click',function(){draft=collectForm();draft.categories.push('新类别 '+(draft.categories.length+1));draft.categoryColors.push(PALETTE[(draft.categories.length-1)%PALETTE.length]);draft.series.forEach(function(s){s.values.push(0);});fillForm();setStatus('尚未应用；确认后点击应用图表。',false);});var addSeries=elt('button',{type:'button',id:'smChartAddSeries'},actions,'添加系列');addSeries.disabled=draft.series.length>=6;addSeries.addEventListener('click',function(){draft=collectForm();draft.series.push({id:'series-'+Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,6),name:'系列 '+(draft.series.length+1),color:PALETTE[draft.series.length%PALETTE.length],values:draft.categories.map(function(){return 0;})});fillForm();setStatus('尚未应用；确认后点击应用图表。',false);});
    elt('p',{class:'sm-chart-help'},data,'柱形与折线按系列配色；环形按类别配色。修改数据后点“应用图表”，图形、标签和图例一起更新。');
    updateReviewButton();
  }
  function openEditor(host) {
    if(typeof host==='string')host=hostById(host);if(!host||host.closest('[data-edit-locked="true"]'))return false;
    if(!panel)initPanel();
    try {draft=readModel(host);activeId=host.getAttribute('data-sm-chart');fillForm();panel.hidden=false;setStatus(reviewPending(activeId)?reviewMessage(activeId):'编辑后点击应用图表；改动随保存的 HTML 保留。',reviewPending(activeId));return true;}catch(e){return false;}
  }
  function closeEditor() {if(panel)panel.hidden=true;activeId=null;draft=null;}
  function schedule() {if(raf)return;raf=requestAnimationFrame(function(){raf=0;refreshAll();});}
  function init() {
    initPanel();
    if(window.ResizeObserver) observer=new ResizeObserver(function(entries){entries.forEach(function(entry){var el=entry.target,d=dimensions.get(el);if(el.isConnected&&(!d||Math.abs(d[0]-el.clientWidth)>1||Math.abs(d[1]-el.clientHeight)>1))render(el);});});
    refreshAll();
    var deck=chartRoot();if(!deck)return;
    new MutationObserver(function(records){if(records.some(function(r){return !r.target.closest || !r.target.closest('[data-sm-chart-output]') && Array.from(r.addedNodes).some(function(n){return n.nodeType===1&&(n.matches('[data-sm-chart], [data-sm-chart-model]')||n.querySelector('[data-sm-chart]'));});}))schedule();}).observe(deck,{childList:true,subtree:true});
    document.addEventListener('click',function(e){if(!document.body.classList.contains('deck-edit-mode'))return;if(e.target.closest('[data-sm-editor-chrome],.slide-object-move,.slide-object-resize,.slide-object-resize-edge'))return;var host=e.target.closest('[data-sm-chart]');if(host&&deck.contains(host))openEditor(host);});
    document.addEventListener('sm:edit-mode',function(e){if(!e.detail.active)closeEditor();});
    document.addEventListener('sm:before-export',function(){closeEditor();refreshAll();});
    document.addEventListener('sm:deck-restored',function(){closeEditor();schedule();});
  }
  window.SlideMasterCharts={validate:validate,render:render,refreshAll:refreshAll,applyModel:applyModel,readModel:readModel,openEditor:openEditor,closeEditor:closeEditor};
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
