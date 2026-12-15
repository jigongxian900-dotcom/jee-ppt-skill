const $=s=>document.querySelector(s),all=s=>document.querySelectorAll(s)
const pages=[
 ['城市雨落之后','橙伞下的微缩花园','从远处看花园，再靠近剖面，最后俯看试验区。一把橙伞给了三张图同一个尺度。','先看右边，一把伞的下面是种植层、土壤和蓄水槽。在青屿这个虚构的项目里，整座屋顶遇到一场雨，能暂时留下多少水？'],
 ['30 吨雨水，留下 18 吨','雨停时再读这个数','种植层暂存 15 吨，蓄水层暂存 3 吨，另有 12 吨排出。这是模拟雨停时的状态，不是长期节水率。','假设 1,000 平方米均匀降雨 30 毫米，约有 30 吨水。雨停时有 18 吨仍在屋顶，约占 60%。仅凭蓄水层留下的 3 吨，不能判断它是否已满。'],
 ['先试一块屋顶','把试验缩到 100 平方米','同样的 30 毫米雨，对应 3 吨输入。雨前看空余容量，雨停时算暂存比例，次日检查容量恢复情况。','建议先测试 100 平方米。预期接到的 3 吨是落在试验区的总量，不是承诺全能留住。记录雨前、雨停、次日三个时点，再决定是否扩大。']
]
const modes={master:'整页生图',plate:'无字底板',page:'PPT 实渲',pair:'原案与实渲'}
const dlg=$('dialog'),notes=pages.map(p=>p[3]),comments=['','','']
let ix=0,mode='master',projection='page'
const img=(kind,index)=>'./rain/'+kind+'-'+(index+1)+(kind==='plate'?'.png':'.jpg')
function show(index,view=mode,push=true){
 ix=(index+3)%3;mode=view
 const [title,thought,caption]=pages[ix],pair=mode==='pair',first=pair?'master':mode
 const special={
  master:ix===0?['先定整张画面','上屏文字和花园剖面一起生成。切到无字底板，看哪些内容会在 PowerPoint 里重做。']:[thought,caption],
  pair:['看构图，也看区别',ix===1?'左图为原案，右图按 15、3、12 吨重绘了原生圆环。小屏上下排列。字形、细节和底图纹理有差异。':'左图为生成原案，右图为可编辑稿实渲。小屏上下排列。比对标题、光影和橙伞的位置，细看两种字形的差别。'],
  plate:['留下可换的画面','从这页带字原案移除文字和图形，保留无字底板。花园、橙伞及光影是同一张可替换的图，不是可拆分的形状。'],
  page:['回到 PowerPoint',ix===1?'圆环是内嵌工作簿的原生图表，标题、图例、中心 60% 都是独立对象。下面的改稿测试展示实际联动范围。':caption]
 }[mode]
 $('.samples').classList.toggle('pair',pair);$('.feature').classList.toggle('compare',pair)
 $('.samples figure:nth-child(2)').hidden=!pair
 $('.first img').src=img(first,ix);$('.first img').alt=modes[first]+'：'+title
 $('.second img').src=img('page',ix);$('.second img').alt='PowerPoint 实渲：'+title
 $('#source').href='./rain/'+first+'-'+(ix+1)+(first==='page'?'.jpg':'.png')
 $('#source').textContent=first==='page'?'实渲 JPG ↗':first==='plate'?'底板 PNG ↗':'原图 PNG ↗'
 $('#mode-tag').textContent='0'+(ix+1)+'　/　'+modes[mode]
 $('#thought').textContent=special[0];$('#explain').textContent=special[1]
 all('.counter').forEach(el=>el.textContent='0'+(ix+1)+' / 03')
 all('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===mode?'true':'false'))
 all('.thumbs a').forEach((a,n)=>n===ix?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'))
 $('#desk-image').src=img('page',ix);$('#desk-image').alt='试讲：'+title
 $('#speaker').value=notes[ix];$('#opinion').value=comments[ix]
 updateDialog()
 if(push)history.replaceState(null,'','#rain/'+(ix+1)+'/'+mode)
}
function updateDialog(){$('.large').src=img(projection,ix);$('.large').alt=pages[ix][0]}
function open(view){projection=view;updateDialog();dlg.showModal()}
function route(){
 if(/^#(?:fold(?:\/[1-6])?|proof)$/.test(location.hash)){location.replace('./fold/'+location.hash);return}
 const match=location.hash.match(/^#rain\/([123])\/(master|plate|page|pair)$/)
 if(match){show(Number(match[1])-1,match[2],false);$('#rain').scrollIntoView({block:'start'})}
}
all('[data-mode]').forEach(b=>b.onclick=()=>show(ix,b.dataset.mode))
all('.thumbs a').forEach((a,i)=>a.onclick=e=>{e.preventDefault();show(i)})
all('.back,.forward').forEach(b=>b.onclick=()=>show(ix+(b.classList.contains('back')?-1:1),mode,!b.closest('#rehearse,dialog')))
all('.first,.enlarge').forEach(b=>b.onclick=()=>open(mode==='pair'?'master':mode))
all('.second,#launch,#talk').forEach(b=>b.onclick=()=>open('page'))
$('.close').onclick=()=>dlg.close()
dlg.addEventListener('close',()=>{if(!location.hash||location.hash.startsWith('#rain/'))history.replaceState(null,'','#rain/'+(ix+1)+'/'+mode)})
$('#speaker').oninput=e=>notes[ix]=e.target.value
$('#opinion').oninput=e=>comments[ix]=e.target.value
$('#export').onclick=()=>{
 const text=pages.map((p,i)=>'## 0'+(i+1)+'　'+p[0]+'\n\n讲稿：'+notes[i]+'\n\n修改意见：'+(comments[i]||'无')).join('\n\n')
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/markdown;charset=utf-8'}));a.download='城市雨落之后-讲稿与意见.md';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)
}
window.addEventListener('hashchange',route)
window.addEventListener('keydown',e=>{
 if(e.metaKey||e.ctrlKey||e.altKey||e.target.closest('textarea,input'))return
 if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return
 if(!dlg.open&&$('.screen').getBoundingClientRect().bottom<0)return
 e.preventDefault();show(ix+(e.key==='ArrowLeft'?-1:1),mode,!dlg.open)
})
let tx,ty
$('.large').addEventListener('touchstart',e=>{tx=e.touches[0].clientX;ty=e.touches[0].clientY},{passive:true})
$('.large').addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-tx,dy=e.changedTouches[0].clientY-ty;if(Math.abs(dx)>55&&Math.abs(dx)>1.5*Math.abs(dy))show(ix+(dx<0?1:-1),mode,false)},{passive:true})
show(0,'master',false);route()
