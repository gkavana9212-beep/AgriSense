/* Crop Price Prediction UI — honest preview (no fake market prices) */

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("price-form");
  const statusBox = document.getElementById("price-status-box");

  form?.addEventListener("submit", (e) => {
    e.preventDefault();
    const crop = document.getElementById("price-crop").value;
    const state = document.getElementById("price-state").value;
    const market = document.getElementById("price-market").value.trim();
    const period = document.getElementById("price-period").value;

    statusBox.className = "callout callout-amber";
    statusBox.style.textAlign = "left";
    statusBox.innerHTML = `
      <div>
        <div class="callout-title">Prediction Unavailable — Model Not Connected</div>
        <p class="small mb-1">
          Query captured for <strong>${escapeHtml(titleCase(crop))}</strong> at
          <strong>${escapeHtml(market)}, ${escapeHtml(state)}</strong>
          (<em>${escapeHtml(period)}</em>).
        </p>
        <p class="small mb-0">
          No ₹/quintal forecast is shown because a verified mandi dataset and trained
          price-prediction model have not been connected to AgriSense yet.
        </p>
      </div>
    `;
    showToast("Price model is not connected yet — no fake prices shown.", "warning");
  });
});
