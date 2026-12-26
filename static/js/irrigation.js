/* Smart Irrigation & ESP32 Telemetry Logic */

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
  };

  // Populate crops & soil types
  cropSelect.innerHTML = meta.crops
    .map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(titleCase(c))}</option>`)
    .join("");
  soilSelect.innerHTML = meta.soil_types
    .map((s) => `<option value="${escapeHtml(s)}">${escapeHtml(titleCase(s))}</option>`)
    .join("");

  function updateStages() {
    const crop = cropSelect.value;
    const stages = meta.crop_stages[crop] || [];
    const criticals = meta.critical_stages[crop] || [];
    stageSelect.innerHTML = stages
      .map(
        (st) =>
          `<option value="${escapeHtml(st)}">${escapeHtml(titleCase(st))}${
            criticals.includes(st) ? " ★ Critical" : ""
          }</option>`
      )
      .join("");
    updateCriticalBadge();
  }

  function updateCriticalBadge() {
    const crop = cropSelect.value;
    const criticals = meta.critical_stages[crop] || [];
    if (criticals.includes(stageSelect.value)) {
      criticalHint.textContent = "Critical stage";
      criticalHint.style.color = "#b45309";
    } else {
      criticalHint.textContent = "";
    }
  }

  cropSelect.addEventListener("change", updateStages);
  stageSelect.addEventListener("change", updateCriticalBadge);

  // Pre-select crop & rainfall from URL query string (e.g., from Crop Recommendation page)
  const params = new URLSearchParams(window.location.search);
  const queryCrop = (params.get("crop") || "").toLowerCase();
  if (queryCrop && meta.crops.includes(queryCrop)) {
    cropSelect.value = queryCrop;
  }
  if (params.get("rainfall")) {
    document.getElementById("irr-rainfall").value = params.get("rainfall");
  }
  updateStages();

  // Track manual edits cleanly so we NEVER mislabel manual input as ESP32 data
  const mInput = document.getElementById("irr-moisture");
  const tInput = document.getElementById("irr-temp");
  const hInput = document.getElementById("irr-humidity");

  function setTile(tileId, valId, srcId, barId, value, unit, sourceText, mode, pct) {
    const tile = document.getElementById(tileId);
    tile.classList.remove("live", "manual");
    if (mode) tile.classList.add(mode);
    document.getElementById(valId).textContent = value != null ? `${value}${unit}` : "—";
    document.getElementById(srcId).textContent = sourceText;
    if (barId) {
      document.getElementById(barId).style.width = `${Math.max(0, Math.min(100, pct || 0))}%`;
    }
  }

  mInput.addEventListener("input", () => {
    state.moisture_source = "Manual input";
    document.getElementById("hint-moisture").textContent = "Manual";
    if (mInput.value !== "") {
      setTile("tile-moisture", "val-moisture", "src-moisture", "bar-moisture", mInput.value, "%", "Manual fallback input", "manual", Number(mInput.value));
    }
  });
  tInput.addEventListener("input", () => {
    state.temperature_source = "Manual input";
    document.getElementById("hint-temp").textContent = "Manual";
    if (tInput.value !== "") {
      setTile("tile-temp", "val-temp", "src-temp", "bar-temp", tInput.value, "°C", "Manual fallback input", "manual", (Number(tInput.value) / 50) * 100);
    }
  });
  hInput.addEventListener("input", () => {
    state.humidity_source = "Manual input";
    document.getElementById("hint-humidity").textContent = "Manual";
    if (hInput.value !== "") {
      setTile("tile-humidity", "val-humidity", "src-humidity", "bar-humidity", hInput.value, "%", "Manual fallback input", "manual", Number(hInput.value));
    }
  });

  // Refresh serial ports
  document.getElementById("refresh-ports-btn").addEventListener("click", async () => {
    const { ok, data } = await apiFetch("/api/irrigation/ports");
    const select = document.getElementById("serial-port");
    if (ok && data.ports && data.ports.length) {
      select.innerHTML = data.ports
        .map((p) => `<option value="${escapeHtml(p.device)}">${escapeHtml(p.device)} — ${escapeHtml(p.description.slice(0, 28))}</option>`)
        .join("");
      showToast(`Found ${data.ports.length} serial port(s).`);
    } else {
      select.innerHTML = `<option value="COM5">COM5 (not detected)</option>`;
      showToast("No serial ports detected.", "warning");
    }
  });

  // Read live ESP32 serial data
  document.getElementById("read-esp32-btn").addEventListener("click", async () => {
    const btn = document.getElementById("read-esp32-btn");
    const statusBox = document.getElementById("esp32-status");
    const port = document.getElementById("serial-port").value || "COM5";

    btn.disabled = true;
    btn.textContent = "Reading ESP32...";
    statusBox.className = "callout callout-sky mb-2";
    statusBox.textContent = `Connecting to ${port} at 115200 baud (up to 15s timeout). Please wait...`;

    const { ok, data } = await apiFetch("/api/irrigation/read-esp32", {
      method: "POST",
      body: JSON.stringify({ port, baudrate: 115200, samples: 5, timeout: 15 }),
    });

    btn.disabled = false;
    btn.textContent = "Read Live ESP32";

    if (!ok || !data.success) {
      statusBox.className = "callout callout-amber mb-2";
      statusBox.textContent = data.error || "Could not read live ESP32 data. No fake values were loaded.";
      showToast("ESP32 reading unavailable. Enter manual values if needed.", "warning");
      return;
    }

    statusBox.className = "callout callout-green mb-2";
    statusBox.textContent = `Live reading captured from ${data.port} (median values). ${data.calibration_note}`;

    if (data.moisture != null) {
      mInput.value = data.moisture;
      state.moisture_source = "ESP32 (live serial)";
      document.getElementById("hint-moisture").textContent = "ESP32";
      setTile("tile-moisture", "val-moisture", "src-moisture", "bar-moisture", data.moisture, "%", `ESP32 · ${data.moisture_samples} samples`, "live", data.moisture);
    }
    if (data.temperature != null) {
      tInput.value = data.temperature;
      state.temperature_source = "DHT11 (live serial)";
      document.getElementById("hint-temp").textContent = "DHT11";
      setTile("tile-temp", "val-temp", "src-temp", "bar-temp", data.temperature, "°C", `DHT11 · ${data.temp_samples} samples`, "live", (data.temperature / 50) * 100);
    }
    if (data.humidity != null) {
      hInput.value = data.humidity;
      state.humidity_source = "DHT11 (live serial)";
      document.getElementById("hint-humidity").textContent = "DHT11";
      setTile("tile-humidity", "val-humidity", "src-humidity", "bar-humidity", data.humidity, "%", `DHT11 · ${data.humidity_samples} samples`, "live", data.humidity);
    }
    if (data.raw_value != null) {
      state.raw_sensor_value = data.raw_value;
      document.getElementById("val-raw").textContent = data.raw_value;
      document.getElementById("src-raw").textContent = `Median raw reading (${data.port})`;
      document.getElementById("tile-raw").classList.add("live");
    }
    document.getElementById("sample-meta").textContent =
      `M:${data.moisture_samples} · T:${data.temp_samples} · H:${data.humidity_samples} samples`;

    showToast(`Live ESP32 data captured from ${data.port}!`);
  });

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
      temperature_source: tInput.value !== "" ? state.temperature_source : "Not provided",
      humidity_source: hInput.value !== "" ? state.humidity_source : "Not provided",
      raw_sensor_value: state.raw_sensor_value,
    };

    const { ok, data } = await apiFetch("/api/irrigation/analyze", {
      method: "POST",
      body: JSON.stringify(payload),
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

    document.getElementById("rep-summary").textContent = r.recommendation_summary;
    document.getElementById("rep-sources").textContent =
      `Moisture: ${r.moisture}% (${r.moisture_source}) · Temp: ${
        r.temperature != null ? r.temperature + "°C" : "—"
      } · Humidity: ${r.humidity != null ? r.humidity + "%" : "—"} · Rain: ${r.rainfall} mm`;

    document.getElementById("rep-soil-advice").textContent = r.soil_advice;
    document.getElementById("rep-stage-advice").innerHTML = `
      <strong>${escapeHtml(r.priority_label)}</strong><br/>
      ${escapeHtml(r.stage_advice)}
    `;

    const alertsBox = document.getElementById("rep-alerts");
    if (r.alerts && r.alerts.length) {
      alertsBox.innerHTML = r.alerts
        .map(
          (a) => `
          <div class="callout ${a.level === "warning" ? "callout-amber" : "callout-sky"} mb-1" style="padding:0.7rem 0.9rem; font-size:0.83rem;">
            <div><strong>${escapeHtml(a.title)}:</strong> ${escapeHtml(a.message)}</div>
          </div>`
        )
        .join("");
    } else {
      alertsBox.innerHTML = "";
    }

    document.getElementById("rep-steps").innerHTML = r.recommendation_steps
      .map((s) => `<li>${escapeHtml(s)}</li>`)
      .join("");

    showToast("Irrigation advisory report generated!");
  });
});
