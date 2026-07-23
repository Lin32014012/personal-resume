/**
 * personal-resume/js/main.js
 * 原生 JavaScript — 导航交互 + 回到顶部 + 滚动高亮
 */

(function () {
  "use strict";

  /* ========== Mobile Nav Toggle ========== */
  const navToggle = document.querySelector(".nav__toggle");
  const navInner = document.querySelector(".nav__inner");

  if (navToggle && navInner) {
    navToggle.addEventListener("click", function () {
      navInner.classList.toggle("open");
      const expanded = navInner.classList.contains("open");
      navToggle.setAttribute("aria-expanded", expanded);
      navToggle.textContent = expanded ? "✕" : "☰";
    });

    // Close mobile nav on link click
    navInner.addEventListener("click", function (e) {
      if (e.target.classList.contains("nav__link")) {
        navInner.classList.remove("open");
        navToggle.setAttribute("aria-expanded", false);
        navToggle.textContent = "☰";
      }
    });
  }

  /* ========== Scroll-based Active Nav Link ========== */
  const sections = document.querySelectorAll(".section[id]");
  const navLinks = document.querySelectorAll(".nav__link");

  function updateActiveLink() {
    let current = "";
    const scrollY = window.scrollY;

    sections.forEach(function (section) {
      const top = section.offsetTop - 100;
      if (scrollY >= top) {
        current = section.getAttribute("id");
      }
    });

    navLinks.forEach(function (link) {
      link.classList.remove("active");
      if (link.getAttribute("href") === "#" + current) {
        link.classList.add("active");
      }
    });
  }

  // Throttled scroll handler
  let scrollTimer = null;
  window.addEventListener("scroll", function () {
    if (scrollTimer) return;
    scrollTimer = setTimeout(function () {
      scrollTimer = null;
      updateActiveLink();
    }, 80);
  });

  // Initial call
  updateActiveLink();

  /* ========== Back to Top Button ========== */
  const backTopBtn = document.querySelector(".back-top");

  if (backTopBtn) {
    window.addEventListener("scroll", function () {
      if (window.scrollY > 400) {
        backTopBtn.classList.add("visible");
      } else {
        backTopBtn.classList.remove("visible");
      }
    });

    backTopBtn.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  /* ========== Intersection Observer for Fade-in ========== */
  if ("IntersectionObserver" in window) {
    const cards = document.querySelectorAll(".card, .skill-card, .contact-item");
    cards.forEach(function (card) {
      card.style.opacity = "0";
      card.style.transform = "translateY(16px)";
      card.style.transition = "opacity 0.4s ease, transform 0.4s ease";
    });

    const observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.style.opacity = "1";
            entry.target.style.transform = "translateY(0)";
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.15 }
    );

    cards.forEach(function (card) {
      observer.observe(card);
    });
  }

  /* ========== Console Credit ========== */
  console.log(
    "%c个人简历网站 %c— 由 Hermes Agent 生成",
    "color: #1a73e8; font-weight: bold; font-size: 14px;",
    "color: #5f6368; font-size: 12px;"
  );
})();
