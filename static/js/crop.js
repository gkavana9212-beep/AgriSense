
/* AI Crop Recommendation - ESP32 Live Sensor Integration */

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("crop-form");
  const errorBox = document.getElementById("crop-error");
  const submitBtn = document.getElementById("crop-submit");
  const emptyState = document.getElementById("crop-empty");
  const resultBox = document.getElementById("crop-result");

  const temperatureInput = document.getElementById("temperature");
  const humidityInput = document.getElementById("humidity");

  // Track manual edits so live readings do not overwrite them.
  let temperatureManuallyEdited = false;
  let humidityManuallyEdited = false;

  temperatureInput?.addEventListener("input", () => {
    temperatureManuallyEdited = true;
  });

  humidityInput?.addEventListener("input", () => {
    humidityManuallyEdited = true;
  });

  // Get genuine ESP32 readings from AgriSense cloud.
  async function updateCropSensorReadings() {
    try {
      const { ok, data } = await apiFetch("/api/sensors/latest");

      if (!ok || !data || !data.success || !data.reading) {
        return;
      }

      const reading = data.reading;

      if (
        !temperatureManuallyEdited &&
        temperatureInput &&
        reading.temperature !== null &&
        reading.temperature !== undefined &&
        Number.isFinite(Number(reading.temperature))
      ) {
        temperatureInput.value = reading.temperature;
      }

      if (
        !humidityManuallyEdited &&
        humidityInput &&
        reading.humidity !== null &&
        reading.humidity !== undefined &&
        Number.isFinite(Number(reading.humidity))
      ) {
        humidityInput.value = reading.humidity;
      }

    } catch (error) {
      console.error("Could not retrieve ESP32 crop readings:", error);
    }
  }

  // Load readings immediately when AI Crop Advisor opens.
  updateCropSensorReadings();

  // Refresh genuine cloud readings every 5 seconds.
  setInterval(updateCropSensorReadings, 5000);

  // Fill sample test inputs.
  document.querySelectorAll(".sample-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const sample = JSON.parse(btn.dataset.sample);

      Object.entries(sample).forEach(([key, val]) => {
        const el = document.getElementById(key);

        if (el) {
          el.value = val;

          if (key === "temperature") {
            temperatureManuallyEdited = true;
          }

          if (key === "humidity") {
            humidityManuallyEdited = true;
          }
        }
      });

      const inputNote = document.getElementById("input_note");

      if (inputNote) {
        inputNote.value = "Manual Test / Sample Entry";
      }

      showToast(
        "Sample test profile filled. Click Predict to run the real model.",
        "warning"
      );
    });
  });

  // AI crop prediction form.
  form?.addEventListener("submit", async (e) => {
    e.preventDefault();

    errorBox.style.display = "none";
    submitBtn.disabled = true;
    submitBtn.textContent = "Running Random Forest...";

    const payload = {
      N: document.getElementById("N").value,
      P: document.getElementById("P").value,
      K: document.getElementById("K").value,
      temperature: temperatureInput.value,
      humidity: humidityInput.value,
      ph: document.getElementById("ph").value,
      rainfall: document.getElementById("rainfall").value,
      input_note: document.getElementById("input_note").value,
    };

    try {
      const { ok, data } = await apiFetch("/api/predict-crop", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      if (!ok || !data.success) {
        errorBox.style.display = "flex";
        errorBox.textContent = data.error || "Prediction failed.";
        return;
      }

      const r = data.result;

      emptyState.style.display = "none";
      resultBox.style.display = "block";

      document.getElementById("res-crop-name").textContent =
        r.recommended_crop;

      document.getElementById("res-confidence").textContent =
        r.confidence != null ? `${r.confidence}%` : "N/A";

      document.getElementById("res-source-note").textContent =
        r.source_note;

      // Update irrigation handoff link.
      const irrLink = document.getElementById("send-to-irrigation");

      irrLink.href =
        `/smart-irrigation?crop=${encodeURIComponent(r.recommended_crop)}` +
        `&rainfall=${encodeURIComponent(r.inputs.rainfall)}`;

      // Render top 3 probability bars.
      const probsWrap = document.getElementById("res-probs");

      probsWrap.innerHTML = (r.top_predictions || [])
        .map(
          (item) => `
          <div class="prob-bar-row">
            <div class="prob-bar-label">
              <span>${escapeHtml(item.crop)}</span>
              <span class="font-mono">${item.probability}%</span>
            </div>
            <div class="prob-track">
              <div class="prob-fill"
                   style="width:${Math.max(item.probability, 2)}%">
              </div>
            </div>
          </div>`
        )
        .join("");

      // Render comparison table against real dataset averages.
      const tbody = document.querySelector("#res-compare-table tbody");
      const ideal = r.ideal_profile || {};

      const rows = [
        ["Nitrogen (N)", r.inputs.N, ideal.N],
        ["Phosphorus (P)", r.inputs.P, ideal.P],
        ["Potassium (K)", r.inputs.K, ideal.K],
        ["Soil pH", r.inputs.ph, ideal.ph],
        ["Temperature (°C)", r.inputs.temperature, ideal.temperature],
        ["Humidity (%)", r.inputs.humidity, ideal.humidity],
        ["Rainfall (mm)", r.inputs.rainfall, ideal.rainfall],
      ];

      tbody.innerHTML = rows
        .map(
          ([label, mine, avg]) => `
          <tr>
            <td>${label}</td>
            <td class="font-mono fw-600">${mine}</td>
            <td class="font-mono text-muted">
              ${avg != null ? avg : "—"}
            </td>
          </tr>`
        )
        .join("");

      showToast(`Recommended crop: ${titleCase(r.recommended_crop)}`);

    } catch (error) {
      errorBox.style.display = "flex";
      errorBox.textContent = "Could not connect to the crop prediction service.";
      console.error("Crop prediction error:", error);

    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Predict Recommended Crop";
    }
  });
});
