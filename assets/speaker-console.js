(() => {
  'use strict';
  const config = JSON.parse(document.querySelector('#sm-console-config').textContent);
  const param = new URLSearchParams(location.hash.slice(1));
  const channel = 'slide-master/speaker-console-v1';
  const origin = location.protocol === 'file:' ? 'null' : location.origin;
  const targetOrigin = origin === 'null' ? '*' : origin;
  const style = document.createElement('style');
  style.textContent = `
    body.sm-projection [data-sm-console-chrome]{display:none!important}
    body.sm-projection [data-sm-console-shell]{grid-template-rows:minmax(0,1fr)!important}
    body.sm-speaker{background:#17231d;color:#eae6d9;overflow:auto}
    body.sm-speaker> :not(#sm-console-ui):not(script){display:none!important}
    #sm-console-ui{max-width:1280px;margin:auto;padding:22px;min-height:100dvh;font:16px/1.5 "Microsoft YaHei",sans-serif}
    #sm-console-ui h1,#sm-console-ui h2,#sm-console-ui p{margin:0 0 7px}
    #sm-console-ui header,#sm-console-ui footer{padding:10px 0;display:flex;flex-wrap:wrap;align-items:center;gap:8px}
    #sm-console-ui header h1{margin-right:auto}
    #sm-console-ui .views{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:14px 0}
    #sm-console-ui figure,#sm-console-ui .notes{min-width:0;border:1px solid #536759;background:#1c2b21;padding:12px;margin:0}
    #sm-console-ui figure img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#101a14}
    #sm-console-ui figure img[hidden]{display:none}
    #sm-console-ui figcaption{margin-bottom:8px;color:#ded3bd}
    #sm-console-ui button,#sm-console-ui select{background:#253b2d;color:#f1ebdc;border:1px solid #6b806f;padding:6px 12px;border-radius:4px;font:inherit}
    #sm-console-ui button:disabled{opacity:.45}#sm-console-ui button:focus-visible{outline:2px solid #ebcd91}
    #sm-console-ui textarea{width:100%;min-height:135px;resize:vertical;font:inherit;color:#f1ebdc;background:#18251c;border:1px solid #6b806f;padding:8px}
    #sm-console-ui output{display:block;min-height:23px;color:#e4c58d}#sm-console-ui .clock{font-variant-numeric:tabular-nums;min-width:58px}
    @media(max-width:670px){#sm-console-ui{padding:10px}#sm-console-ui .views{grid-template-columns:1fr}}
  `;
  document.head.append(style);

  const send = (windowRef, nonce, type, value = {}) =>
    windowRef?.postMessage({channel,nonce,type,...value},targetOrigin);
  const valid = (event, windowRef, nonce) =>
    event.source === windowRef && event.origin === origin && event.data?.channel === channel && event.data.nonce === nonce;
  const asButton = (text, fn) => {
    const item = document.createElement('button');
    item.type = 'button';
    item.textContent = text;
    item.onclick = fn;
    return item;
  };

  function attachProjection() {
    let consoleWindow, ticket;
    const host = window.slideMasterPresenter;
    const anchor = document.querySelector('[data-sm-console-actions]');
    const notify = () => {
      if (!consoleWindow || consoleWindow.closed) return;
      const current = host.state();
      send(consoleWindow,ticket,'state',{index:current.index,cue:current.cue,motion:current.motion,language:current.language,
        projection:document.body.classList.contains('sm-projection')});
    };
    const button = asButton('演讲者窗口', () => {
      if (consoleWindow && !consoleWindow.closed) {
        consoleWindow.focus();
        notify();
        return;
      }
      ticket = [...crypto.getRandomValues(new Uint32Array(4))].map(n=>n.toString(16)).join('-');
      const url = new URL(location.href);
      url.hash = new URLSearchParams({speaker:ticket}).toString();
      consoleWindow = window.open(url, 'sm-speaker-'+config.bundle_id, 'popup,width=1100,height=840');
      button.textContent = consoleWindow ? '演讲者窗口' : '允许弹窗后重试';
    });
    button.id='sm-open-speaker';
    anchor.append(button);
    window.addEventListener('sm-presenter-change',notify);
    window.addEventListener('message',event => {
      if (!valid(event,consoleWindow,ticket)) return;
      const {type, index, language} = event.data;
      if (type==='go' && Number.isInteger(index) && index>=0 && index<config.slides.length) host.go(index);
      if (type==='step') host.step();
      if (type==='whole') host.whole();
      if (type==='motion') host.motion();
      if (type==='language' && config.audience_languages?.includes(language) && typeof host.language==='function') host.language(language);
      if (type==='projection') document.body.classList.toggle('sm-projection');
      notify();
    });
    window.addEventListener('keydown',event => {
      if(event.key==='Escape') {document.body.classList.remove('sm-projection');notify();}
    });
  }

  function attachConsole(nonce) {
    document.body.classList.add('sm-speaker');
    const root=document.createElement('main');
    root.id='sm-console-ui';
    root.innerHTML=`<header><h1 id="sm-speaker-title"></h1><span class="clock" id="sm-clock">00:00</span><button id="sm-timer" type="button">开始计时</button><button id="sm-reset" type="button">清零</button></header>
      <output id="sm-link-state" aria-live="polite">正在连接投屏</output>
      <div class="views"><figure><figcaption id="sm-now"></figcaption><img id="sm-now-img" alt="" hidden></figure>
      <figure><figcaption id="sm-next"></figcaption><img id="sm-next-img" alt="" hidden></figure></div>
      <section class="notes"><h2>讲稿</h2><label for="sm-lang">语言</label> <select id="sm-lang"><option value="zh">中文</option><option value="en">English</option></select>
      <textarea id="sm-notes" aria-label="讲稿"></textarea><button type="button" id="sm-notes-export">导出讲稿</button></section>
      <footer><button id="sm-prior" type="button">上一页</button><button id="sm-follow" type="button">下一页</button>
      <button id="sm-step" type="button">讲解下一步</button><button id="sm-whole" type="button">完整画面</button>
      <button id="sm-motion" type="button">切换动效</button><button id="sm-clean" type="button">切换投屏净屏</button>
      <label id="sm-screen-lang-wrap" hidden>投屏语言 <select id="sm-screen-lang"><option value="zh">中文</option><option value="en">English</option></select></label></footer>
      <output id="sm-cue" aria-live="polite"></output>`;
    document.body.append(root);
    const $ = id => root.querySelector('#'+id);
    $('sm-speaker-title').textContent=config.title+' · 演讲者';
    let current=-1, live=false;
    const audienceSupported=(config.audience_languages?.length||0)>1;
    $('sm-screen-lang-wrap').hidden=!audienceSupported;
    const storageKey='sm-lecture-notes:'+config.bundle_id;
    let saved={};
    try {saved=JSON.parse(localStorage.getItem(storageKey)||'{}')||{};} catch {}
    const command=(type,extra={})=>send(window.opener,nonce,type,extra);
    const showNotes=()=>{
      const slide=config.slides[current], language=$('sm-lang').value;
      if(slide)$('sm-notes').value=saved[slide.id]?.[language]??slide.notes[language];
    };
    function paintImage(id,slide) {
      const image=$(id);
      image.hidden=!slide?.preview;
      if(slide?.preview && image.getAttribute('src')!==slide.preview)image.src=slide.preview;
      else if(!slide?.preview) image.removeAttribute('src');
      image.alt=slide?.title||'';
    }
    function showState(next) {
      if (!Number.isInteger(next.index) || !config.slides[next.index]) return;
      const changed=current!==next.index;
      current=next.index;live=true;
      const slide=config.slides[current], following=config.slides[current+1];
      $('sm-link-state').textContent='投屏已连接 · '+(current+1)+' / '+config.slides.length;
      $('sm-now').textContent='当前 · '+slide.title;
      $('sm-next').textContent=following?'下一页 · '+following.title:'已到最后一页';
      $('sm-prior').disabled=current===0;
      $('sm-follow').disabled=!following;
      $('sm-motion').textContent=next.motion?'关闭投屏动效':'开启投屏动效';
      $('sm-clean').textContent=next.projection?'恢复投屏控件':'投屏净屏';
      if(audienceSupported && config.audience_languages.includes(next.language))$('sm-screen-lang').value=next.language;
      $('sm-cue').textContent=next.cue||'';
      paintImage('sm-now-img',slide);paintImage('sm-next-img',following);
      if(changed)showNotes();
    }
    window.addEventListener('message',event => {
      if(valid(event,window.opener,nonce)&&event.data.type==='state')showState(event.data);
    });
    $('sm-lang').onchange=showNotes;
    $('sm-notes').oninput=()=>{
      const slide=config.slides[current];
      if(!slide)return;
      (saved[slide.id]??={})[$('sm-lang').value]=$('sm-notes').value;
      try{localStorage.setItem(storageKey,JSON.stringify(saved));}
      catch{$('sm-link-state').textContent='当前浏览器无法保存，请导出讲稿。';}
    };
    $('sm-notes-export').onclick=()=>{
      const record=config.slides.map(slide=>({id:slide.id,title:slide.title,...slide.notes,...saved[slide.id]}));
      const url=URL.createObjectURL(new Blob([JSON.stringify(record,null,2)],{type:'application/json'}));
      const link=document.createElement('a');link.href=url;link.download='speaker-notes.json';link.click();
      setTimeout(()=>URL.revokeObjectURL(url),1000);
    };
    let began=0, elapsed=0;
    const clock=()=>{
      const seconds=Math.floor((elapsed+(began?performance.now()-began:0))/1000);
      $('sm-clock').textContent=String(Math.floor(seconds/60)).padStart(2,'0')+':'+String(seconds%60).padStart(2,'0');
    };
    setInterval(clock,250);
    $('sm-timer').onclick=()=>{
      if(began){elapsed+=performance.now()-began;began=0;}else began=performance.now();
      $('sm-timer').textContent=began?'暂停计时':'开始计时';clock();
    };
    $('sm-reset').onclick=()=>{elapsed=0;began=0;$('sm-timer').textContent='开始计时';clock();};
    const jump=offset=>{if(live)command('go',{index:current+offset});};
    $('sm-prior').onclick=()=>jump(-1);$('sm-follow').onclick=()=>jump(1);
    for(const kind of ['step','whole','motion']) $('sm-'+kind).onclick=()=>command(kind);
    $('sm-clean').onclick=()=>command('projection');
    $('sm-screen-lang').onchange=()=>command('language',{language:$('sm-screen-lang').value});
    window.addEventListener('keydown',event=>{
      if(!live||['BUTTON','TEXTAREA','SELECT','INPUT'].includes(event.target.tagName)||event.altKey||event.ctrlKey||event.metaKey)return;
      if(!['ArrowRight','ArrowLeft',' '].includes(event.key))return;
      event.preventDefault();event.stopImmediatePropagation();
      if(event.key===' ')command('step');
      else jump(event.key==='ArrowRight'?1:-1);
    },true);
    if(!window.opener){$('sm-link-state').textContent='请从投屏页打开演讲者窗口。';return;}
    command('hello');
  }

  if(param.has('speaker'))attachConsole(param.get('speaker'));
  else attachProjection();
})();
