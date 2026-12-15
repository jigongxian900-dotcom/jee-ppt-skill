// The four views are original files from the lesson. Without JavaScript each link opens the still.
(() => {
  const lab = document.querySelector('#workbench');
  const shots = [...lab.querySelectorAll('[data-shot]')];
  const image = lab.querySelector('.print img');
  const source = lab.querySelector('.print');
  const note = lab.querySelector('#shot-note');
  let pending = 0;

  async function switchTo(link) {
    const request = ++pending;
    const frame = new Image();
    frame.src = './pear/' + link.dataset.shot;
    try {
      await frame.decode();
    } catch {
      if (request === pending) note.textContent = '图片加载失败。请重试，或打开「四图并排」查看。';
      return;
    }
    if (request !== pending) return;
    shots.forEach(x => x.removeAttribute('aria-current'));
    link.setAttribute('aria-current','step');
    image.src = frame.src;
    image.alt = note.textContent = link.dataset.desc;
    source.href = link.href;
  }

  shots.forEach((link, i) => {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      switchTo(link);
    });
    link.addEventListener('keydown', event => {
      if (event.altKey || event.metaKey || event.ctrlKey || !['ArrowLeft','ArrowRight'].includes(event.key)) return;
      event.stopPropagation();
      event.preventDefault();
      const next = shots[(i + (event.key === 'ArrowLeft' ? -1 : 1) + shots.length) % shots.length];
      next.focus();
      switchTo(next);
    });
  });

  // Don't let the existing rain viewer change its slide before it has entered the viewport.
  window.addEventListener('keydown', event => {
    if (!['ArrowLeft','ArrowRight'].includes(event.key) || document.querySelector('dialog').open) return;
    if (event.target.closest?.('.proof-tabs')) return;
    if (document.querySelector('#rain .screen').getBoundingClientRect().top >= innerHeight)
      event.stopImmediatePropagation();
  }, {capture:true});
})();
