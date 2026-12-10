(() => {
  const scenes = Array.from(document.querySelectorAll(".scene"));
  const menu = document.querySelector(".scene-nav");
  const languageLink = document.querySelector("[hreflang]");
  const progress = document.querySelector(".attempts");
  const zh = document.documentElement.lang === "zh-CN";
  const storageKey = "countguard.five-decisions.v1";
  const answers = new Map();

  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey) || "{}");
    for (const {id} of scenes) {
      if (saved?.[id] === 0 || saved?.[id] === 1) answers.set(id, saved[id]);
    }
  } catch { /* The offline player also works without browser storage. */ }

  const address = (index, step) => "#" + scenes[index].id + (step === 1 ? "" : "-" + step);
  const text = (en, cn) => zh ? cn : en;

  function setView(scene, view) {
    scene.querySelector(".case-evidence").dataset.view = view;
    const sourceOpen = scene.querySelector(".screen").open;
    scene.querySelectorAll(".evidence-switch button").forEach(button => {
      button.setAttribute("aria-pressed", String(!sourceOpen && button.dataset.view === view));
    });
  }

  function showAnswer(scene, justPicked = false) {
    const value = answers.get(scene.id);
    const challenge = scene.querySelector(".challenge");
    const evidence = scene.querySelector(".case-evidence");
    scene.querySelector(".evidence-switch").hidden = value === undefined;
    if (value === undefined) setView(scene, "clue");
    else if (justPicked || !evidence.dataset.view) setView(scene, "record");
    const buttons = Array.from(scene.querySelectorAll(".pick"));
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", String(i === value)));
    const feedback = scene.querySelector(".feedback");
    if (value === undefined) {
      feedback.replaceChildren();
      delete feedback.dataset.choice;
    } else if (feedback.dataset.choice !== String(value)) {
      const head = document.createElement("strong");
      head.textContent = buttons[value].dataset.head;
      const selected = document.createElement("div");
      selected.className = "choice-line";
      const label = document.createElement("span");
      label.textContent = feedback.dataset.choiceLabel;
      selected.append(label, document.createTextNode(" " + buttons[value].textContent));
      const detail = document.createElement("p");
      detail.textContent = scene.querySelector(".outcome").content.textContent;
      feedback.dataset.match = String(value === Number(challenge.dataset.correct));
      feedback.dataset.choice = value;
      feedback.replaceChildren(selected, head, detail);
    }
    const following = scene.querySelector(".next-case");
    const complete = answers.size === scenes.length;
    following.hidden = value === undefined;
    if (!following.hidden) {
      const start = scenes.indexOf(scene);
      const ordered = scenes.slice(start + 1).concat(scenes.slice(0, start));
      const next = ordered.find(item => !answers.has(item.id));
      following.href = complete ? "index.html#recorded-console" : "#" + next.id;
      following.querySelector(".case-action-label").textContent = complete
        ? text("Watch the 12-second demo", "看 12 秒实机演示")
        : text("Next", "下一题") + " · " + next.id.toUpperCase() + " " + next.dataset.nextTopic;
    }
    progress.textContent = complete ? text("5 / 5 complete", "5 / 5 已完成")
      : zh ? "已作答 " + answers.size + " / 5" : answers.size + " of 5 tried";
    progress.hidden = false;
    document.querySelector(".restart").hidden = !complete;
    menu.querySelectorAll("a").forEach(link => {
      const done = answers.has(link.hash.slice(1));
      const mark = link.querySelector(".done-mark");
      mark.hidden = !done;
      const name = link.textContent.replace("✓", "").trim();
      link.setAttribute("aria-label", done ? name + text(", answered", "，已作答") : name);
    });
  }

  function render() {
    const match = location.hash.match(/^#(s[1-5])(?:-([1-3]|source))?$/);
    const index = match ? scenes.findIndex(scene => scene.id === match[1]) : 0;
    const sourceRequested = match?.[2] === "source";
    const step = match && match[2] && !sourceRequested ? Number(match[2]) : 1;
    const active = scenes[index];
    scenes.forEach(scene => { scene.hidden = scene !== active; });
    menu.querySelectorAll("a").forEach((link, i) => {
      if (i === index) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    });
    if (step > 1) active.querySelector(".explanation").open = true;
    active.querySelectorAll(".beat").forEach((beat, i) => { beat.hidden = i >= step; });
    active.querySelector(".result").hidden = step < 3;
    active.querySelector(".why").hidden = step < 3;
    if (sourceRequested) active.querySelector(".screen").open = true;
    active.querySelector(".progress").textContent = zh ? "第 " + step + " 步，共 3 步" : "Step " + step + " of 3";
    const back = active.querySelector(".back");
    back.hidden = index === 0 && step === 1;
    if (!back.hidden) back.href = step > 1 ? address(index, step - 1) : address(index - 1, 3);
    const all = active.querySelector(".all-steps");
    all.href = address(index, 3);
    all.hidden = step === 3;
    const next = active.querySelector(".next");
    next.href = step < 3 ? address(index, step + 1) : address((index + 1) % scenes.length, 1);
    next.textContent = step < 3 ? text("Next step", "下一步") : text("Next case", "下一场景");
    languageLink.hash = sourceRequested ? location.hash : address(index, step);
    showAnswer(active);
    const copy = active.querySelector(".copy");
    copy.hidden = !navigator.clipboard?.writeText;
    active.querySelector(".public-link").hidden = !copy.hidden;
    return {index, step, active};
  }

  document.documentElement.classList.add("enhanced");
  scenes.forEach(scene => {
    const source = scene.querySelector(".screen");
    source.addEventListener("toggle", () => {
      setView(scene, scene.querySelector(".case-evidence").dataset.view || "clue");
      if (!source.open && location.hash === "#" + scene.id + "-source") location.replace("#" + scene.id);
    });
  });
  render();
  document.addEventListener("click", async event => {
    const scene = event.target.closest(".scene");
    if (event.target.closest(".restart")) {
      answers.clear();
      try { sessionStorage.removeItem(storageKey); } catch { /* Tab storage is optional. */ }
      scenes.forEach(item => {
        item.querySelector(".explanation").open = false;
        item.querySelector(".screen").open = false;
        setView(item, "clue");
      });
      location.hash = "#s3";
      const {active} = render();
      active.querySelector(".case-intro h2").focus();
      return;
    }
    const pick = event.target.closest(".pick");
    if (pick) {
      answers.set(scene.id, Number(pick.dataset.pick));
      scene.querySelector(".screen").open = false;
      try { sessionStorage.setItem(storageKey, JSON.stringify(Object.fromEntries(answers))); } catch { /* Optional. */ }
      showAnswer(scene, true);
      return;
    }
    const switchButton = event.target.closest(".evidence-switch button");
    if (switchButton) {
      scene.querySelector(".screen").open = false;
      setView(scene, switchButton.dataset.view);
      return;
    }
    const copy = event.target.closest(".copy");
    if (copy) {
      const link = scene.querySelector(".public-link");
      try {
        await navigator.clipboard.writeText(link.href);
        scene.querySelector(".copy-status").textContent = copy.dataset.copied;
      } catch {
        copy.hidden = true;
        link.hidden = false;
        link.focus();
      }
      return;
    }
    const link = event.target.closest(".scene-nav a,.controls a,.next-case");
    if (!link || link.pathname !== location.pathname || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const previous = render();
    if (location.hash !== link.hash) location.hash = link.hash;
    const current = render();
    const reading = !!link.closest(".controls") && current.index === previous.index;
    if (!reading && current.step === 1) {
      current.active.querySelector(".explanation").open = false;
      current.active.querySelector(".screen").open = false;
    }
    const target = reading ? current.active.querySelectorAll(".beat")[current.step - 1] : current.active.querySelector(".case-intro h2");
    target.focus({preventScroll:true});
    target.scrollIntoView({block:"nearest"});
  });
  window.addEventListener("hashchange", render);
})();
