(() => {
  const choices = document.querySelector(".choice-row");
  const buttons = choices.querySelectorAll("[data-pick]");
  const answer = document.getElementById("case-answer");
  const verdict = document.getElementById("verdict");
  const reset = document.getElementById("reset-decision");
  const hint = document.getElementById("decision-hint");
  const actions = document.getElementById("chosen-note");
  const trays = document.getElementById("trays");

  function render(choice) {
    const answered = choice === "withhold" || choice === "release";
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(button.dataset.pick === choice));
    }
    hint.hidden = trays.hidden = answered;
    actions.hidden = answer.hidden = !answered;
    if (!answered) {
      document.getElementById("report-decision").textContent = "";
      return;
    }
    const lead = choice === "withhold"
      ? "You chose the same reply as CountGuard."
      : "The total is at least 12, so it passes the size test alone.";
    verdict.textContent = lead + " Anyone with the total could subtract the published 12 and recover the hidden count.";
    document.getElementById("report-decision").textContent = "The total was blocked. " + verdict.textContent + " The men’s total of 45 was released.";
  }

  function followChoice() {
    const choice = location.hash.slice(1);
    if (["release", "withhold", "start", ""].includes(choice)) render(choice);
  }
  for (const button of buttons) {
    button.addEventListener("click", () => {
      const choice = button.dataset.pick;
      if (location.hash !== "#" + choice) history.pushState(null, "", "#" + choice);
      render(choice);
      if (matchMedia("(max-width: 790px)").matches) answer.scrollIntoView({block:"nearest"});
    });
  }
  reset.addEventListener("click", () => {
    history.pushState(null, "", "#start");
    render("");
    buttons[0].focus();
  });
  choices.hidden = hint.hidden = false;
  window.addEventListener("hashchange", followChoice);
  followChoice();
})();
