/**
 * Keep one authored artboard mounted while a presenter advances its states.
 * The caller draws each state. CSS owns interpolation and reduced-motion styles.
 */
window.createSlideMasterStage = function createSlideMasterStage(stage, { labels, draw, initial = 0 }) {
  const last = labels.length - 1;
  const preference = matchMedia("(prefers-reduced-motion: reduce)");
  let index = initial;
  let enabled = !preference.matches;
  let beforePrint = null;

  function render(next, interactive = true) {
    index = Math.max(0, Math.min(last, next));
    stage.dataset.beat = String(index);
    stage.dataset.motion = enabled && interactive ? "on" : "off";
    draw(index);
    stage.dispatchEvent(new CustomEvent("sm:stage-change", {
      detail: { index, label: labels[index], motion: enabled }
    }));
    window.dispatchEvent(new CustomEvent("sm-presenter-change"));
    return index;
  }

  const player = {
    go: render,
    step: () => render(index + 1),
    back: () => render(index - 1),
    whole: () => render(last),
    motion(value) {
      enabled = typeof value === "boolean" ? value : !enabled;
      render(index, false);
      return enabled;
    },
    state: () => ({ index: 0, cue: index, motion: enabled })
  };

  preference.addEventListener("change", event => player.motion(!event.matches));
  function enterExport() {
    if (beforePrint !== null) return;
    beforePrint = index;
    render(last, false);
  }
  function leaveExport() {
    if (beforePrint === null) return;
    const resume = beforePrint;
    beforePrint = null;
    render(resume, false);
  }
  window.addEventListener("beforeprint", enterExport);
  window.addEventListener("afterprint", leaveExport);
  document.addEventListener("sm:before-pptx", enterExport);
  document.addEventListener("sm:after-pptx", leaveExport);
  render(index, false);
  return player;
};
