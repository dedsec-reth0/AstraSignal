// AstraSignal: shows the device-linking code from the URL fragment (#t=<unix seconds>&u=<sgnl://linkdevice...>)
// as a QR code. The fragment never leaves this browser: it is not sent to any server, and it is removed from the
// address bar as soon as it is read. Nothing is loaded from the network (see the Content-Security-Policy).
"use strict";

(function () {
  var ru = /^ru/i.test(navigator.language || "");
  var T = ru ? {
    title: "Привязка AstraSignal",
    lead: "Отсканируйте этот код в официальном Signal на телефоне.",
    steps: ["Не закрывайте AstraSignal надолго: код действует, пока он ждёт привязки.",
            "Откройте официальный Signal → Настройки → Связанные устройства → «+».",
            "Наведите камеру на этот экран."],
    left: function (s) { return "Код действителен ещё " + s + " с"; },
    expired: "Срок кода истёк. В AstraSignal нажмите «Показать код на компьютере» ещё раз.",
    missing: "Ссылка неполная. Откройте её из AstraSignal (кнопка «Показать код на компьютере»).",
    note: "Код рисуется прямо в этом браузере и никуда не отправляется."
  } : {
    title: "Link AstraSignal",
    lead: "Scan this code with the official Signal app on your phone.",
    steps: ["Keep AstraSignal waiting: the code works while it waits to be linked.",
            "Open the official Signal app → Settings → Linked devices → “+”.",
            "Point the camera at this screen."],
    left: function (s) { return "Code valid for " + s + " s"; },
    expired: "This code has expired. In AstraSignal tap “Show code on a computer” again.",
    missing: "This link is incomplete. Open it from AstraSignal (“Show code on a computer”).",
    note: "The code is drawn in this browser and is not sent anywhere."
  };

  var VALID_SECONDS = 85; // Signal's server closes a linking socket after 90 s.
  var $ = function (id) { return document.getElementById(id); };
  document.documentElement.lang = ru ? "ru" : "en";
  $("title").textContent = T.title;
  $("lead").textContent = T.lead;
  $("note").textContent = T.note;
  T.steps.forEach(function (s) { var li = document.createElement("li"); li.textContent = s; $("steps").appendChild(li); });

  var params = {};
  location.hash.replace(/^#/, "").split("&").forEach(function (kv) {
    var i = kv.indexOf("=");
    if (i > 0) params[kv.slice(0, i)] = decodeURIComponent(kv.slice(i + 1));
  });
  if (history.replaceState) history.replaceState(null, "", location.pathname);

  var url = params.u || "";
  if (url.indexOf("sgnl://linkdevice?") !== 0) {
    $("card").style.display = "none";
    $("timer").textContent = T.missing;
    $("timer").className = "timer error";
    return;
  }

  var qr = AstraQR.encode(url);
  var quiet = 4, scale = 10, px = (qr.size + quiet * 2) * scale;
  var canvas = $("qr");
  canvas.width = px; canvas.height = px;
  var g = canvas.getContext("2d");
  g.fillStyle = "#fff"; g.fillRect(0, 0, px, px);
  g.fillStyle = "#000";
  for (var y = 0; y < qr.size; y++) for (var x = 0; x < qr.size; x++) {
    if (qr.modules[y][x]) g.fillRect((x + quiet) * scale, (y + quiet) * scale, scale, scale);
  }

  var created = parseInt(params.t, 10) || Math.floor(Date.now() / 1000);
  function tick() {
    var left = created + VALID_SECONDS - Math.floor(Date.now() / 1000);
    if (left <= 0) {
      $("app").className = "expired";
      $("timer").textContent = T.expired;
      $("timer").className = "timer error";
      return;
    }
    $("timer").textContent = T.left(left);
    setTimeout(tick, 500);
  }
  tick();
})();
