// Step-by-step form used by Discover Yourself & Prove Your Skills.
(function () {
  "use strict";
  var form = document.querySelector("form[data-stepper]");
  if (!form) return;
  var steps = Array.prototype.slice.call(form.querySelectorAll(".step"));
  var prev = form.querySelector(".btn-prev");
  var next = form.querySelector(".btn-next");
  var submit = form.querySelector(".btn-submit");
  var label = form.querySelector(".step-label");
  var answered = form.querySelector(".answered-label");
  var bar = document.getElementById("stepbar");
  var isTest = form.getAttribute("action").indexOf("assessment") !== -1;
  var i = 0;

  function groupsOk(step, mark) {
    var ok = true;
    step.querySelectorAll("[data-qgroup]").forEach(function (g) {
      if (g.dataset.required !== "true") return;
      var num = g.querySelector('input[type="number"], input[type="text"]');
      var ta = g.querySelector("textarea");
      var done = g.querySelector("input[type='radio']:checked, input[type='checkbox']:checked") !== null
        || (num && num.value.trim() !== "")
        || (ta && ta.value.trim() !== "");
      if (mark) g.classList.toggle("invalid", !done);
      if (!done) ok = false;
    });
    return ok;
  }

  function counts() {
    var total = steps.reduce(function (n, s) { return n + s.querySelectorAll("[data-qgroup]").length; }, 0);
    var done = 0;
    steps.forEach(function (st) {
      st.querySelectorAll("[data-qgroup]").forEach(function (g) {
        var ta = g.querySelector("textarea");
        var num = g.querySelector('input[type="number"], input[type="text"]');
        if (g.querySelector("input:checked") || (ta && ta.value.trim()) || (num && num.value.trim())) {
          done++;
        }
      });
    });
    return { total: total, done: done };
  }

  function show(n) {
    i = n;
    steps.forEach(function (s, k) { s.hidden = k !== i; });
    prev.style.visibility = i === 0 ? "hidden" : "visible";
    next.hidden = i === steps.length - 1;
    submit.hidden = !next.hidden;
    label.textContent = (isTest ? "Step " : "Challenge ") + (i + 1) + " of " + steps.length;
    var c = counts();
    if (answered) answered.textContent = c.done + " of " + c.total + " completed";
    bar.style.width = Math.round((i + 1) / steps.length * 100) + "%";
    var err = steps[i].querySelector(".step-error");
    if (err) err.hidden = true;
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  next.addEventListener("click", function () {
    if (!groupsOk(steps[i], true)) {
      var err = steps[i].querySelector(".step-error");
      if (err) err.hidden = false;
      return;
    }
    show(i + 1);
  });

  prev.addEventListener("click", function () { if (i > 0) show(i - 1); });

  form.addEventListener("input", function (e) {
    var g = e.target.closest("[data-qgroup]");
    if (g) g.classList.remove("invalid");
    if (answered) {
      var c = counts();
      answered.textContent = c.done + " of " + c.total + " completed";
    }
  });
  form.addEventListener("change", function (e) {
    var g = e.target.closest("[data-qgroup]");
    if (g) g.classList.remove("invalid");
    if (answered) {
      var c = counts();
      answered.textContent = c.done + " of " + c.total + " completed";
    }
  });

  form.addEventListener("submit", function (e) {
    for (var k = 0; k < steps.length; k++) {
      if (!groupsOk(steps[k], true)) {
        e.preventDefault();
        show(k);
        var err = steps[k].querySelector(".step-error");
        if (err) err.hidden = false;
        return;
      }
    }
  });

  show(0);
})();
