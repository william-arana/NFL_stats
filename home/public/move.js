/* The NFL site used to live at thegameday.zone. Browsers keep saved settings per address, so the first
   trip to nfl.thegameday.zone carries them over. The Ask box passcode is left out on purpose. */
window.GDMove = {
  link(to) {
    const base = "https://nfl.thegameday.zone";
    try {
      if (localStorage.getItem("gd-moved")) return base + to;
      const s = {};
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        if (/^(nfls-|nflv-|newsFilter$)/.test(k) && k !== "nfls-askcode") s[k] = localStorage.getItem(k);
      }
      localStorage.setItem("gd-moved", "1");
      if (!Object.keys(s).length) return base + to;
      return `${base}/moved.html#${encodeURIComponent(JSON.stringify({ to, s }))}`;
    } catch { return base + to; }
  },
};
