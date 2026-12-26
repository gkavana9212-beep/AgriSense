
/* AgriSense Smart Irrigation & Cloud ESP32 Telemetry */

document.addEventListener("DOMContentLoaded", () => {
  const meta = window.IRRIGATION_METADATA;
  if (!meta) return;

  const cropSelect = document.getElementById("irr-crop");
  const soilSelect = document.getElementById("irr-soil");
  const stageSelect = document.getElementById("irr-stage");
  const criticalHint = document.getElementById("stage-critical-hint");

  const state = {
    moisture_source: "Manual input",
    temperature_source: "Manual input",
    humidity_source: "Manual input",
    raw_sensor_value: null,
    manual_override: {
      moisture: false,
      temperature: false,
      humidity: false
    }
  };

  const mInput = document.getElementById("irr-moisture");
  const tInput = document.getElementById("irr-temp");
  const hInput = document.getElementById("irr-humidity");

  const statusBox = document.getElementById("esp32-status");
  const readButton = document.getElementById("read-esp32-btn");

  // Populate crops and soil types
  cropSelect.innerHTML = meta.crops
    .map(c => `<option value="${escapeHtml(c)}">${escapeHtml(titleCase(c))}</option>`)
    .join("");

  soilSelect.innerHTML = meta.soil_types
    .map(s => `<option value="${escapeHtml(s)}">${escapeHtml(titleCase(s))}</option>`)
    .join("");

  function updateStages() {
    const crop = cropSelect.value;
    const stages = meta.crop_stages[crop] || [];
    const criticals = meta.critical_stages[crop] || [];

    stageSelect.innerHTML = stages.map(st =>
      `<option value="${escapeHtml(st)}">
        ${escapeHtml(titleCase(st))}${criticals.includes(st) ? " ★ Critical" : ""}
      </option>`
    ).join("");

    updateCriticalBadge();
  }

  function updateCriticalBadge() {
    const criticals = meta.critical_stages[cropSelect.value] || [];

    if (criticals.includes(stageSelect.value)) {
      criticalHint.textContent = "Critical stage";
      criticalHint.style.color = "#b45309";
    } else {
      criticalHint.textContent = "";
    }
  }

  cropSelect.addEventListener("change", updateStages);
  stageSelect.addEventListener("change", updateCriticalBadge);

  // URL preselection
  const params = new URLSearchParams(window.location.search);
  const queryCrop = (params.get("crop") || "").toLowerCase();

  if (queryCrop && meta.crops.includes(queryCrop)) {
    cropSelect.value = queryCrop;
  }

  if (params.get("rainfall")) {
    document.getElementById("irr-rainfall").value = params.get("rainfall");
  }

  updateStages();

  function setTile(tileId, valId, srcId, barId, value, unit, sourceText, mode, pct) {
    const tile = document.getElementById(tileId);

    tile.classList.remove("live", "manual");
    if (mode) tile.classList.add(mode);

    document.getElementById(valId).textContent =
      value != null ? `${value}${unit}` : "—";

    document.getElementById(srcId).textContent = sourceText;

    if (barId) {
      document.getElementById(barId).style.width =
        `${Math.max(0, Math.min(100, Number(pct) || 0))}%`;
    }
  }

  function applyCloudReading(reading) {
    if (!reading) return;

    if (reading.moisture != null && !state.manual_override.moisture) {
      mInput.value = reading.moisture;
      state.moisture_source = "ESP32 via laptop (cloud)";
      document.getElementById("hint-moisture").textContent = "ESP32 LIVE";

      setTile(
        "tile-moisture", "val-moisture", "src-moisture",
        "bar-moisture", reading.moisture, "%",
        "Live ESP32 cloud reading", "live", reading.moisture
      );
    }

    if (reading.temperature != null && !state.manual_override.temperature) {
      tInput.value = reading.temperature;
      state.temperature_source = "DHT11 via ESP32 (cloud)";
      document.getElementById("hint-temp").textContent = "DHT11 LIVE";

      setTile(
        "tile-temp", "val-temp", "src-temp",
        "bar-temp", reading.temperature, "°C",
        "Live DHT11 cloud reading", "live",
        (reading.temperature / 50) * 100
      );
    }

    if (reading.humidity != null && !state.manual_override.humidity) {
      hInput.value = reading.humidity;
      state.humidity_source = "DHT11 via ESP32 (cloud)";
      document.getElementById("hint-humidity").textContent = "DHT11 LIVE";

      setTile(
        "tile-humidity", "val-humidity", "src-humidity",
        "bar-humidity", reading.humidity, "%",
        "Live DHT11 cloud reading", "live", reading.humidity
      );
    }

    if (reading.raw_value != null) {
      state.raw_sensor_value = reading.raw_value;
      document.getElementById("val-raw").textContent = reading.raw_value;
      document.getElementById("src-raw").textContent =
        "ESP32 raw sensor reading";
      document.getElementById("tile-raw").classList.add("live");
    }

    const samples = [
      `M:${reading.moisture_samples ?? 1}`,
      `T:${reading.temp_samples ?? 1}`,
      `H:${reading.humidity_samples ?? 1}`
    ];

    document.getElementById("sample-meta").textContent =
      samples.join(" · ") + " samples";

    if (statusBox) {
      statusBox.className = "callout callout-green mb-2";
      statusBox.textContent =
        "Connected to AgriSense cloud. Latest genuine ESP32 readings received.";
    }
  }

  async function fetchCloudReading(showMessage = false) {
    try {
      const { ok, data } = await apiFetch("/api/sensors/latest");

      if (!ok || !data.success || !data.reading) {
        if (showMessage && statusBox) {
          statusBox.className = "callout callout-amber mb-2";
          statusBox.textContent =
            "No saved ESP32 reading is available yet. Start esp32_bridge.py on your laptop.";
        }
        return;
      }

      applyCloudReading(data.reading);

      if (showMessage) {
        showToast("Latest ESP32 cloud readings loaded!");
      }
    } catch (error) {
      if (showMessage && statusBox) {
        statusBox.className = "callout callout-amber mb-2";
        statusBox.textContent = "Could not connect to the sensor cloud service.";
      }
    }
  }

  // Manual inputs override cloud readings for that field
  mInput.addEventListener("input", () => {
    state.manual_override.moisture = true;
    state.moisture_source = "Manual input";

    document.getElementById("hint-moisture").textContent = "Manual";

    if (mInput.value !== "") {
      setTile(
        "tile-moisture", "val-moisture", "src-moisture",
        "bar-moisture", mInput.value, "%",
        "Manual fallback input", "manual", Number(mInput.value)
      );
    }
  });

  tInput.addEventListener("input", () => {
    state.manual_override.temperature = true;
    state.temperature_source = "Manual input";

    document.getElementById("hint-temp").textContent = "Manual";

    if (tInput.value !== "") {
      setTile(
        "tile-temp", "val-temp", "src-temp",
        "bar-temp", tInput.value, "°C",
        "Manual fallback input", "manual",
        (Number(tInput.value) / 50) * 100
      );
    }
  });

  hInput.addEventListener("input", () => {
    state.manual_override.humidity = true;
    state.humidity_source = "Manual input";

    document.getElementById("hint-humidity").textContent = "Manual";

    if (hInput.value !== "") {
      setTile(
        "tile-humidity", "val-humidity", "src-humidity",
        "bar-humidity", hInput.value, "%",
        "Manual fallback input", "manual", Number(hInput.value)
      );
    }
  });

  // Load latest saved cloud reading on button click
  if (readButton) {
    readButton.addEventListener("click", async () => {
      readButton.disabled = true;
      readButton.textContent = "Loading cloud reading...";

      await fetchCloudReading(true);

      readButton.disabled = false;
      readButton.textContent = "Read Live ESP32";
    });
  }

  // Serial ports belong to the laptop, not the Render cloud server
  const refreshPortsButton = document.getElementById("refresh-ports-btn");

  if (refreshPortsButton) {
    refreshPortsButton.addEventListener("click", () => {
      showToast(
        "ESP32 is connected through your laptop bridge. Cloud serial-port scanning is not available.",
        "warning"
      );
    });
  }

  // Automatically refresh cloud readings every 5 seconds
  fetchCloudReading(false);
  setInterval(() => fetchCloudReading(false), 5000);

  // Submit irrigation analysis
  document.getElementById("irrigation-form").addEventListener("submit", async (e) => {
    e.preventDefault();

    const errorBox = document.getElementById("irr-error");
    errorBox.style.display = "none";

    const btn = document.getElementById("irr-submit");
    btn.disabled = true;
    btn.textContent = "Analyzing...";

    const payload = {
      crop: cropSelect.value,
      soil_type: soilSelect.value,
      growth_stage: stageSelect.value,
      rainfall: document.getElementById("irr-rainfall").value,
      moisture: mInput.value,
      temperature: tInput.value,
      humidity: hInput.value,
      moisture_source: state.moisture_source,
      temperature_source: tInput.value !== ""
        ? state.temperature_source : "Not provided",
      humidity_source: hInput.value !== ""
        ? state.humidity_source : "Not provided",
      raw_sensor_value: state.raw_sensor_value
    };

    const { ok, data } = await apiFetch("/api/irrigation/analyze", {
      method: "POST",
      body: JSON.stringify(payload)
    });

    btn.disabled = false;
    btn.textContent = "Generate Irrigation Advisory Report";

    if (!ok || !data.success) {
      errorBox.style.display = "flex";
      errorBox.textContent = data.error || "Analysis failed.";
      return;
    }

    const r = data.result;

    document.getElementById("irr-empty").style.display = "none";
    document.getElementById("irr-report").style.display = "block";

    const badge = document.getElementById("rep-badge");
    const banner = document.getElementById("rep-banner");

    badge.textContent = r.condition_label;

    if (r.severity === "high") {
      badge.className = "badge badge-danger mb-1";
      banner.style.background = "#fef2f2";
      banner.style.borderColor = "#fecaca";
    } else if (r.severity === "medium") {
      badge.className = "badge badge-amber mb-1";
      banner.style.background = "#fffbeb";
      banner.style.borderColor = "#fde68a";
    } else {
      badge.className = "badge badge-green mb-1";
      banner.style.background = "#f0fdf4";
      banner.style.borderColor = "#bbf7d0";
    }

    document.getElementById("rep-summary").textContent =
      r.recommendation_summary;

    document.getElementById("rep-sources").textContent =
      `Moisture: ${r.moisture}% (${r.moisture_source}) · Temp: ${
        r.temperature != null ? r.temperature + "°C" : "—"
      } · Humidity: ${
        r.humidity != null ? r.humidity + "%" : "—"
      } · Rain: ${r.rainfall} mm`;

    document.getElementById("rep-soil-advice").textContent =
      r.soil_advice;

    document.getElementById("rep-stage-advice").innerHTML = `
      <strong>${escapeHtml(r.priority_label)}</strong><br/>
      ${escapeHtml(r.stage_advice)}
    `;

    const alertsBox = document.getElementById("rep-alerts");

    if (r.alerts && r.alerts.length) {
      alertsBox.innerHTML = r.alerts.map(a => `
        <div class="callout ${
          a.level === "warning" ? "callout-amber" : "callout-sky"
        } mb-1" style="padding:0.7rem 0.9rem; font-size:0.83rem;">
          <div><strong>${escapeHtml(a.title)}:</strong>
          ${escapeHtml(a.message)}</div>
        </div>
      `).join("");
    } else {
      alertsBox.innerHTML = "";
    }

    document.getElementById("rep-steps").innerHTML =
      r.recommendation_steps
        .map(s => `<li>${escapeHtml(s)}</li>`)
        .join("");

    showToast("Irrigation advisory report generated!");
  });
});
