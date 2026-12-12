(() => {
  const feature = document.querySelector(".feature");
  const control = document.getElementById("history-controls");
  const roles = document.getElementById("role-controls");

  function showRole() {
    const agentView = document.getElementById("role-agent").checked;
    for (const part of ["plot", "caption"]) {
      document.getElementById("checker-" + part).hidden = agentView;
      document.getElementById("agent-" + part).hidden = !agentView;
    }
  }
  roles.addEventListener("change", showRole);
  window.addEventListener("pageshow", showRole);
  showRole();
  roles.hidden = false;

  const modeText = document.getElementById("comparison-context");
  const messages = {
    separate: modeText.textContent,
    shared: "All sessions use one release history. The same queries now yield fewer exact answers."
  };

  function display(mode) {
    const column = mode === "shared" ? 2 : 1;
    feature.dataset.history = mode;
    document.getElementById("replay").dataset.history = mode;
    document.getElementById("mode-" + mode).checked = true;
    modeText.textContent = messages[mode];
    document.getElementById("recovered").textContent =
      document.getElementById("matches-data").cells[column].textContent;
    document.getElementById("released").textContent =
      document.getElementById("exact-data").cells[column].textContent;
  }

  function fromAddress() {
    const key = location.hash.slice(1);
    if (key === "shared" || key === "separate") display(key);
    else if (!key || key === "start") display("separate");
  }
  control.addEventListener("change", event => {
    const mode = event.target.value;
    if (mode !== "shared" && mode !== "separate") return;
    history.pushState(null, "", "#" + mode);
    display(mode);
  });
  window.addEventListener("hashchange", fromAddress);
  window.addEventListener("pageshow", fromAddress);
  control.hidden = false;
  fromAddress();
})();
