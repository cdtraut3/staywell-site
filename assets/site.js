(() => {
  // Old links to the one-page site (/#pricing) open the new pages.
  if (location.pathname === "/") {
    const moved = {features: "/features", village: "/village", pricing: "/pricing", story: "/our-story", faq: "/faq"};
    const go = () => { const to = moved[location.hash.slice(1)]; if (to) location.replace(to); };
    go(); addEventListener("hashchange", go);
  }
  if (location.pathname.startsWith("/features") && location.hash === "#deliveries") location.replace("/deliveries-and-subscriptions");
  // Village launch: "Coming January 1" copy becomes "New". Change the date here if it moves.
  const LAUNCH = new Date(2027, 0, 1);
  if (new Date() >= LAUNCH) document.querySelectorAll("[data-live]").forEach(e => { e.textContent = e.dataset.live; });

  // "Get the app" goes straight to the right store on a phone; on a computer it shows both buttons.
  document.querySelectorAll("[data-get]").forEach(a => {
    const ua = navigator.userAgent, to = /Android/i.test(ua) ? a.dataset.play : /iPhone|iPad|iPod/i.test(ua) ? a.dataset.ios : "";
    if (to) { a.href = to; a.target = "_blank"; a.rel = "noopener"; }
  });
  // On a phone the menu scrolls sideways: bring the current page into view.
  const here = document.querySelector('.nav ul [aria-current="page"]');
  if (here) { const ul = here.closest("ul"); ul.scrollLeft = here.getBoundingClientRect().left - ul.getBoundingClientRect().left - 20; }

  const house = document.querySelector(".hero-logo");
  if (house) house.classList.add("draw");

  const yr = document.getElementById("bill-yr"), mo = document.getElementById("bill-mo");
  if (yr && mo) {
    const set = annual => {
      yr.setAttribute("aria-pressed", annual); mo.setAttribute("aria-pressed", !annual);
      document.getElementById("pro-price").innerHTML = (annual ? "$8.33" : "$12.99") + "<small>/month</small>";
      document.getElementById("pro-per").textContent = annual ? "Billed yearly at $99.99" : "Billed monthly";
    };
    yr.addEventListener("click", () => set(true)); mo.addEventListener("click", () => set(false));
  }
})();
