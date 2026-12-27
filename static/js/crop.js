
/* AgriSense - Multilingual AI Crop Recommendation
   ESP32 Live Sensor Integration
*/

document.addEventListener("DOMContentLoaded", () => {

  const form = document.getElementById("crop-form");
  const errorBox = document.getElementById("crop-error");
  const submitBtn = document.getElementById("crop-submit");
  const emptyState = document.getElementById("crop-empty");
  const resultBox = document.getElementById("crop-result");

  const temperatureInput = document.getElementById("temperature");
  const humidityInput = document.getElementById("humidity");

  const language = window.CROP_LANGUAGE || "en";

  const TEXT = {
    en: {
      sampleFilled: "Sample test profile filled. Click Predict to run the real model.",
      running: "Running Random Forest...",
      predict: "Predict Recommended Crop",
      predictionFailed: "Crop prediction failed. Please check your inputs and try again.",
      connectionError: "Could not connect to the crop prediction service.",
      recommended: "Recommended crop: ",
      na: "N/A",
      dash: "—",
      parameters: [
        "Nitrogen (N)",
        "Phosphorus (P)",
        "Potassium (K)",
        "Soil pH",
        "Temperature (°C)",
        "Humidity (%)",
        "Rainfall (mm)"
      ]
    },

    kn: {
      sampleFilled: "ಮಾದರಿ ಪರೀಕ್ಷೆಯ ವಿವರಗಳನ್ನು ತುಂಬಲಾಗಿದೆ. ನಿಜವಾದ ಮಾದರಿಯನ್ನು ಚಲಾಯಿಸಲು ಊಹಿಸಿ ಬಟನ್ ಒತ್ತಿರಿ.",
      running: "Random Forest ವಿಶ್ಲೇಷಣೆ ನಡೆಯುತ್ತಿದೆ...",
      predict: "ಶಿಫಾರಸು ಮಾಡಿದ ಬೆಳೆಯನ್ನು ಊಹಿಸಿ",
      predictionFailed: "ಬೆಳೆ ಊಹೆ ವಿಫಲವಾಗಿದೆ. ದಯವಿಟ್ಟು ಮಾಹಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
      connectionError: "ಬೆಳೆ ಊಹೆ ಸೇವೆಗೆ ಸಂಪರ್ಕಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ.",
      recommended: "ಶಿಫಾರಸು ಮಾಡಿದ ಬೆಳೆ: ",
      na: "ಲಭ್ಯವಿಲ್ಲ",
      dash: "—",
      parameters: [
        "ಸಾರಜನಕ (N)",
        "ರಂಜಕ (P)",
        "ಪೊಟ್ಯಾಸಿಯಂ (K)",
        "ಮಣ್ಣಿನ pH",
        "ತಾಪಮಾನ (°C)",
        "ಆರ್ದ್ರತೆ (%)",
        "ಮಳೆ (mm)"
      ]
    },

    hi: {
      sampleFilled: "नमूना परीक्षण का डेटा भर दिया गया है। वास्तविक मॉडल चलाने के लिए अनुमान बटन दबाएँ।",
      running: "Random Forest विश्लेषण चल रहा है...",
      predict: "अनुशंसित फसल का अनुमान लगाएँ",
      predictionFailed: "फसल का अनुमान विफल हुआ। कृपया जानकारी जाँचकर फिर प्रयास करें।",
      connectionError: "फसल अनुमान सेवा से कनेक्ट नहीं हो सका।",
      recommended: "अनुशंसित फसल: ",
      na: "उपलब्ध नहीं",
      dash: "—",
      parameters: [
        "नाइट्रोजन (N)",
        "फॉस्फोरस (P)",
        "पोटैशियम (K)",
        "मिट्टी का pH",
        "तापमान (°C)",
        "आर्द्रता (%)",
        "वर्षा (mm)"
      ]
    },

    te: {
      sampleFilled: "నమూనా పరీక్ష వివరాలు నింపబడ్డాయి. నిజమైన నమూనాను అమలు చేయడానికి అంచనా బటన్ నొక్కండి.",
      running: "Random Forest విశ్లేషణ జరుగుతోంది...",
      predict: "సిఫార్సు చేసిన పంటను అంచనా వేయండి",
      predictionFailed: "పంట అంచనా విఫలమైంది. వివరాలను తనిఖీ చేసి మళ్లీ ప్రయత్నించండి.",
      connectionError: "పంట అంచనా సేవకు కనెక్ట్ చేయలేకపోయాము.",
      recommended: "సిఫార్సు చేసిన పంట: ",
      na: "అందుబాటులో లేదు",
      dash: "—",
      parameters: [
        "నైట్రోజన్ (N)",
        "ఫాస్ఫరస్ (P)",
        "పొటాషియం (K)",
        "నేల pH",
        "ఉష్ణోగ్రత (°C)",
        "తేమ (%)",
        "వర్షపాతం (mm)"
      ]
    },

    ta: {
      sampleFilled: "மாதிரி சோதனை விவரங்கள் நிரப்பப்பட்டுள்ளன. உண்மையான மாதிரியை இயக்க கணிப்பு பொத்தானை அழுத்தவும்.",
      running: "Random Forest பகுப்பாய்வு நடைபெறுகிறது...",
      predict: "பரிந்துரைக்கப்பட்ட பயிரைக் கணிக்கவும்",
      predictionFailed: "பயிர் கணிப்பு தோல்வியடைந்தது. விவரங்களைச் சரிபார்த்து மீண்டும் முயற்சிக்கவும்.",
      connectionError: "பயிர் கணிப்பு சேவையுடன் இணைக்க முடியவில்லை.",
      recommended: "பரிந்துரைக்கப்பட்ட பயிர்: ",
      na: "கிடைக்கவில்லை",
      dash: "—",
      parameters: [
        "நைட்ரஜன் (N)",
        "பாஸ்பரஸ் (P)",
        "பொட்டாசியம் (K)",
        "மண் pH",
        "வெப்பநிலை (°C)",
        "ஈரப்பதம் (%)",
        "மழைப்பொழிவு (mm)"
      ]
    }
  };

  const t = TEXT[language] || TEXT.en;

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

      showToast(t.sampleFilled, "warning");

    });

  });

  // AI crop prediction form.
  form?.addEventListener("submit", async (e) => {

    e.preventDefault();

    errorBox.style.display = "none";
    submitBtn.disabled = true;
    submitBtn.textContent = t.running;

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
        errorBox.textContent = t.predictionFailed;

        console.error("Crop prediction service response:", data);

        return;
      }

      const r = data.result;

      emptyState.style.display = "none";
      resultBox.style.display = "block";

      document.getElementById("res-crop-name").textContent =
        r.recommended_crop;

      document.getElementById("res-confidence").textContent =
        r.confidence != null ? `${r.confidence}%` : t.na;

      // Translate known data-source notes for display.
      const sourceNotes = {
        en: {
          "Soil Lab Report + Weather Data": "Soil Lab Report + Weather Data",
          "Manual Test / Sample Entry": "Manual Test / Sample Entry",
          "Lab NPK + DHT11 Temp/Humidity": "Lab NPK + DHT11 Temp/Humidity"
        },
        kn: {
          "Soil Lab Report + Weather Data": "ಮಣ್ಣಿನ ಪ್ರಯೋಗಾಲಯ ವರದಿ + ಹವಾಮಾನ ಮಾಹಿತಿ",
          "Manual Test / Sample Entry": "ಕೈಯಾರೆ ಪರೀಕ್ಷೆ / ಮಾದರಿ ನಮೂದು",
          "Lab NPK + DHT11 Temp/Humidity": "ಪ್ರಯೋಗಾಲಯ NPK + DHT11 ತಾಪಮಾನ/ಆರ್ದ್ರತೆ"
        },
        hi: {
          "Soil Lab Report + Weather Data": "मिट्टी की लैब रिपोर्ट + मौसम डेटा",
          "Manual Test / Sample Entry": "मैन्युअल परीक्षण / नमूना प्रविष्टि",
          "Lab NPK + DHT11 Temp/Humidity": "लैब NPK + DHT11 तापमान/आर्द्रता"
        },
        te: {
          "Soil Lab Report + Weather Data": "నేల ల్యాబ్ నివేదిక + వాతావరణ డేటా",
          "Manual Test / Sample Entry": "మాన్యువల్ పరీక్ష / నమూనా నమోదు",
          "Lab NPK + DHT11 Temp/Humidity": "ల్యాబ్ NPK + DHT11 ఉష్ణోగ్రత/తేమ"
        },
        ta: {
          "Soil Lab Report + Weather Data": "மண் ஆய்வக அறிக்கை + வானிலைத் தரவு",
          "Manual Test / Sample Entry": "கைமுறை சோதனை / மாதிரி பதிவு",
          "Lab NPK + DHT11 Temp/Humidity": "ஆய்வக NPK + DHT11 வெப்பநிலை/ஈரப்பதம்"
        }
      };

      const sourceMap = sourceNotes[language] || sourceNotes.en;

      document.getElementById("res-source-note").textContent =
        sourceMap[r.source_note] || r.source_note || "";

      // Update irrigation handoff link.
      const irrLink = document.getElementById("send-to-irrigation");

      irrLink.href =
        `/smart-irrigation?crop=${encodeURIComponent(r.recommended_crop)}` +
        `&rainfall=${encodeURIComponent(r.inputs.rainfall)}`;

      // Render top 3 probability bars.
      const probsWrap = document.getElementById("res-probs");

      probsWrap.innerHTML = (r.top_predictions || [])
        .map((item) => `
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
          </div>
        `)
        .join("");

      // Render comparison table against real dataset averages.
      const tbody = document.querySelector("#res-compare-table tbody");
      const ideal = r.ideal_profile || {};

      const rows = [
        [t.parameters[0], r.inputs.N, ideal.N],
        [t.parameters[1], r.inputs.P, ideal.P],
        [t.parameters[2], r.inputs.K, ideal.K],
        [t.parameters[3], r.inputs.ph, ideal.ph],
        [t.parameters[4], r.inputs.temperature, ideal.temperature],
        [t.parameters[5], r.inputs.humidity, ideal.humidity],
        [t.parameters[6], r.inputs.rainfall, ideal.rainfall],
      ];

      tbody.innerHTML = rows
        .map(([label, mine, avg]) => `
          <tr>
            <td>${label}</td>
            <td class="font-mono fw-600">${mine}</td>
            <td class="font-mono text-muted">
              ${avg != null ? avg : t.dash}
            </td>
          </tr>
        `)
        .join("");

      showToast(
        t.recommended + titleCase(r.recommended_crop)
      );

    } catch (error) {

      errorBox.style.display = "flex";
      errorBox.textContent = t.connectionError;

      console.error("Crop prediction error:", error);

    } finally {

      submitBtn.disabled = false;
      submitBtn.textContent = t.predict;

    }

  });

});
