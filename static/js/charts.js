// Draws every <canvas data-chart="radar|bar|hbar"> with Chart.js.
(function () {
  "use strict";
  if (typeof Chart === "undefined") return;
  var navy = "#0A1B3D", blue = "#2563EB", teal = "#0D9488";
  document.querySelectorAll("canvas[data-chart]").forEach(function (cv) {
    var type = cv.dataset.chart;
    var labels = JSON.parse(cv.dataset.labels);
    var values = JSON.parse(cv.dataset.values);
    var common = { responsive: true, plugins: { legend: { display: false } } };
    if (type === "radar") {
      new Chart(cv, {
        type: "radar",
        data: {
          labels: labels,
          datasets: [{
            label: cv.dataset.label,
            data: values,
            backgroundColor: "rgba(37, 99, 235, 0.20)",
            borderColor: blue,
            pointBackgroundColor: navy,
            borderWidth: 2
          }]
        },
        options: Object.assign({}, common, {
          scales: {
            r: {
              min: 0,
              max: 100,
              ticks: { stepSize: 25, backdropColor: "transparent" },
              pointLabels: { font: { size: 11 } }
            }
          }
        })
      });
    } else {
      var horizontal = type === "hbar";
      var colors = values.map(function (v) { return v >= 75 ? teal : v >= 50 ? blue : "#64748B"; });
      new Chart(cv, {
        type: "bar",
        data: {
          labels: labels,
          datasets: [{
            label: cv.dataset.label,
            data: values,
            backgroundColor: colors,
            borderRadius: 7,
            maxBarThickness: 32
          }]
        },
        options: Object.assign({}, common, {
          indexAxis: horizontal ? "y" : "x",
          scales: horizontal ? { x: { min: 0, max: 100 } } : { y: { min: 0, max: 100 } }
        })
      });
    }
  });
})();
