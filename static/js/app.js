/* INTIMLY client-side v2 — toasts, swipe gestures, chat, nav. */
(function () {
  "use strict";

  /* ---- toast auto-dismiss (staggered) ---- */
  document.querySelectorAll(".flash").forEach(function (el, i) {
    setTimeout(function () {
      el.style.transition = "opacity .4s ease, transform .4s ease";
      el.style.opacity = "0";
      el.style.transform = "translateY(-12px)";
      setTimeout(function () { el.remove(); }, 420);
    }, 4400 + i * 500);
  });

  /* ---- confirm destructive actions ---- */
  document.querySelectorAll("[data-confirm]").forEach(function (el) {
    el.addEventListener("click", function (e) {
      if (!window.confirm(el.getAttribute("data-confirm"))) e.preventDefault();
    });
  });

  /* ---- chat: scroll to newest message ---- */
  var msgs = document.querySelector(".chat-msgs");
  if (msgs) requestAnimationFrame(function () { msgs.scrollTop = msgs.scrollHeight; });

  /* ---- swipe deck (discovery centerpiece) ---- */
  var stage = document.querySelector(".swipe-stage");
  if (stage) initSwipe(stage);

  function initSwipe(stage) {
    var cards = stage.querySelectorAll(".swipe-card");
    if (!cards.length) return;
    var top = cards[0];
    var THRESHOLD = 110;
    var startX = 0, startY = 0, dx = 0, dy = 0, dragging = false;

    function down(e) {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      dragging = true;
      startX = e.clientX; startY = e.clientY;
      top.classList.add("dragging");
      if (top.setPointerCapture) {
        try { top.setPointerCapture(e.pointerId); } catch (_) {}
      }
    }
    function move(e) {
      if (!dragging) return;
      dx = e.clientX - startX; dy = e.clientY - startY;
      top.style.transform =
        "translate(" + dx + "px," + (dy * 0.35) + "px) rotate(" + (dx / 16) + "deg)";
      top.classList.toggle("show-like", dx > 0);
      top.classList.toggle("show-nope", dx < 0);
    }
    function up() {
      if (!dragging) return;
      dragging = false;
      top.classList.remove("dragging");
      if (dx > THRESHOLD) finish("right");
      else if (dx < -THRESHOLD) finish("left");
      else {
        top.style.transform = "";
        top.classList.remove("show-like", "show-nope");
      }
      dx = dy = 0;
    }
    function finish(dir) {
      top.classList.add(dir === "right" ? "gone-right" : "gone-left");
      var form = top.querySelector(dir === "right" ? ".like-form" : ".pass-form");
      setTimeout(function () {
        if (form) form.submit();
        else window.location.reload();
      }, 280);
    }

    top.addEventListener("pointerdown", down);
    top.addEventListener("pointermove", move);
    top.addEventListener("pointerup", up);
    top.addEventListener("pointercancel", up);
    top.addEventListener("pointerleave", function () { if (dragging) up(); });

    /* control buttons act on the top card */
    var wrap = stage.closest(".swipe-wrap") || stage.parentElement;
    wrap.querySelectorAll(".swipe-controls .act").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var kind = btn.getAttribute("data-act");
        if (kind === "like" || kind === "pass") {
          top.classList.add(kind === "like" ? "gone-right" : "gone-left");
          var form = top.querySelector(kind === "like" ? ".like-form" : ".pass-form");
          setTimeout(function () { if (form) form.submit(); }, 240);
        }
      });
    });
  }

  /* ---- keyboard: Enter sends chat (form already does), Escape closes overlays ---- */
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      var open = document.querySelector("[data-overlay].open");
      if (open) open.classList.remove("open");
    }
  });
})();
