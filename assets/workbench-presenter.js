(() => {
  const byId = id => document.getElementById(id);
  const config = JSON.parse(byId("sm-console-config").textContent);
  const slides = config.slides;
  const preference = matchMedia("(prefers-reduced-motion: reduce)");
  const art = byId("wb-art");
  const image = byId("wb-slide");
  const focus = byId("wb-focus");
  const requested = new URLSearchParams(location.search).get("page");
  let index = Math.max(0, slides.findIndex(slide => slide.id === requested));
  let cue = 0;
  let enabled = !preference.matches;

  function paint() {
    const item = slides[index];
    const beat = enabled && cue ? item.cues[cue - 1] : null;
    art.dataset.motion = enabled ? "on" : "off";
    if (image.getAttribute("src") !== item.preview) image.src = item.preview;
    image.alt = item.title;
    focus.hidden = !beat;
    if (beat) {
      const {x, y, w, h} = beat.region;
      Object.assign(focus.style, {left: x * 100 + "%", top: y * 100 + "%",
        width: w * 100 + "%", height: h * 100 + "%"});
    }
    byId("wb-count").textContent = (index + 1) + " / " + slides.length;
    byId("wb-cue-name").textContent = beat ? beat.label : "";
    byId("wb-prev").disabled = index === 0;
    byId("wb-next").disabled = index === slides.length - 1;
    byId("wb-step").disabled = !enabled || cue === item.cues.length;
    byId("wb-whole").disabled = !cue;
    byId("wb-motion").textContent = enabled ? "暂停动效" : "开启动效";
    window.dispatchEvent(new CustomEvent("sm-presenter-change"));
  }

  const presenter = {
    state: () => ({index, cue, motion: enabled}),
    go(pageIndex) {
      const next = Math.max(0, Math.min(pageIndex, slides.length - 1));
      if (next !== index) cue = 0;
      index = next;
      paint();
    },
    step() {
      if (enabled) cue = Math.min(cue + 1, slides[index].cues.length);
      paint();
    },
    whole() {
      cue = 0;
      paint();
    },
    motion(next) {
      enabled = typeof next === "boolean" ? next : !enabled;
      if (!enabled) cue = 0;
      paint();
    }
  };
  window.slideMasterPresenter = presenter;
  byId("wb-screen").style.setProperty("--ratio", String(config.aspect));
  byId("wb-prev").onclick = () => presenter.go(index - 1);
  byId("wb-next").onclick = () => presenter.go(index + 1);
  byId("wb-step").onclick = () => presenter.step();
  byId("wb-whole").onclick = () => presenter.whole();
  byId("wb-motion").onclick = () => presenter.motion();
  byId("wb-clean").onclick = async () => {
    try {
      await document.documentElement.requestFullscreen();
      document.body.classList.add("sm-projection");
    } catch {
      document.body.classList.toggle("sm-projection");
    }
  };
  document.addEventListener("fullscreenchange", () => {
    if (!document.fullscreenElement) document.body.classList.remove("sm-projection");
  });
  document.addEventListener("keydown", event => {
    if (event.key === "ArrowRight") presenter.go(index + 1);
    if (event.key === "ArrowLeft") presenter.go(index - 1);
    if (event.key === "v" || event.key === "V") presenter.motion();
    if (event.key === "Escape") document.body.classList.remove("sm-projection");
  });
  preference.addEventListener("change", event => presenter.motion(!event.matches));
  paint();
})();
