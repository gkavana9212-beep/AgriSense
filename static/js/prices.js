
/* AgriSense — AI Crop Price Prediction */

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("price-form");
  const cropSelect = document.getElementById("price-crop");
  const stateSelect = document.getElementById("price-state");
  const marketSelect = document.getElementById("price-market");
  const dateInput = document.getElementById("price-date");
  const submitButton = document.getElementById("price-submit");
  const statusBox = document.getElementById("price-status-box");
  const loadMessage = document.getElementById("price-load-message");

  if (!form || !cropSelect || !stateSelect || !marketSelect ||
      !dateInput || !submitButton || !statusBox) {
    console.error("Price prediction page elements are missing.");
    return;
  }

  let optionsLoaded = false;

  function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;",
      '"': "&quot;", "'": "&#039;"
    })[c]);
  }

  function showMessage(message) {
    statusBox.className = "callout callout-amber";
    statusBox.style.textAlign = "left";
    statusBox.innerHTML = `<p class="small mb-0">${escapeHtml(message)}</p>`;
  }

  function setOptions(select, items, placeholder) {
    select.replaceChildren();

    const first = document.createElement("option");
    first.value = "";
    first.textContent = placeholder;
    select.appendChild(first);

    items.forEach(item => {
      const option = document.createElement("option");
      option.value = item;
      option.textContent = item;
      select.appendChild(option);
    });
  }

  function formatRupees(value) {
    return Number(value).toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  }

  async function loadPriceOptions() {
    try {
      loadMessage.textContent = "Loading crops and mandi markets...";

      const response = await fetch("/api/price-options");
      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.error || "Could not load price options.");
      }

      // IMPORTANT: API response contains the options inside result.data
      const options = result.data;

      if (!options) {
        throw new Error("Price options data is missing.");
      }

      setOptions(cropSelect, options.crops || [], "Select crop");
      setOptions(stateSelect, options.states || [], "Select state");
      setOptions(marketSelect, options.markets || [], "Select mandi market");

      if (options.states?.length === 1) {
        stateSelect.value = options.states[0];
      }

      dateInput.min = options.start_date || "";
      dateInput.max = options.end_date || "";
      dateInput.value = options.end_date || "";
      dateInput.disabled = false;

      submitButton.disabled = false;
      optionsLoaded = true;

      loadMessage.textContent =
        `Available data: ${options.start_date} to ${options.end_date}.`;

    } catch (error) {
      console.error("Price options error:", error);
      loadMessage.textContent = "Unable to load price options.";
      showMessage(error.message);
    }
  }

  function displayPrediction(result) {
    const validation = result.validation || {};

    statusBox.className = "callout callout-forest";
    statusBox.style.textAlign = "left";

    statusBox.innerHTML = `
      <div>
        <div class="badge badge-forest mb-2">
          AI Prediction Generated
        </div>

        <p class="small text-secondary mb-1">Estimated modal price</p>

        <h2 style="font-size:2rem;margin:0.2rem 0 0.5rem;">
          ₹${formatRupees(result.estimated_price)}
        </h2>

        <p class="small mb-3">Per quintal</p>

        <div class="table-wrap">
          <table>
            <tbody>
              <tr><th>Crop</th><td>${escapeHtml(result.crop)}</td></tr>
              <tr><th>State</th><td>${escapeHtml(result.state)}</td></tr>
              <tr><th>District</th><td>${escapeHtml(result.district)}</td></tr>
              <tr><th>Market</th><td>${escapeHtml(result.market)}</td></tr>
              <tr><th>Date</th><td>${escapeHtml(result.date)}</td></tr>
              <tr><th>Model</th><td>${escapeHtml(result.model)}</td></tr>
              <tr><th>Validation Records</th><td>${escapeHtml(validation.validation_records ?? "N/A")}</td></tr>
              <tr><th>Validation MAE</th><td>${validation.validation_mae == null ? "N/A" : "₹" + formatRupees(validation.validation_mae)}</td></tr>
              <tr><th>Validation Error</th><td>${validation.validation_error_percent == null ? "N/A" : escapeHtml(validation.validation_error_percent) + "%"}</td></tr>
              <tr><th>Baseline Improvement</th><td>${validation.baseline_improvement_percent == null ? "N/A" : escapeHtml(validation.baseline_improvement_percent) + "%"}</td></tr>
            </tbody>
          </table>
        </div>

        <p class="small mt-3 mb-0">
          <strong>Warning:</strong>
          ${escapeHtml(result.warning || "Experimental historical model estimate.")}
        </p>
      </div>
    `;

    if (typeof showToast === "function") {
      showToast("AI price estimate generated successfully.", "success");
    }
  }

  form.addEventListener("submit", async event => {
    event.preventDefault();

    if (!optionsLoaded) {
      showMessage("Price options are still loading.");
      return;
    }

    const requestData = {
      crop: cropSelect.value,
      state: stateSelect.value,
      market: marketSelect.value,
      date: dateInput.value
    };

    if (!requestData.crop || !requestData.state ||
        !requestData.market || !requestData.date) {
      showMessage("Please select all four fields.");
      return;
    }

    if ((dateInput.min && requestData.date < dateInput.min) ||
        (dateInput.max && requestData.date > dateInput.max)) {
      showMessage("Please select a date within the available dataset period.");
      return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Generating AI Estimate...";

    statusBox.className = "empty-state";
    statusBox.textContent = "Please wait. AI model is generating your estimate...";

    try {
      const response = await fetch("/api/predict-price", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestData)
      });

      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.error || "Prediction could not be generated.");
      }

      // Also support an API response wrapped in a data object.
      displayPrediction(result.data || result);

    } catch (error) {
      console.error("Price prediction error:", error);
      showMessage(error.message);

      if (typeof showToast === "function") {
        showToast("Price prediction failed.", "warning");
      }

    } finally {
      submitButton.disabled = false;
      submitButton.textContent = "Generate AI Price Estimate";
    }
  });

  loadPriceOptions();
});
