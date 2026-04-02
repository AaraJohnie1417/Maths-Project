(() => {
  const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const body = document.body;
  const header = document.querySelector(".site-header");

  const onScroll = () => {
    if (!header) {
      return;
    }
    if (window.scrollY > 8) {
      header.classList.add("scrolled");
    } else {
      header.classList.remove("scrolled");
    }
  };
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  const revealTargets = Array.from(document.querySelectorAll(".reveal-up"));
  if (revealTargets.length) {
    if (prefersReduced || !("IntersectionObserver" in window)) {
      revealTargets.forEach((element) => element.classList.add("is-visible"));
    } else {
      const revealObserver = new IntersectionObserver(
        (entries, observer) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add("is-visible");
              observer.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.12, rootMargin: "0px 0px -8% 0px" }
      );
      revealTargets.forEach((element) => revealObserver.observe(element));
    }
  }

  const parallaxNodes = Array.from(document.querySelectorAll("[data-parallax]"));
  if (parallaxNodes.length && !prefersReduced) {
    let ticking = false;
    const updateParallax = () => {
      const y = window.scrollY;
      parallaxNodes.forEach((node) => {
        const ratio = Number(node.getAttribute("data-parallax")) || 0;
        node.style.transform = `translate3d(0, ${Math.round(y * ratio)}px, 0)`;
      });
      ticking = false;
    };
    const queueParallax = () => {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(updateParallax);
      }
    };
    updateParallax();
    window.addEventListener("scroll", queueParallax, { passive: true });
  }

  const flashMessages = Array.from(document.querySelectorAll(".flash"));
  if (flashMessages.length && !prefersReduced) {
    window.setTimeout(() => {
      flashMessages.forEach((message) => {
        message.style.transition = "opacity 350ms ease, transform 350ms ease";
        message.style.opacity = "0";
        message.style.transform = "translateY(-6px)";
        window.setTimeout(() => {
          message.remove();
        }, 360);
      });
    }, 4800);
  }

  body.classList.add("js-ready");
})();
