/* Page interactions: contents links, lightbox, counters, reveal */
(function () {
  "use strict";

  // ---------- Release countdown ----------
  const releaseAt = Date.parse(window.MLRE_RELEASE || "2027-02-07T00:00:00+10:00");
  const cd = document.getElementById("countdown");
  if (window.MLRE_RELEASED === false && cd) {
    const nums = {};
    cd.querySelectorAll("[data-unit]").forEach((el) => { nums[el.dataset.unit] = el; });
    const pad = (n) => String(n).padStart(2, "0");
    const set = (unit, val) => {
      const el = nums[unit];
      if (el.textContent !== val) { el.textContent = val; el.classList.remove("tick"); void el.offsetWidth; el.classList.add("tick"); }
    };
    const tickFn = () => {
      let ms = releaseAt - Date.now();
      if (ms <= 0) { location.reload(); return; } // release day: reload to open the book
      const d = Math.floor(ms / 864e5); ms -= d * 864e5;
      const h = Math.floor(ms / 36e5); ms -= h * 36e5;
      const m = Math.floor(ms / 6e4); ms -= m * 6e4;
      const sec = Math.floor(ms / 1e3);
      set("d", String(d)); set("h", pad(h)); set("m", pad(m)); set("s", pad(sec));
      cd.setAttribute("aria-label", d + " days, " + h + " hours and " + m + " minutes until release");
    };
    tickFn();
    setInterval(tickFn, 1000);

    // Release time in the visitor's own time zone
    const local = document.getElementById("launchLocal");
    try {
      const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
      if (local && !/Australia\/(Brisbane|Sydney|Melbourne|Hobart|Canberra|Lindeman)/.test(tz)) {
        local.textContent = "That’s " + new Date(releaseAt).toLocaleString(undefined, {
          weekday: "long", day: "numeric", month: "long", hour: "numeric", minute: "2-digit", timeZoneName: "short",
        }) + " where you are.";
      }
    } catch (e) { /* ignore */ }

    // "Add to calendar" (.ics)
    const ics = document.getElementById("launchIcs");
    if (ics) {
      const stamp = (t) => new Date(t).toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
      const body = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//MLRE//Release//EN", "BEGIN:VEVENT",
        "UID:mlre-vol1-release@cascadeplace.github.io",
        "DTSTAMP:" + stamp(Date.now()),
        "DTSTART:" + stamp(releaseAt),
        "DTEND:" + stamp(releaseAt + 36e5),
        "SUMMARY:My Little Robot Employee (Vol. 1) release",
        "DESCRIPTION:M.S. Picton's My Little Robot Employee is released on World Robotics Day. Read it at " + location.origin + location.pathname,
        "URL:" + location.origin + location.pathname,
        "END:VEVENT", "END:VCALENDAR",
      ].join("\r\n");
      ics.href = "data:text/calendar;charset=utf-8," + encodeURIComponent(body);
    }
  }

  // Contents → open chapter in the flipbook (after release)
  document.querySelectorAll("[data-pdf-page]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = Number(btn.dataset.pdfPage);
      document.getElementById("read").scrollIntoView({ behavior: "smooth" });
      if (window.MLRE_RELEASED === false) return;
      const go = () => {
        if (window.MLREFlipbook && document.querySelector("#flipbook .stf__block, #flipbook.stf__parent")) {
          window.MLREFlipbook.goToPdfPage(p);
        } else setTimeout(go, 250);
      };
      setTimeout(go, 400);
    });
  });

  // Lightbox for illustrations
  const box = document.getElementById("lightbox");
  const boxImg = document.getElementById("lightboxImg");
  document.querySelectorAll(".plate button").forEach((b) => {
    b.addEventListener("click", () => {
      const img = b.querySelector("img");
      boxImg.src = b.dataset.full;
      boxImg.alt = img.alt;
      if (box.showModal) box.showModal();
    });
  });
  box.addEventListener("click", (e) => { if (e.target === box) box.close(); });

  // Count-up numbers
  const counters = document.querySelectorAll(".counter");
  const countIO = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting) return;
      const el = en.target, target = Number(el.dataset.target);
      let n = 0;
      const step = () => { n += 1; el.textContent = n; if (n < target) setTimeout(step, 90); };
      step();
      countIO.unobserve(el);
    });
  }, { threshold: 0.6 });
  counters.forEach((c) => countIO.observe(c));

  // Reveal on scroll
  const items = document.querySelectorAll(".card, .file, .incident, .plate, .spec, .toc");
  items.forEach((el) => el.classList.add("reveal"));
  const revealIO = new IntersectionObserver((entries) => {
    entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add("is-in"); revealIO.unobserve(en.target); } });
  }, { threshold: 0.12 });
  items.forEach((el) => revealIO.observe(el));
})();
