// Interactive Hidden Talent Lab AJAX handler & clue reveal.
(function () {
  "use strict";
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || "";

  // Interactive clue reveal in Root-Cause Detective
  document.querySelectorAll(".reveal-clue-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = document.getElementById(btn.dataset.target);
      if (target) target.hidden = false;
      btn.disabled = true;
      btn.textContent = "Clue inspected";
    });
  });

  // AJAX submit for each Hidden Talent activity card
  document.querySelectorAll(".talent-activity-form").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var key = form.dataset.activity;
      var payload = {};
      var fd = new FormData(form);
      fd.forEach(function (v, k) {
        if (k !== "csrf_token") payload[k] = v;
      });
      var btn = form.querySelector("button[type='submit']");
      if (btn) btn.disabled = true;

      fetch("/talents/submit/" + encodeURIComponent(key), {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify(payload)
      })
        .then(function (r) { if (!r.ok) throw new Error(); return r.json(); })
        .then(function (d) {
          if (btn) btn.disabled = false;
          var box = document.getElementById("result-" + key);
          if (box) {
            var badges = (d.tags || []).map(function (t) {
              return '<span class="badge badge-talent me-1"><i class="bi bi-stars me-1"></i>' + t + '</span>';
            }).join("");
            box.innerHTML =
              '<div class="alert alert-success mt-3 mb-0">' +
              '<div class="d-flex justify-content-between align-items-center mb-1">' +
              '<strong>Talent Signal: ' + d.score + '%</strong>' +
              '<div>' + badges + '</div></div>' +
              '<div class="small">' + d.evidence + '</div></div>';
            box.hidden = false;
          }
          var card = form.closest(".talent-card");
          if (card) card.classList.add("done");
          // Update summary count if present
          var countEl = document.getElementById("talent-completed-count");
          if (countEl && d.summary) {
            countEl.textContent = d.summary.completed_count + " of " + d.summary.total_activities + " labs completed";
          }
        })
        .catch(function () {
          if (btn) btn.disabled = false;
          alert("Please check your answers and try again.");
        });
    });
  });
})();
