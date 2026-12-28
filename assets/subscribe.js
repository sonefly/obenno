/* 梵音殿 OBENNO · 每日一偈邮件订阅（支持首页与各内页多处入口）
   数据存入本站 Worker 数据库；仅用于每日一句偈语，可随时退订。
   区块带 data-lang="en" 时提示文案用英文，默认中文/双语。
   订阅成功后弹出佛语告慰框（模态）。 */
(function () {
  "use strict";
  var boxes = Array.prototype.slice.call(document.querySelectorAll(".subscribe"));
  if (!boxes.length) return;
  var ENDPOINT = "https://count.obenno.com/subscribe";
  var STATS = "https://count.obenno.com/count?key=hall-v4";

  var MSG = {
    zh: {
      invalid: "请填写有效邮箱 · Please enter a valid email",
      already: "这个邮箱已在名单中 · Already subscribed",
      ok: "已记下，每日一句偈语 · Subscribed",
      fail: "订阅未成功，请稍后再试 · Try again later",
      net: "网络异常，可写信至 hello@obenno.com · Email hello@obenno.com",
      offline: "订阅通道准备中，可写信至 hello@obenno.com · subscribe by email for now",
      modalNew: {
        title: "善哉",
        body: "已为您登记订阅，自此每日一句偈语，与您相约。愿善根增长，法喜充满。",
        foot: "可随时退订 · Unsubscribe anytime",
        close: "随缘 · Close"
      },
      modalAlready: {
        title: "善哉",
        body: "您已在每日一偈名单中，善缘早种，静候法音。",
        foot: "可随时退订 · Unsubscribe anytime",
        close: "随缘 · Close"
      }
    },
    en: {
      invalid: "Please enter a valid email",
      already: "This email is already subscribed",
      ok: "Subscribed — one verse a day",
      fail: "Subscription failed, please try again later",
      net: "Network issue, or write to hello@obenno.com",
      offline: "The subscription form is being set up; write to hello@obenno.com for now",
      modalNew: {
        title: "Sadhu",
        body: "You're subscribed. A verse will arrive each day, in peace and practice. May your practice grow and your mind be at ease.",
        foot: "Unsubscribe anytime.",
        close: "Close"
      },
      modalAlready: {
        title: "Sadhu",
        body: "You're already on the daily verse list. Good seeds already planted.",
        foot: "Unsubscribe anytime.",
        close: "Close"
      }
    }
  };

  function langOf(box) {
    return (box.dataset.lang || "zh").toLowerCase() === "en" ? "en" : "zh";
  }
  function msg(box, key) {
    return MSG[langOf(box)][key];
  }

  function setSay(box, t) {
    var say = box.querySelector(".sub-say");
    if (say) say.textContent = t;
  }

  // 「已有 N 位读者同修」——让人看到不是第一个来的人（数字来自 Worker 的订阅名单，不含邮箱）
  var peers = 0;
  function peersPrefix(n, lang) {
    if (n < 1) return "";
    if (lang === "en") return (n === 1 ? "1 reader" : n + " readers") + " on the daily verse · ";
    return "已有 " + n + " 位读者同修 · ";
  }
  function paintPeers(box, delta) {
    var say = box.querySelector(".sub-say");
    if (!say || !peers) return;
    var n = peers + (delta || 0);
    var base = say.getAttribute("data-base");
    if (base === null) { base = say.textContent; say.setAttribute("data-base", base); }
    say.textContent = peersPrefix(n, langOf(box)) + base;
  }
  function loadPeers() {
    fetch(STATS)
      .then(function (r) { return r.json(); })
      .then(function (d) {
        peers = parseInt((d && d.subs) || 0, 10) || 0;
        boxes.forEach(function (b) { paintPeers(b, 0); });
      })
      .catch(function () {});
  }

  function openModal(box, kind) {
    var L = MSG[langOf(box)][kind];
    var old = document.querySelector(".sub-overlay");
    if (old) old.parentNode.removeChild(old);

    var overlay = document.createElement("div");
    overlay.className = "sub-overlay";
    overlay.setAttribute("role", "dialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.setAttribute("aria-label", L.title);

    var card = document.createElement("div");
    card.className = "sub-modal";

    var title = document.createElement("h3");
    title.className = "sub-modal-title";
    title.textContent = L.title;

    var body = document.createElement("p");
    body.className = "sub-modal-body";
    body.textContent = L.body;

    var foot = document.createElement("p");
    foot.className = "sub-modal-foot";
    foot.textContent = L.foot;

    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "sub-modal-close";
    closeBtn.textContent = L.close;

    card.appendChild(title);
    card.appendChild(body);
    card.appendChild(foot);
    card.appendChild(closeBtn);
    overlay.appendChild(card);
    document.body.appendChild(overlay);

    function close() {
      if (overlay.parentNode) overlay.parentNode.removeChild(overlay);
      document.removeEventListener("keydown", onKey);
      var input = box.querySelector(".sub-email");
      if (input) input.focus();
    }
    function onKey(e) { if (e.key === "Escape") close(); }

    closeBtn.addEventListener("click", close);
    overlay.addEventListener("click", function (e) { if (e.target === overlay) close(); });
    document.addEventListener("keydown", onKey);
    closeBtn.focus();
  }

  function submit(box) {
    var input = box.querySelector(".sub-email"),
        btn = box.querySelector(".sub-btn");
    if (!input || !btn) return;
    var email = (input.value || "").trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      setSay(box, msg(box, "invalid"));
      return;
    }
    btn.disabled = true;
    fetch(ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: email })
    })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d.ok) {
          var already = d.status === "already";
          setSay(box, already ? msg(box, "already") : msg(box, "ok"));
          paintPeers(box, already ? 0 : 1);
          openModal(box, already ? "modalAlready" : "modalNew");
        } else {
          setSay(box, msg(box, "fail"));
          btn.disabled = false;
        }
      })
      .catch(function () {
        setSay(box, msg(box, "net"));
        btn.disabled = false;
      });
  }

  boxes.forEach(function (box) {
    var input = box.querySelector(".sub-email"),
        btn = box.querySelector(".sub-btn");
    if (!btn) return;
    // 探测后端是否可用；不可用时降级为提示，不作承诺
    fetch(ENDPOINT)
      .then(function (r) { if (!r.ok) throw new Error(); loadPeers(); })
      .catch(function () {
        btn.disabled = true;
        setSay(box, msg(box, "offline"));
      });
    btn.addEventListener("click", function () { submit(box); });
    if (input) input.addEventListener("keydown", function (e) { if (e.key === "Enter") submit(box); });
  });

  // 正文末尾的「读完引导」：仅在经文页自动出现，点击即滚到页脚订阅框并聚焦邮箱
  // 这样不必改动 114 个经文页，只维护这一处脚本
  (function injectReadNext() {
    if (location.pathname.indexOf("/sutra/") !== 0) return;
    if (document.querySelector(".read-next")) return;
    var art = document.querySelector("article");
    if (!art) return;

    var box = document.querySelector(".subscribe");
    if (box && !box.id) box.id = "subscribe";

    var aside = document.createElement("aside");
    aside.className = "read-next";
    aside.setAttribute("aria-label", "每日一偈订阅");
    aside.innerHTML = '<p>此卷读讫。若愿每日再添一句偈语，留一邮箱即可，日寄一封，随时可退。</p>'
      + '<a href="#subscribe">订阅每日一偈 ↓<span class="rn-en">One verse a day by email — unsubscribe anytime</span></a>';

    var anchor = document.querySelector("blockquote.cite");
    if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(aside, anchor);
    else if (art.parentNode) art.parentNode.insertBefore(aside, art.nextSibling);
    else return;

    var link = aside.querySelector("a");
    if (link) link.addEventListener("click", function (e) {
      var sub = document.querySelector(".subscribe");
      if (!sub) return;
      e.preventDefault();
      sub.scrollIntoView({ behavior: "smooth", block: "center" });
      var input = sub.querySelector(".sub-email");
      if (input) setTimeout(function () {
        try { input.focus({ preventScroll: true }); } catch (err) { input.focus(); }
      }, 420);
    });
  })();
})();
