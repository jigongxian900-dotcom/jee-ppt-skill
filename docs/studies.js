const cases={
 "pear": [
  [
   "开场",
   "不拍视频，它能走吗？",
   "先别急着讲原理。看着这只抬脚的梨，猜猜地上那段黄胶带是用来做什么的。",
   "一只金色毛毡梨穿着红鞋站在蓝色布景里。"
  ],
  [
   "动作",
   "让黄胶带留在原地",
   "固定镜头。每挪动一次，手退出画面，再拍一张。看鞋尖从黄胶带右侧出发，跨过它，落到左边。",
   "三联图，站好、抬脚和落脚，胶带是静止参照。"
  ],
  [
   "练习",
   "同样的照片，谁先走完？",
   "每张只占一帧。12 张照片每秒放 6 张，需要 2 秒；改为每秒 12 张，1 秒就放完。",
   "红皮鞋的特写与两行帧率对比。"
  ]
 ],
 "stage": [
  [
   "票房",
   "多卖 200 张，少赚 1,600 元",
   "售票量从 600 张增至 800 张。票房多了 2,400 元，变动成本却多了 4,000 元。",
   "酒红色幕布前是一张写着 800 的票根。"
  ],
  [
   "结构",
   "八成上座，效果如何？",
   "每格代表 10 席，颜色区分票种和余座。全价票少 160 张、学生票多 360 张，均票价从 108 元降到 84 元。",
   "两组弧形座位标记与两轮账目表。"
  ],
  [
   "拆解",
   "先让票种比例保持不变",
   "按上轮票种比例售出 800 张，可多留 17,600 元；按实际票种结构重算，少留 19,200 元。",
   "结余从 12,800 元，经 30,400 元的假设值，落在 11,200 元。"
  ],
  [
   "试销",
   "25 张，还是 40 张？",
   "按本轮比例新增 10 张全价和 15 张学生票，或净增 40 张学生票，均能补回 1,600 元。前提是有余座、不加场、不挤掉原有购票者，也不多花营销费。",
   "两条结余曲线在新增 25 张和 40 张时分别穿过上轮基线。"
  ]
 ]
}
const slug=document.querySelector('.viewer').id, data=cases[slug]
let view='page'
const q=s=>document.querySelector(s),all=s=>document.querySelectorAll(s),dlg=q('dialog'),tabs=all('.rail a')
let ix=0
function show(n,update=true) {
 ix=(n+data.length)%data.length
 const [name,title,note,description]=data[ix],num=String(ix+1).padStart(2,'0')
 for(const im of [q('#hero'),q('.large')]){
  im.src='./'+view+'-'+(ix+1)+(view==='plate'?'.png':'.jpg')
  im.alt=({page:'PowerPoint 实渲',plate:'无字底板',master:'生图原案'})[view]+' · '+name+'。'+description
 }
 q('#chapter').textContent=num+'  /  '+name
 q('#point').textContent=title;q('#notes').textContent=note
 all('.counter').forEach(item=>item.textContent=num+' / '+String(data.length).padStart(2,'0'))
 tabs.forEach((tab,i)=>i===ix?tab.setAttribute('aria-current','page'):tab.removeAttribute('aria-current'))
 all('[data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===view?'true':'false'))
 if(q('#origin')){q('#origin').href='./'+view+'-'+(ix+1)+(view==='page'?'.jpg':'.png');q('#origin').textContent=(view==='page'?'实渲 JPG':'原图 PNG')+' ↗'}
 if(update)history.replaceState(null,'','#'+slug+'/'+(ix+1)+(view==='page'?'':'/'+view))
}
function route() {
 const m=location.hash.match(new RegExp('^#'+slug+'/([1-'+data.length+'])(?:/(master|plate))?$'))
 if(m){view=slug==='pear'&&m[2]?m[2]:'page';show(Number(m[1])-1,false);if(!dlg.open)q('.viewer').scrollIntoView({block:'start'})}
}
tabs.forEach((tab,i)=>tab.addEventListener('click',e=>{e.preventDefault();show(i);if(window.innerWidth<760)q('.stage').scrollIntoView({block:'start'})}))
all('.prev').forEach(el=>el.onclick=()=>show(ix-1));all('.next').forEach(el=>el.onclick=()=>show(ix+1))
all('.zoom,.open').forEach(el=>el.onclick=()=>dlg.showModal())
q('.close').onclick=()=>dlg.close()
document.addEventListener('keydown',e=>{
 if(e.target.closest('input,textarea,select')||e.metaKey||e.altKey||e.ctrlKey||(!dlg.open&&q('.stage').getBoundingClientRect().bottom<0))return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();show(ix+(e.key==='ArrowRight'?1:-1))}
})
for(const el of [q('.open'),q('.large')]){
 let x,y
 el.addEventListener('touchstart',e=>{x=e.touches[0].clientX;y=e.touches[0].clientY},{passive:true})
 el.addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-x,dy=e.changedTouches[0].clientY-y;if(Math.abs(dx)>50&&Math.abs(dx)>1.6*Math.abs(dy))show(ix+(dx<0?1:-1))},{passive:true})
}
window.addEventListener('hashchange',route); show(0,false);route()
all('[data-view]').forEach(b=>b.onclick=()=>{view=b.dataset.view;show(ix)})
if(slug==='stage'){
  const range=q('#extra')
  const recalc=()=>{
    const n=Number(range.value)
    q('#volume').textContent=n+' 张'
    for(const [k,avg] of [['mix',64],['student',40]]){
      const amount=11200+n*avg,diff=amount-12800
      const pretty=n=>n.toLocaleString('zh-CN')
      q('#'+k).textContent=pretty(amount)+' 元'
      q('#'+k+'-delta').textContent=diff===0?'正好补回':(diff>0?'多出 ':'还差 ')+pretty(Math.abs(diff))+' 元'
    }
    q('#mix-count').textContent='全价 '+n*.4+' 张，学生 '+n*.6+' 张'
  }
  range.addEventListener('input',recalc);recalc()
  all('[data-extra]').forEach(b=>b.onclick=()=>{range.value=b.dataset.extra;recalc()})
}else{
  let pose=0, timer=0
  const preview=q('#pose'),action=q('#play')
  function display(i){
    pose=i
    preview.dataset.pose=pose
    preview.setAttribute('aria-label',['站好，双脚在胶带右边','抬起一脚，另一只鞋踩住胶带','落脚，前脚跨到胶带左边'][pose])
    all('[data-step]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.step)===i)))
  }
  function stop(){clearInterval(timer);timer=0;action.textContent='播放三帧 ▶'}
  action.onclick=()=>{
    if(timer){stop();return}
    display(0);action.textContent='暂停 Ⅱ'
    timer=setInterval(()=>{display(pose+1);if(pose===2)stop()},410)
  }
  all('[data-step]').forEach(b=>b.onclick=()=>{stop();display(Number(b.dataset.step))})
  display(0)
}
