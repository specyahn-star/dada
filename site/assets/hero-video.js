// Homepage hero film controls: autoplay muted (unless reduced motion), pause/play, sound toggle.
const box = document.querySelector("[data-hero-video]");
if (box) {
  const main = box.querySelector(".hv-main");
  const fill = box.querySelector(".hv-fill");
  const playBtn = box.querySelector(".hv-play");
  const soundBtn = box.querySelector(".hv-sound");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const vids = [main, fill].filter(Boolean);
  let userPaused = reduce;

  const sync = () => {
    const paused = main.paused;
    playBtn.setAttribute("aria-pressed", String(paused));
    playBtn.setAttribute("aria-label", paused ? "Play video" : "Pause video");
  };
  const play = () => vids.forEach((v) => v.play().catch(() => {}));
  const pause = () => vids.forEach((v) => v.pause());

  if (!reduce) play();
  main.addEventListener("play", sync);
  main.addEventListener("pause", sync);
  // keep the blurred backdrop roughly in step
  main.addEventListener("seeked", () => fill && (fill.currentTime = main.currentTime));
  main.addEventListener("timeupdate", () => {
    if (fill && Math.abs(fill.currentTime - main.currentTime) > 0.4) fill.currentTime = main.currentTime;
  });

  playBtn.addEventListener("click", () => {
    if (main.paused) {
      userPaused = false;
      play();
    } else {
      userPaused = true;
      pause();
    }
  });
  soundBtn.addEventListener("click", () => {
    main.muted = !main.muted;
    soundBtn.setAttribute("aria-pressed", String(!main.muted));
    soundBtn.setAttribute("aria-label", main.muted ? "Turn sound on" : "Turn sound off");
    if (!main.muted && main.paused) {
      userPaused = false;
      play();
    }
  });

  // Pause when scrolled away, resume when back (unless the visitor paused it).
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting) {
        if (!userPaused) play();
      } else pause();
    }, { threshold: 0.15 }).observe(box);
  }
  sync();
}
