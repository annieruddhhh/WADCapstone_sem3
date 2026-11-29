// Snapgram — small progressive enhancements. Every feature also works without
// JavaScript because the forms post to normal Django views.
(function () {
  "use strict";

  function csrfToken(form) {
    var input = form.querySelector("input[name=csrfmiddlewaretoken]");
    return input ? input.value : "";
  }

  function ajaxPost(form) {
    return fetch(form.action, {
      method: "POST",
      headers: { "X-CSRFToken": csrfToken(form), "X-Requested-With": "XMLHttpRequest" },
      credentials: "same-origin",
    }).then(function (res) {
      if (res.status === 401) {
        return res.json().then(function (data) {
          window.location.href = data.login_url + "?next=" + encodeURIComponent(window.location.pathname);
          throw new Error("login required");
        });
      }
      if (!res.ok) throw new Error("Request failed");
      return res.json();
    });
  }

  // ---- Like / save without page reload -----------------------------------
  function setLiked(postId, liked, count) {
    document.querySelectorAll('.js-like[data-post="' + postId + '"] .like-btn').forEach(function (btn) {
      btn.classList.toggle("liked", liked);
      btn.setAttribute("aria-pressed", liked ? "true" : "false");
      if (liked) { btn.classList.remove("pop"); void btn.offsetWidth; btn.classList.add("pop"); }
    });
    document.querySelectorAll('[data-like-count="' + postId + '"]').forEach(function (el) {
      el.textContent = Number(count).toLocaleString();
    });
  }

  document.addEventListener("submit", function (e) {
    var form = e.target;
    if (form.matches(".js-like")) {
      e.preventDefault();
      ajaxPost(form).then(function (d) { setLiked(form.dataset.post, d.liked, d.count); }).catch(function () {});
    } else if (form.matches(".js-save")) {
      e.preventDefault();
      ajaxPost(form).then(function (d) {
        var btn = form.querySelector(".save-btn");
        btn.classList.toggle("saved", d.saved);
        btn.setAttribute("aria-pressed", d.saved ? "true" : "false");
      }).catch(function () {});
    } else if (form.dataset.confirm && !window.confirm(form.dataset.confirm)) {
      e.preventDefault();
    }
  });

  // ---- Double-tap / double-click an image to like ------------------------
  document.querySelectorAll("[data-double-like]").forEach(function (media) {
    media.addEventListener("dblclick", function () {
      var id = media.dataset.doubleLike;
      var burst = media.querySelector(".burst");
      if (burst) { burst.classList.remove("play"); void burst.offsetWidth; burst.classList.add("play"); }
      var form = document.querySelector('.js-like[data-post="' + id + '"]');
      var btn = form && form.querySelector(".like-btn");
      if (form && btn && !btn.classList.contains("liked")) {
        ajaxPost(form).then(function (d) { setLiked(id, d.liked, d.count); }).catch(function () {});
      }
    });
  });

  // ---- Header profile dropdown -------------------------------------------
  document.querySelectorAll("[data-dropdown]").forEach(function (btn) {
    var wrap = btn.closest(".dropdown");
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = wrap.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("click", function () {
      wrap.classList.remove("open");
      btn.setAttribute("aria-expanded", "false");
    });
  });

  // ---- Toast messages auto-dismiss ---------------------------------------
  document.querySelectorAll(".toast").forEach(function (toast) {
    function hide() { toast.classList.add("hide"); setTimeout(function () { toast.remove(); }, 300); }
    toast.querySelector(".toast-close").addEventListener("click", hide);
    setTimeout(hide, 4500);
  });

  // ---- Image preview on create post / story ------------------------------
  document.querySelectorAll("input[data-preview]").forEach(function (input) {
    var zone = input.closest(".drop-zone");
    var img = zone.querySelector(".preview");
    var hint = zone.querySelector(".drop-hint");
    function show(file) {
      if (!file || !file.type.startsWith("image/")) return;
      img.src = URL.createObjectURL(file);
      img.hidden = false;
      hint.hidden = true;
    }
    input.addEventListener("change", function () { show(input.files[0]); });
    ["dragenter", "dragover"].forEach(function (ev) {
      zone.addEventListener(ev, function (e) { e.preventDefault(); zone.classList.add("dragover"); });
    });
    ["dragleave", "drop"].forEach(function (ev) {
      zone.addEventListener(ev, function () { zone.classList.remove("dragover"); });
    });
    zone.addEventListener("drop", function (e) {
      e.preventDefault();
      if (e.dataTransfer.files.length) { input.files = e.dataTransfer.files; show(input.files[0]); }
    });
  });

  // ---- Sidebar search panel ----------------------------------------------
  var panel = document.getElementById("search-panel");
  document.querySelectorAll("[data-search-toggle]").forEach(function (link) {
    link.addEventListener("click", function (e) {
      if (!panel || window.innerWidth < 768) return; // phones: just go to Explore
      e.preventDefault();
      panel.hidden = !panel.hidden;
      link.classList.toggle("active", !panel.hidden);
      if (!panel.hidden) panel.querySelector("input").focus();
    });
  });
  document.addEventListener("click", function (e) {
    if (panel && !panel.hidden && !panel.contains(e.target) && !e.target.closest("[data-search-toggle]")) {
      panel.hidden = true;
      document.querySelectorAll("[data-search-toggle]").forEach(function (l) { l.classList.remove("active"); });
    }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && panel && !panel.hidden) panel.hidden = true;
  });

  // ---- Stories row arrows --------------------------------------------------
  var strip = document.querySelector("[data-stories]");
  if (strip) {
    var left = document.querySelector('[data-stories-scroll="-1"]');
    var right = document.querySelector('[data-stories-scroll="1"]');
    var sync = function () {
      left.hidden = strip.scrollLeft < 4;
      right.hidden = strip.scrollLeft + strip.clientWidth >= strip.scrollWidth - 4;
    };
    [left, right].forEach(function (btn) {
      btn.addEventListener("click", function () {
        strip.scrollBy({ left: Number(btn.dataset.storiesScroll) * strip.clientWidth * 0.8 });
      });
    });
    strip.addEventListener("scroll", sync);
    window.addEventListener("resize", sync);
    sync();
  }

  // ---- Keep chat scrolled to newest message ------------------------------
  document.querySelectorAll("[data-scroll-bottom]").forEach(function (el) { el.scrollTop = el.scrollHeight; });

  // ---- Story player -------------------------------------------------------
  var player = document.querySelector("[data-story-player]");
  if (player) {
    var imgs = player.querySelectorAll(".story-img");
    var bars = player.querySelectorAll(".story-progress i");
    var timeEl = player.querySelector("[data-story-time]");
    var DURATION = 5000, index = 0, start = 0, raf = null, paused = false, elapsedAtPause = 0;

    function finish() { window.location.href = player.dataset.next; }
    function show(i) {
      if (i < 0) i = 0;
      if (i >= imgs.length) return finish();
      index = i;
      imgs.forEach(function (img, n) { img.hidden = n !== i; });
      bars.forEach(function (bar, n) { bar.style.width = n < i ? "100%" : "0%"; });
      if (timeEl) timeEl.textContent = imgs[i].dataset.time;
      start = performance.now();
      elapsedAtPause = 0;
    }
    function tick(now) {
      if (!paused) {
        var p = Math.min(1, (now - start) / DURATION);
        bars[index].style.width = (p * 100) + "%";
        if (p >= 1) show(index + 1);
      }
      raf = requestAnimationFrame(tick);
    }
    player.querySelector("[data-story-next]").addEventListener("click", function () { show(index + 1); });
    player.querySelector("[data-story-prev]").addEventListener("click", function () { show(index - 1); });
    var reply = player.querySelector(".story-reply input");
    if (reply) {
      reply.addEventListener("focus", function () { paused = true; elapsedAtPause = performance.now() - start; });
      reply.addEventListener("blur", function () { paused = false; start = performance.now() - elapsedAtPause; });
    }
    document.addEventListener("keydown", function (e) {
      if (document.activeElement === reply) return;
      if (e.key === "ArrowRight") show(index + 1);
      if (e.key === "ArrowLeft") show(index - 1);
      if (e.key === "Escape") window.location.href = player.querySelector(".story-close").href;
    });
    show(0);
    raf = requestAnimationFrame(tick);
  }
})();
