(function () {
  const el = document.getElementById("chart-data");
  if (!el || !window.Chart) return;
  const data = JSON.parse(el.textContent), palette = ["#4f46e5", "#818cf8", "#a78bfa", "#6366f1", "#c4b5fd", "#312e81", "#f59e0b", "#10b981"];
  Chart.defaults.font.family = "'Plus Jakarta Sans', sans-serif";
  document.querySelectorAll("canvas[data-key]").forEach(c => {
    const d = data[c.dataset.key]; if (!d) return;
    const type = c.dataset.type || "bar", line = type === "line", pie = type === "doughnut";
    new Chart(c, { type, data: { labels: d.labels, datasets: [{ label: c.dataset.label || "Bookings", data: d.values,
        backgroundColor: line ? "rgba(79,70,229,.12)" : (d.colors || palette), borderColor: "#4f46e5", borderWidth: line ? 2 : 0,
        fill: line, tension: .35, borderRadius: pie ? 0 : 8, pointRadius: line ? 3 : 0 }] },
      options: { responsive: true, maintainAspectRatio: false, cutout: pie ? "65%" : undefined,
        plugins: { legend: { display: pie, position: "bottom" } },
        scales: pie ? {} : { y: { beginAtZero: true, ticks: { precision: 0 }, grid: { color: "#f0f0f6" } }, x: { grid: { display: false } } } } });
  });
})();
