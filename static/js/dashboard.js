/* Dashboard Charts — powered by REAL model & dataset statistics */

document.addEventListener("DOMContentLoaded", () => {
  const data = window.DATASET_SUMMARY;
  if (!data || typeof Chart === "undefined") return;

  // 1. Random Forest Feature Importances
  const impCtx = document.getElementById("importanceChart");
  if (impCtx && Array.isArray(data.feature_importances)) {
    const labelMap = {
      N: "Nitrogen (N)",
      P: "Phosphorus (P)",
      K: "Potassium (K)",
      temperature: "Temperature",
      humidity: "Humidity",
      ph: "Soil pH",
      rainfall: "Rainfall",
    };

    new Chart(impCtx, {
      type: "bar",
      data: {
        labels: data.feature_importances.map((item) => labelMap[item.feature] || item.feature),
        datasets: [
          {
            label: "Model Weight (%)",
            data: data.feature_importances.map((item) => item.importance),
            backgroundColor: [
              "#0b3b2c",
              "#14533c",
              "#15803d",
              "#16a34a",
              "#22c55e",
              "#4ade80",
              "#86efac",
            ],
            borderRadius: 8,
            borderSkipped: false,
          },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => ` ${ctx.parsed.x}% importance`,
            },
          },
        },
        scales: {
          x: {
            grid: { color: "#edf2eb" },
            ticks: { callback: (v) => `${v}%`, color: "#708479" },
          },
          y: {
            grid: { display: false },
            ticks: { color: "#13221b", font: { weight: "600" } },
          },
        },
      },
    });
  }

  // 2. Average NPK profile across 8 representative crops from Crop_recommendation.csv
  const npkCtx = document.getElementById("npkChart");
  if (npkCtx && Array.isArray(data.crop_profiles)) {
    const featured = ["rice", "maize", "cotton", "chickpea", "coffee", "banana", "mango", "jute"];
    const subset = data.crop_profiles.filter((c) => featured.includes(c.label));

    new Chart(npkCtx, {
      type: "bar",
      data: {
        labels: subset.map((c) => titleCase(c.label)),
        datasets: [
          { label: "Nitrogen (N)", data: subset.map((c) => c.N), backgroundColor: "#0b3b2c", borderRadius: 5 },
          { label: "Phosphorus (P)", data: subset.map((c) => c.P), backgroundColor: "#16a34a", borderRadius: 5 },
          { label: "Potassium (K)", data: subset.map((c) => c.K), backgroundColor: "#d97706", borderRadius: 5 },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: "bottom",
            labels: { boxWidth: 12, usePointStyle: true, color: "#485d52" },
          },
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: { color: "#485d52", font: { size: 11 } },
          },
          y: {
            grid: { color: "#edf2eb" },
            ticks: { color: "#708479" },
          },
        },
      },
    });
  }
});
