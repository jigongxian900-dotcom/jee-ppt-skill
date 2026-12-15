const slug = document.querySelector('.viewer').id
const data = slug==='night' ? [
 [
  "末班",
  "十分钟，值不值得等？",
  "N8 原定 23:00 离站。延后发车，能让更多人赶上末班车，也会让站台上和车上的人多等。",
  "荧光绿夜班巴士从深蓝色车道上驶来，候选时刻为 23:04。"
 ],
 [
  "到站",
  "19 人搭上了这四分钟",
  "23:00 到站 16 人，23:04 到了 35 人，再等六分钟才到齐 40 人。先看累计，再核对每两分钟新到多少人。",
  "7 个累计到站数依次为 6、16、28、35、38、39 和 40，原生折线带有随数值变化的点标签。"
 ],
 [
  "运力",
  "车上的 5 个人也要算",
  "45 座车，已有 5 人。23:00 发车能载 21 人，23:04 时是 40 人。再过六分钟就刚好坐满。",
  "每格是一座。蓝灰表示车上已有的人，蓝色是原来能赶上车的人，荧光绿是多等四分钟后赶上的人。"
 ],
 [
  "代价",
  "哪段等待更长？",
  "前四分钟至少多等 21 × 4 = 84 人·分钟。后六分钟至少再等 40 × 6 = 240 人·分钟。只计每段开始时已在场的人。",
  "两条等比例的横条，比较等待下限 84 和 240 人·分钟。"
 ],
 [
  "试行",
  "先看十二晚",
  "同一星期几配成一对，一晚按原时刻发车，一晚延后四分钟。记录谁上了车，也回访没赶上的人。",
  "23:04 是候选时间，不是已确定的最佳方案。"
 ]
] : [
 ['封面','把声音折出来','一条折痕串起整场展览。它先是一张纸，随后成为展桌上的操作说明，最后用来数人。','橘红色风琴折纸从左下翻到右上，纸脊形成一列声波。'],
 ['纸面','先用耳朵做一次对照','只改变纸面的形状。平纸留下连续的摩擦声，有了折脊，就能听到一声接一声的轻响。','相同的木笔，分别划过平纸和风琴折纸。'],
 ['动线','六米长桌，三段体验','入口 1.5 米听示范，中段 3 米并排试两张纸，出口 1.5 米留下一张节奏谱。','长桌按 1∶2∶1 分成听、试、留三段。'],
 ['试展','数一数，谁独立做完了？','每组 16 人，三组分别有 6、10、13 人完成。按时段分组，不能把全部差异归给示范。','三行折纸符号各代表 16 人，完成率分别为 37.5%、62.5% 和 81.25%。'],
 ['停顿','先帮还没动手的 9 个人','19 人没做完，其中 9 人没动手，6 人只试了一张，4 人没留节奏谱。下一次，先把示范移到入口。','圆环把 19 位未完成者按最早停下的步骤分成三组。'],
 ['决策','什么情况下再加一张桌？','接下来连做两场，每场观察 30 人。两场都至少有 24 人独立完成，再增加一张桌。','连续两场各有至少八成观众独立完成，是增加第二张桌的条件。']
]
const q=s=>document.querySelector(s),all=s=>document.querySelectorAll(s),dlg=q('dialog'),tabs=all('.rail a')
let ix=0
function show(n,update=true) {
 ix=(n+data.length)%data.length
 const [name,title,note,description]=data[ix],num=String(ix+1).padStart(2,'0')
 for(const im of [q('#hero'),q('.large')]){
  im.src=tabs[ix].querySelector('img').src
  im.alt=name+'。'+description
 }
 q('#chapter').textContent=num+'  /  '+name
 q('#point').textContent=title;q('#notes').textContent=note
 all('.counter').forEach(item=>item.textContent=num+' / '+String(data.length).padStart(2,'0'))
 tabs.forEach((tab,i)=>i===ix?tab.setAttribute('aria-current','page'):tab.removeAttribute('aria-current'))
 if(update)history.replaceState(null,'','#'+slug+'/'+(ix+1))
}
function route() {
 const m=location.hash.match(new RegExp('^#'+slug+'/([1-'+data.length+'])$'))
 if(m){show(Number(m[1])-1,false);if(!dlg.open)q('.viewer').scrollIntoView({block:'start'})}
}
tabs.forEach((tab,i)=>tab.addEventListener('click',e=>{e.preventDefault();show(i);if(window.innerWidth<760)q('.stage').scrollIntoView({block:'start'})}))
all('.prev').forEach(el=>el.onclick=()=>show(ix-1));all('.next').forEach(el=>el.onclick=()=>show(ix+1))
all('.zoom,.open').forEach(el=>el.onclick=()=>dlg.showModal())
q('.close').onclick=()=>dlg.close()
document.addEventListener('keydown',e=>{
 if(e.metaKey||e.altKey||e.ctrlKey||(!dlg.open&&q('.stage').getBoundingClientRect().bottom<0))return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();show(ix+(e.key==='ArrowRight'?1:-1))}
})
for(const el of [q('.open'),q('.large')]){
 let x,y
 el.addEventListener('touchstart',e=>{x=e.touches[0].clientX;y=e.touches[0].clientY},{passive:true})
 el.addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-x,dy=e.changedTouches[0].clientY-y;if(Math.abs(dx)>50&&Math.abs(dx)>1.6*Math.abs(dy))show(ix+(dx<0?1:-1))},{passive:true})
}
window.addEventListener('hashchange',route); show(0,false);route()