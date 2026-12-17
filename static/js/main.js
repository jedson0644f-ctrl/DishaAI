(function () {
  "use strict";
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || "";

  // Hero compass animation across real-world ability & opportunity areas
  var marks = document.getElementById("compass-marks");
  if (marks) {
    var items = [
      ["AI & Tech", "software, data, cybersecurity"],
      ["Design", "UI/UX, animation, branding"],
      ["Leadership", "entrepreneurship, management"],
      ["Science", "healthcare, biotech, research"],
      ["Hands-On", "EVs, robotics, solar, AgriTech"],
      ["Storytelling", "content creation, digital marketing"],
      ["Impact", "public policy, teaching, sports"]
    ];
    var NS = "http://www.w3.org/2000/svg", step = 360 / items.length, texts = [], ticks = [];
    items.forEach(function (it, i) {
      var a = (i * step - 90) * Math.PI / 180;
      var tick = document.createElementNS(NS, "line");
      tick.setAttribute("x1", 200 + Math.cos(a) * 104); tick.setAttribute("y1", 200 + Math.sin(a) * 104);
      tick.setAttribute("x2", 200 + Math.cos(a) * 118); tick.setAttribute("y2", 200 + Math.sin(a) * 118);
      tick.setAttribute("class", "tick"); marks.appendChild(tick); ticks.push(tick);
      var t = document.createElementNS(NS, "text");
      t.setAttribute("x", 200 + Math.cos(a) * 152); t.setAttribute("y", 205 + Math.sin(a) * 152);
      t.setAttribute("text-anchor", "middle"); t.textContent = it[0]; marks.appendChild(t); texts.push(t);
    });
    var needle = document.getElementById("needle"), caption = document.getElementById("compass-caption"), cur = 0;
    function point(i) {
      needle.style.transform = "rotate(" + (i * step) + "deg)";
      texts.forEach(function (t, k) { t.classList.toggle("active", k === i); ticks[k].classList.toggle("active", k === i); });
      caption.textContent = items[i][0] + ": " + items[i][1];
    }
    point(0);
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var angle = 0;
      setInterval(function () {
        cur = (cur + 1) % items.length;
        angle += step;
        needle.style.transform = "rotate(" + angle + "deg)";
        texts.forEach(function (t, k) { t.classList.toggle("active", k === cur); ticks[k].classList.toggle("active", k === cur); });
        caption.textContent = items[cur][0] + ": " + items[cur][1];
      }, 2600);
    }
  }

  // Show / hide password
  document.querySelectorAll(".toggle-pw").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = document.getElementById(btn.dataset.target);
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
      btn.firstElementChild.className = show ? "bi bi-eye-slash" : "bi bi-eye";
    });
  });

  // Light client-side form validation
  document.querySelectorAll("form.needs-check").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      var bad = false;
      form.querySelectorAll("input[required],select[required]").forEach(function (el) {
        var ok = el.checkValidity() && el.value.trim() !== "";
        el.classList.toggle("is-invalid", !ok);
        if (!ok) bad = true;
      });
      var pw = form.querySelector("#password"), pw2 = form.querySelector("#confirm_password");
      if (pw2 && pw.value !== pw2.value) { pw2.classList.add("is-invalid"); bad = true; }
      var subs = form.querySelectorAll('input[name="subjects"]');
      if (subs.length) {
        var n = form.querySelectorAll('input[name="subjects"]:checked').length;
        if (n < 1 || n > 4) { bad = true; alert("Pick 1 to 4 curiosity areas."); }
      }
      if (bad) e.preventDefault();
    });
  });

  // Copy share code
  document.querySelectorAll(".copy-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var text = document.querySelector(btn.dataset.copy).textContent.trim();
      (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(
        function () { btn.textContent = "Copied"; },
        function () { window.prompt("Copy this code:", text); }
      );
    });
  });

  // Save / Unsave career opportunity
  document.querySelectorAll(".save-career-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var key = btn.dataset.key;
      fetch("/careers/" + encodeURIComponent(key) + "/save", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify({})
      })
        .then(function (r) { if (!r.ok) throw new Error(); return r.json(); })
        .then(function (d) {
          btn.dataset.saved = d.saved ? "1" : "0";
          var icon = btn.querySelector("i");
          var label = btn.querySelector(".save-label");
          if (d.saved) {
            btn.classList.remove("btn-outline-disha");
            btn.classList.add("btn-disha");
            if (icon) icon.className = "bi bi-bookmark-fill me-1";
            if (label) label.textContent = "Saved";
          } else {
            btn.classList.remove("btn-disha");
            btn.classList.add("btn-outline-disha");
            if (icon) icon.className = "bi bi-bookmark me-1";
            if (label) label.textContent = "Save opportunity";
          }
        })
        .catch(function () { alert("Could not update saved opportunity. Please try again."); });
    });
  });

  // Roadmap checklist toggle (both Career Roadmap & Personal Development Roadmap)
  document.querySelectorAll(".step-check").forEach(function (box) {
    box.addEventListener("change", function () {
      var endpoint = box.dataset.endpoint || ("/roadmap/" + box.dataset.key + "/toggle");
      fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify({ step_id: box.dataset.step, done: box.checked })
      })
        .then(function (r) { if (!r.ok) throw new Error(); return r.json(); })
        .then(function (d) {
          var bar = document.getElementById("progress-bar");
          var txt = document.getElementById("progress-text");
          if (bar) bar.style.width = d.percent + "%";
          if (txt) txt.textContent = d.completed + " of " + d.total + " done (" + d.percent + "%)";
        })
        .catch(function () {
          box.checked = !box.checked;
          alert("Could not save your progress. Please try again.");
        });
    });
  });
})();
