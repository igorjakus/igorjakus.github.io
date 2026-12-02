// Theme toggle: follows the system until the reader picks one, then remembers it.
(() => {
  const root = document.documentElement;
  const btn = document.querySelector(".theme-toggle");
  if (btn) {
    const isDark = () =>
      root.dataset.theme
        ? root.dataset.theme === "dark"
        : matchMedia("(prefers-color-scheme: dark)").matches;
    const label = () => btn.setAttribute("aria-label", isDark() ? "Switch to light mode" : "Switch to dark mode");
    label();
    btn.addEventListener("click", () => {
      root.dataset.theme = isDark() ? "light" : "dark";
      try { localStorage.setItem("theme", root.dataset.theme); } catch {}
      label();
    });
  }

  // Animations: still poster until clicked, play once, click again to replay.
  for (const video of document.querySelectorAll("figure video")) {
    video.removeAttribute("controls");
    video.loop = false;
    const wrap = document.createElement("div");
    wrap.className = "clip";
    video.replaceWith(wrap);
    wrap.append(video);
    const play = document.createElement("button");
    play.className = "play";
    play.setAttribute("aria-label", "Play animation");
    wrap.append(play);
    const toggle = () => (video.paused || video.ended ? video.play() : video.pause());
    play.addEventListener("click", toggle);
    video.addEventListener("click", toggle);
    video.addEventListener("play", () => wrap.classList.add("playing"));
    video.addEventListener("pause", () => wrap.classList.remove("playing"));
    video.addEventListener("ended", () => {
      wrap.classList.remove("playing");
      play.setAttribute("aria-label", "Replay animation");
    });
  }
})();
