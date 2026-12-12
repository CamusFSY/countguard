(() => {
  const film = document.getElementById("film");
  const chapters = [...document.querySelectorAll(".chapters [data-chapter]")];
  const start = link => Number(link.dataset.start);
  const status = document.getElementById("film-status");
  let pending = null;
  let loadingCopy = false;

  // Hosts that ignore byte ranges can play an MP4 from zero but cannot seek.
  // Load a local copy only when a requested chapter falls outside the seekable range.
  async function loadSeekableCopy() {
    if (loadingCopy) return;
    loadingCopy = true;
    status.textContent = "Loading the film for chapter selection…";
    try {
      // A paused stream may hold the cache entry for this same URL.
      // Read a complete response without waiting on that partial request.
      const response = await fetch(film.querySelector("source").src, {cache: "no-store"});
      if (!response.ok) throw new Error("Film request failed");
      const copy = URL.createObjectURL(await response.blob());
      const resume = !film.paused;
      film.src = copy;
      if (resume) film.play().catch(() => {});
    } catch {
      pending = null;
      status.textContent = "The chapter could not load. Download the film to watch it locally.";
    } finally {
      loadingCopy = false;
    }
  }

  function mark(link) {
    for (const item of chapters) {
      if (item === link) item.setAttribute("aria-current", "time");
      else item.removeAttribute("aria-current");
    }
  }
  function applySeek() {
    if (pending === null || film.readyState < HTMLMediaElement.HAVE_METADATA) return;
    const ranges = film.seekable;
    const canSeek = Array.from({length: ranges.length}, (_, i) => i)
      .some(i => ranges.start(i) <= pending && pending <= ranges.end(i));
    if (pending > 0 && !canSeek && /^https?:/.test(location.protocol) && !film.currentSrc.startsWith("blob:")) {
      loadSeekableCopy();
      return;
    }
    status.textContent = "";
    film.currentTime = pending;
    pending = null;
    film.removeAttribute("poster");
  }
  function select(chapter) {
    mark(chapter);
    pending = start(chapter);
    if (film.readyState >= HTMLMediaElement.HAVE_METADATA) {
      applySeek();
    } else if (pending === 0 && film.networkState === HTMLMediaElement.NETWORK_EMPTY) {
      pending = null;
    } else if (film.preload === "none") {
      film.preload = "auto";
      film.load();
    }
  }
  function followAddress() {
    const key = location.hash.slice(1);
    const selected = chapters.find(link => link.dataset.chapter === key);
    if (selected || !key) select(selected || chapters[0]);
  }
  film.addEventListener("loadedmetadata", applySeek);
  film.addEventListener("timeupdate", () => {
    if (pending !== null || film.seeking) return;
    const current = chapters.filter(link => start(link) <= film.currentTime + 0.001).pop();
    if (current) mark(current);
  });
  for (const link of chapters) {
    if (film.canPlayType("video/mp4")) link.href = "#" + link.dataset.chapter;
    link.addEventListener("click", event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || !film.canPlayType("video/mp4")) return;
      event.preventDefault();
      const hash = "#" + link.dataset.chapter;
      if (location.hash === hash) select(link);
      else location.hash = hash;
    });
  }
  window.addEventListener("hashchange", followAddress);
  if (location.hash) followAddress();
  else mark(chapters[0]);
})();
