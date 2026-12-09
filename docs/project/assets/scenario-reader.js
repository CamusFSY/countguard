(() => {
  const scenes = Array.from(document.querySelectorAll(".scene"));
  const menu = document.querySelector(".scene-nav");
  const languageLink = document.querySelector("[hreflang]");
  const zh = document.documentElement.lang === "zh-CN";
  const address = (index, step) => "#" + scenes[index].id + (step === 1 ? "" : "-" + step);

  function render() {
    const match = location.hash.match(/^#(s[1-5])(?:-([1-3]))?$/);
    const index = match ? scenes.findIndex(scene => scene.id === match[1]) : 0;
    const step = match && match[2] ? Number(match[2]) : 1;
    const active = scenes[index];
    scenes.forEach(scene => { scene.hidden = scene !== active; });
    menu.querySelectorAll("a").forEach((link, i) => {
      if (i === index) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    });
    active.querySelectorAll(".beat").forEach((beat, i) => { beat.hidden = i >= step; });
    active.querySelector(".result").hidden = step < 3;
    active.querySelector(".why").hidden = step < 3;
    const screen = active.querySelector(".screen");
    screen.hidden = step < 3;
    if (screen.hidden) screen.open = false;
    active.querySelector(".progress").textContent = zh ? "第 " + step + " 步，共 3 步" : "Step " + step + " of 3";
    const back = active.querySelector(".back");
    back.hidden = index === 0 && step === 1;
    if (!back.hidden) back.href = step > 1 ? address(index, step - 1) : address(index - 1, 3);
    const all = active.querySelector(".all-steps");
    all.href = address(index, 3);
    all.hidden = step === 3;
    const next = active.querySelector(".next");
    next.href = step < 3 ? address(index, step + 1) : address((index + 1) % scenes.length, 1);
    next.textContent = step < 3 ? (zh ? "下一步" : "Next step") :
      index === scenes.length - 1 ? (zh ? "回到第一场景" : "Back to the first scene") :
      (zh ? "下一场景" : "Next scene");
    languageLink.hash = address(index, step);
    return {index, step, active};
  }

  document.documentElement.classList.add("enhanced");
  render();
  document.addEventListener("click", event => {
    const link = event.target.closest('.scene-nav a,.controls a');
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const previous = render();
    if (location.hash !== link.hash) location.hash = link.hash;
    const current = render();
    const target = current.index === previous.index && current.step > previous.step
      ? current.active.querySelectorAll(".beat")[current.step - 1]
      : current.active.querySelector("h2");
    target.focus({preventScroll:true});
    target.scrollIntoView({block:"nearest"});
  });
  window.addEventListener("hashchange", render);
})();
