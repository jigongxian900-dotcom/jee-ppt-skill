/* Bind speaker-controlled focus to evidence already visible in the static slide. */
window.bindSlideMasterCues = function bindSlideMasterCues(container, cues) {
  const focus = container.querySelector('[data-cue-focus]');
  const status = container.querySelector('[data-cue-status]');
  const previous = container.querySelector('[data-cue-previous]');
  const next = container.querySelector('[data-cue-next]');
  const controls = Array.from(container.querySelectorAll('[data-cue-step]'));
  let current = -1;

  function setIndex(index) {
    current = Math.max(-1, Math.min(cues.length - 1, index));
    const cue = cues[current];
    focus.hidden = !cue;
    if (cue) {
      for (const [property, value] of Object.entries(cue.box)) {
        focus.style[property] = value + '%';
      }
    }
    status.textContent = cue ? cue.caption : container.dataset.cueOverview;
    previous.disabled = current < 0;
    next.disabled = current >= cues.length - 1;
    for (const control of controls) {
      control.setAttribute('aria-pressed', String(Number(control.dataset.cueStep) === current));
    }
  }

  for (const control of controls) {
    control.addEventListener('click', () => setIndex(Number(control.dataset.cueStep)));
  }
  previous.addEventListener('click', () => setIndex(current - 1));
  next.addEventListener('click', () => setIndex(current + 1));
  container.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey || event.target.closest('input,textarea,select,[contenteditable]')) return;
    if (event.key === 'Escape') {
      setIndex(-1);
    } else if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      setIndex(current + (event.key === 'ArrowRight' ? 1 : -1));
    }
  });
  setIndex(-1);
};
