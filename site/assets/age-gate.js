// Site-wide 21+ age gate. Every page loads this; the page content stays in the
// HTML (for search engines and no-JS readers) but is covered until a visitor
// confirms they are 21 or over. Confirmation is remembered for 30 days.
(() => {
  const KEY = "dada-age-confirmed";
  const AT = "dada-age-confirmed-at";
  const DAYS = 30;
  const root = document.documentElement;

  const confirmed = () => {
    try {
      if (localStorage.getItem(KEY) !== "yes") return false;
      const at = Number(localStorage.getItem(AT) || 0);
      return !at || Date.now() - at < DAYS * 864e5;
    } catch {
      return false;
    }
  };

  const open = (dialog) => {
    root.classList.add("age-gate");
    if (!dialog.open) {
      try { dialog.showModal(); } catch { dialog.setAttribute("open", ""); }
    }
    dialog.querySelector("#age-yes")?.focus();
  };

  const init = () => {
    const dialog = document.querySelector("#age-dialog");
    if (!dialog) { root.classList.remove("age-gate"); return; }

    // The gate can't be dismissed with Escape or a backdrop click while unconfirmed.
    dialog.addEventListener("cancel", (event) => { if (!confirmed()) event.preventDefault(); });
    dialog.addEventListener("close", () => { if (!confirmed()) open(dialog); else root.classList.remove("age-gate"); });

    document.querySelector("#age-yes")?.addEventListener("click", () => {
      try { localStorage.setItem(KEY, "yes"); localStorage.setItem(AT, String(Date.now())); } catch {}
      root.classList.remove("age-gate");
      dialog.close();
    });

    document.querySelector("#age-no")?.addEventListener("click", () => {
      try { localStorage.removeItem(KEY); localStorage.removeItem(AT); } catch {}
      const note = document.querySelector("#age-declined");
      if (note) note.hidden = false;
    });

    if (confirmed()) root.classList.remove("age-gate");
    else open(dialog);
  };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
