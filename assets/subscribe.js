/* 梵音殿 OBENNO · 每日一偈邮件订阅（支持首页与各内页多处入口）
   数据存入本站 Worker 数据库；仅用于每日一句偈语，可随时退订。 */
(function () {
  "use strict";
  var boxes = Array.prototype.slice.call(document.querySelectorAll(".subscribe"));
  if (!boxes.length) return;
  var ENDPOINT = "https://count.obenno.com/subscribe";

  function setSay(box, t) {
    var say = box.querySelector(".sub-say");
    if (say) say.textContent = t;
  }

  function submit(box) {
    var input = box.querySelector(".sub-email"),
        btn = box.querySelector(".sub-btn");
    if (!input || !btn) return;
    var email = (input.value || "").trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      setSay(box, "请填写有效邮箱 · Please enter a valid email");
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
          setSay(box, d.status === "already"
            ? "这个邮箱已在名单中 · Already subscribed"
            : "已记下，每日一句偈语 · Subscribed");
        } else {
          setSay(box, "订阅未成功，请稍后再试 · Try again later");
          btn.disabled = false;
        }
      })
      .catch(function () {
        setSay(box, "网络异常，可写信至 hello@obenno.com · Email hello@obenno.com");
        btn.disabled = false;
      });
  }

  boxes.forEach(function (box) {
    var input = box.querySelector(".sub-email"),
        btn = box.querySelector(".sub-btn");
    if (!btn) return;
    // 探测后端是否可用；不可用时降级为提示，不作承诺
    fetch(ENDPOINT)
      .then(function (r) { if (!r.ok) throw new Error(); })
      .catch(function () {
        btn.disabled = true;
        setSay(box, "订阅通道准备中，可写信至 hello@obenno.com · subscribe by email for now");
      });
    btn.addEventListener("click", function () { submit(box); });
    if (input) input.addEventListener("keydown", function (e) { if (e.key === "Enter") submit(box); });
  });
})();
