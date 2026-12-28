
/* AgriSense Smart Irrigation & Cloud ESP32 Telemetry
   Five-language UI: English, Kannada, Hindi, Telugu and Tamil.
*/

document.addEventListener("DOMContentLoaded", () => {
  const meta = window.IRRIGATION_METADATA;
  if (!meta) return;

  const LANG = window.IRRIGATION_LANGUAGE || "en";

  const TEXT = {
    en: {
      critical: "★ Critical",
      criticalStage: "Critical stage",
      manual: "Manual",
      espLive: "ESP32 LIVE",
      dhtLive: "DHT11 LIVE",
      liveCloud: "Live ESP32 cloud reading",
      liveDht: "Live DHT11 cloud reading",
      manualFallback: "Manual fallback input",
      rawReading: "ESP32 raw sensor reading",
      samples: "samples",
      connected: "Connected to AgriSense cloud. Latest genuine ESP32 readings received.",
      noReading: "No saved ESP32 reading is available yet. Start esp32_bridge.py on your laptop.",
      cloudError: "Could not connect to the sensor cloud service.",
      cloudLoaded: "Latest ESP32 cloud readings loaded!",
      loading: "Loading cloud reading...",
      readLive: "Read Live ESP32",
      serialWarning: "ESP32 is connected through your laptop bridge. Cloud serial-port scanning is not available.",
      analyzing: "Analyzing...",
      generate: "Generate Irrigation Advisory Report",
      analysisFailed: "Analysis failed.",
      reportGenerated: "Irrigation advisory report generated!",
      moisture: "Moisture",
      temperature: "Temp",
      humidity: "Humidity",
      rain: "Rain",
      notProvided: "Not provided",
      connectionError: "Could not connect to the server. Please try again.",
      crop: {
        "bengal gram": "Bengal Gram", "green gram": "Green Gram",
        "black gram": "Black Gram", "horse gram": "Horse Gram",
        groundnut: "Groundnut", sugarcane: "Sugarcane",
        sunflower: "Sunflower", soybean: "Soybean", sesame: "Sesame",
        cotton: "Cotton", tobacco: "Tobacco", tomato: "Tomato",
        chilli: "Chilli", maize: "Maize", wheat: "Wheat",
        rice: "Rice", ragi: "Ragi", jowar: "Jowar",
        bajra: "Bajra", tur: "Tur"
      },
      soil: {
        sandy: "Sandy", clay: "Clay", silty: "Silty",
        loamy: "Loamy", peaty: "Peaty", chalksy: "Chalky"
      },
      stages: {
        germination: "Germination",
        vegetative: "Vegetative",
        flowering: "Flowering",
        pegging: "Pegging",
        "pod development": "Pod Development",
        maturity: "Maturity"
      }
    },

    kn: {
      critical: "★ ನಿರ್ಣಾಯಕ",
      criticalStage: "ನಿರ್ಣಾಯಕ ಬೆಳವಣಿಗೆಯ ಹಂತ",
      manual: "ಹಸ್ತಚಾಲಿತ",
      espLive: "ESP32 ಲೈವ್",
      dhtLive: "DHT11 ಲೈವ್",
      liveCloud: "ESP32 ಕ್ಲೌಡ್‌ನಿಂದ ಲೈವ್ ಓದು",
      liveDht: "DHT11 ಕ್ಲೌಡ್‌ನಿಂದ ಲೈವ್ ಓದು",
      manualFallback: "ಹಸ್ತಚಾಲಿತ ಪರ್ಯಾಯ ಇನ್‌ಪುಟ್",
      rawReading: "ESP32 ಮೂಲ ಸೆನ್ಸರ್ ಓದು",
      samples: "ಮಾದರಿಗಳು",
      connected: "AgriSense ಕ್ಲೌಡ್‌ಗೆ ಸಂಪರ್ಕಿಸಲಾಗಿದೆ. ಇತ್ತೀಚಿನ ನೈಜ ESP32 ಓದುಗಳು ಸ್ವೀಕರಿಸಲಾಗಿದೆ.",
      noReading: "ಇನ್ನೂ ESP32 ಓದು ಲಭ್ಯವಿಲ್ಲ. ನಿಮ್ಮ ಲ್ಯಾಪ್‌ಟಾಪ್‌ನಲ್ಲಿ esp32_bridge.py ಪ್ರಾರಂಭಿಸಿ.",
      cloudError: "ಸೆನ್ಸರ್ ಕ್ಲೌಡ್ ಸೇವೆಗೆ ಸಂಪರ್ಕಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ.",
      cloudLoaded: "ಇತ್ತೀಚಿನ ESP32 ಕ್ಲೌಡ್ ಓದುಗಳನ್ನು ಲೋಡ್ ಮಾಡಲಾಗಿದೆ!",
      loading: "ಕ್ಲೌಡ್ ಓದು ಲೋಡ್ ಆಗುತ್ತಿದೆ...",
      readLive: "ಲೈವ್ ESP32 ಓದಿ",
      serialWarning: "ESP32 ನಿಮ್ಮ ಲ್ಯಾಪ್‌ಟಾಪ್ ಬ್ರಿಡ್ಜ್ ಮೂಲಕ ಸಂಪರ್ಕಿಸಲಾಗಿದೆ. ಕ್ಲೌಡ್‌ನಲ್ಲಿ ಸೀರಿಯಲ್ ಪೋರ್ಟ್ ಹುಡುಕಲು ಸಾಧ್ಯವಿಲ್ಲ.",
      analyzing: "ವಿಶ್ಲೇಷಿಸಲಾಗುತ್ತಿದೆ...",
      generate: "ನೀರಾವರಿ ಸಲಹೆ ವರದಿ ರಚಿಸಿ",
      analysisFailed: "ವಿಶ್ಲೇಷಣೆ ವಿಫಲವಾಗಿದೆ.",
      reportGenerated: "ನೀರಾವರಿ ಸಲಹೆ ವರದಿ ಸಿದ್ಧವಾಗಿದೆ!",
      moisture: "ಮಣ್ಣಿನ ತೇವಾಂಶ",
      temperature: "ತಾಪಮಾನ",
      humidity: "ಆರ್ದ್ರತೆ",
      rain: "ಮಳೆ",
      notProvided: "ನೀಡಲಾಗಿಲ್ಲ",
      connectionError: "ಸರ್ವರ್‌ಗೆ ಸಂಪರ್ಕಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
      crop: {
        "bengal gram": "ಕಡಲೆ", "green gram": "ಹೆಸರುಕಾಳು",
        "black gram": "ಉದ್ದಿನಕಾಳು", "horse gram": "ಹುರುಳಿ",
        groundnut: "ಶೇಂಗಾ", sugarcane: "ಕಬ್ಬು",
        sunflower: "ಸೂರ್ಯಕಾಂತಿ", soybean: "ಸೋಯಾಬೀನ್",
        sesame: "ಎಳ್ಳು", cotton: "ಹತ್ತಿ", tobacco: "ತಂಬಾಕು",
        tomato: "ಟೊಮೇಟೊ", chilli: "ಮೆಣಸಿನಕಾಯಿ",
        maize: "ಮೆಕ್ಕೆಜೋಳ", wheat: "ಗೋಧಿ", rice: "ಭತ್ತ",
        ragi: "ರಾಗಿ", jowar: "ಜೋಳ", bajra: "ಸಜ್ಜೆ", tur: "ತೊಗರಿ"
      },
      soil: {
        sandy: "ಮರಳು ಮಣ್ಣು", clay: "ಜೇಡಿ ಮಣ್ಣು",
        silty: "ಸಿಲ್ಟ್ ಮಣ್ಣು", loamy: "ಲೋಮಿ ಮಣ್ಣು",
        peaty: "ಪೀಟ್ ಮಣ್ಣು", chalksy: "ಸುಣ್ಣದ ಮಣ್ಣು"
      },
      stages: {
        germination: "ಮೊಳಕೆಯೊಡೆಯುವಿಕೆ",
        vegetative: "ಸಸ್ಯ ಬೆಳವಣಿಗೆ",
        flowering: "ಹೂಬಿಡುವಿಕೆ",
        pegging: "ಕಾಯಿ ಹಿಡಿಯುವಿಕೆ",
        "pod development": "ಕಾಯಿ ಬೆಳವಣಿಗೆ",
        maturity: "ಪಕ್ವತೆ"
      }
    },

    hi: {
      critical: "★ महत्वपूर्ण",
      criticalStage: "महत्वपूर्ण विकास अवस्था",
      manual: "मैन्युअल",
      espLive: "ESP32 लाइव",
      dhtLive: "DHT11 लाइव",
      liveCloud: "ESP32 क्लाउड से लाइव रीडिंग",
      liveDht: "DHT11 क्लाउड से लाइव रीडिंग",
      manualFallback: "मैन्युअल वैकल्पिक इनपुट",
      rawReading: "ESP32 कच्ची सेंसर रीडिंग",
      samples: "नमूने",
      connected: "AgriSense क्लाउड से कनेक्ट हो गया। नवीनतम वास्तविक ESP32 रीडिंग प्राप्त हुई।",
      noReading: "अभी तक कोई ESP32 रीडिंग उपलब्ध नहीं है। अपने लैपटॉप पर esp32_bridge.py शुरू करें।",
      cloudError: "सेंसर क्लाउड सेवा से कनेक्ट नहीं हो सका।",
      cloudLoaded: "नवीनतम ESP32 क्लाउड रीडिंग लोड हो गई!",
      loading: "क्लाउड रीडिंग लोड हो रही है...",
      readLive: "लाइव ESP32 पढ़ें",
      serialWarning: "ESP32 आपके लैपटॉप ब्रिज से जुड़ा है। क्लाउड पर सीरियल पोर्ट स्कैनिंग उपलब्ध नहीं है।",
      analyzing: "विश्लेषण हो रहा है...",
      generate: "सिंचाई सलाह रिपोर्ट तैयार करें",
      analysisFailed: "विश्लेषण विफल रहा।",
      reportGenerated: "सिंचाई सलाह रिपोर्ट तैयार हो गई!",
      moisture: "नमी",
      temperature: "तापमान",
      humidity: "आर्द्रता",
      rain: "बारिश",
      notProvided: "नहीं दिया गया",
      connectionError: "सर्वर से कनेक्ट नहीं हो सका। कृपया पुनः प्रयास करें।",
      crop: {
        "bengal gram": "चना", "green gram": "मूंग",
        "black gram": "उड़द", "horse gram": "कुल्थी",
        groundnut: "मूंगफली", sugarcane: "गन्ना",
        sunflower: "सूरजमुखी", soybean: "सोयाबीन",
        sesame: "तिल", cotton: "कपास", tobacco: "तंबाकू",
        tomato: "टमाटर", chilli: "मिर्च", maize: "मक्का",
        wheat: "गेहूँ", rice: "धान", ragi: "रागी",
        jowar: "ज्वार", bajra: "बाजरा", tur: "अरहर"
      },
      soil: {
        sandy: "रेतीली मिट्टी", clay: "चिकनी मिट्टी",
        silty: "गाद वाली मिट्टी", loamy: "दोमट मिट्टी",
        peaty: "पीट मिट्टी", chalksy: "चूनेदार मिट्टी"
      },
      stages: {
        germination: "अंकुरण",
        vegetative: "वानस्पतिक विकास",
        flowering: "फूल आना",
        pegging: "पेगिंग अवस्था",
        "pod development": "फली का विकास",
        maturity: "परिपक्वता"
      }
    },

    te: {
      critical: "★ కీలకమైనది",
      criticalStage: "కీలకమైన పెరుగుదల దశ",
      manual: "మాన్యువల్",
      espLive: "ESP32 లైవ్",
      dhtLive: "DHT11 లైవ్",
      liveCloud: "ESP32 క్లౌడ్ నుండి లైవ్ రీడింగ్",
      liveDht: "DHT11 క్లౌడ్ నుండి లైవ్ రీడింగ్",
      manualFallback: "మాన్యువల్ ప్రత్యామ్నాయ ఇన్‌పుట్",
      rawReading: "ESP32 అసలు సెన్సార్ రీడింగ్",
      samples: "నమూనాలు",
      connected: "AgriSense క్లౌడ్‌కు కనెక్ట్ అయింది. తాజా నిజమైన ESP32 రీడింగ్‌లు అందాయి.",
      noReading: "ఇంకా ESP32 రీడింగ్ అందుబాటులో లేదు. మీ ల్యాప్‌టాప్‌లో esp32_bridge.py ప్రారంభించండి.",
      cloudError: "సెన్సార్ క్లౌడ్ సేవకు కనెక్ట్ కాలేకపోయింది.",
      cloudLoaded: "తాజా ESP32 క్లౌడ్ రీడింగ్‌లు లోడ్ అయ్యాయి!",
      loading: "క్లౌడ్ రీడింగ్ లోడ్ అవుతోంది...",
      readLive: "లైవ్ ESP32 చదవండి",
      serialWarning: "ESP32 మీ ల్యాప్‌టాప్ బ్రిడ్జ్ ద్వారా కనెక్ట్ అయింది. క్లౌడ్‌లో సీరియల్ పోర్ట్ స్కానింగ్ అందుబాటులో లేదు.",
      analyzing: "విశ్లేషిస్తోంది...",
      generate: "నీటిపారుదల సలహా నివేదిక రూపొందించండి",
      analysisFailed: "విశ్లేషణ విఫలమైంది.",
      reportGenerated: "నీటిపారుదల సలహా నివేదిక రూపొందించబడింది!",
      moisture: "తేమ",
      temperature: "ఉష్ణోగ్రత",
      humidity: "తేమ శాతం",
      rain: "వర్షపాతం",
      notProvided: "అందించలేదు",
      connectionError: "సర్వర్‌కు కనెక్ట్ కాలేకపోయింది. దయచేసి మళ్లీ ప్రయత్నించండి.",
      crop: {
        "bengal gram": "శనగలు", "green gram": "పెసలు",
        "black gram": "మినుములు", "horse gram": "ఉలవలు",
        groundnut: "వేరుశెనగ", sugarcane: "చెరకు",
        sunflower: "పొద్దుతిరుగుడు", soybean: "సోయాబీన్",
        sesame: "నువ్వులు", cotton: "పత్తి", tobacco: "పొగాకు",
        tomato: "టమాటా", chilli: "మిరప", maize: "మొక్కజొన్న",
        wheat: "గోధుమ", rice: "వరి", ragi: "రాగి",
        jowar: "జొన్న", bajra: "సజ్జలు", tur: "కందులు"
      },
      soil: {
        sandy: "ఇసుక నేల", clay: "బంకమట్టి",
        silty: "సిల్ట్ నేల", loamy: "లోమీ నేల",
        peaty: "పీట్ నేల", chalksy: "సున్నపు నేల"
      },
      stages: {
        germination: "మొలకెత్తడం",
        vegetative: "శాఖీయ పెరుగుదల",
        flowering: "పుష్పించే దశ",
        pegging: "పెగ్గింగ్ దశ",
        "pod development": "కాయల అభివృద్ధి",
        maturity: "పక్వ దశ"
      }
    },

    ta: {
      critical: "★ முக்கியமானது",
      criticalStage: "முக்கிய வளர்ச்சி நிலை",
      manual: "கைமுறை",
      espLive: "ESP32 நேரலை",
      dhtLive: "DHT11 நேரலை",
      liveCloud: "ESP32 கிளவுட் நேரலை அளவீடு",
      liveDht: "DHT11 கிளவுட் நேரலை அளவீடு",
      manualFallback: "கைமுறை மாற்று உள்ளீடு",
      rawReading: "ESP32 மூல சென்சார் அளவீடு",
      samples: "மாதிரிகள்",
      connected: "AgriSense கிளவுடுடன் இணைக்கப்பட்டது. சமீபத்திய உண்மையான ESP32 அளவீடுகள் பெறப்பட்டன.",
      noReading: "இதுவரை ESP32 அளவீடு இல்லை. உங்கள் மடிக்கணினியில் esp32_bridge.py ஐத் தொடங்கவும்.",
      cloudError: "சென்சார் கிளவுட் சேவையுடன் இணைக்க முடியவில்லை.",
      cloudLoaded: "சமீபத்திய ESP32 கிளவுட் அளவீடுகள் ஏற்றப்பட்டன!",
      loading: "கிளவுட் அளவீடு ஏற்றப்படுகிறது...",
      readLive: "நேரலை ESP32 படிக்கவும்",
      serialWarning: "ESP32 உங்கள் மடிக்கணினி பிரிட்ஜ் வழியாக இணைக்கப்பட்டுள்ளது. கிளவுடில் சீரியல் போர்ட் ஸ்கேனிங் கிடைக்காது.",
      analyzing: "பகுப்பாய்வு செய்யப்படுகிறது...",
      generate: "நீர்ப்பாசன ஆலோசனை அறிக்கையை உருவாக்கவும்",
      analysisFailed: "பகுப்பாய்வு தோல்வியடைந்தது.",
      reportGenerated: "நீர்ப்பாசன ஆலோசனை அறிக்கை உருவாக்கப்பட்டது!",
      moisture: "மண்ணின் ஈரப்பதம்",
      temperature: "வெப்பநிலை",
      humidity: "ஈரப்பதம்",
      rain: "மழை",
      notProvided: "வழங்கப்படவில்லை",
      connectionError: "சேவையகத்துடன் இணைக்க முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
      crop: {
        "bengal gram": "கொண்டைக்கடலை", "green gram": "பாசிப்பயறு",
        "black gram": "உளுந்து", "horse gram": "கொள்ளு",
        groundnut: "நிலக்கடலை", sugarcane: "கரும்பு",
        sunflower: "சூரியகாந்தி", soybean: "சோயாபீன்",
        sesame: "எள்", cotton: "பருத்தி", tobacco: "புகையிலை",
        tomato: "தக்காளி", chilli: "மிளகாய்",
        maize: "மக்காச்சோளம்", wheat: "கோதுமை",
        rice: "நெல்", ragi: "கேழ்வரகு", jowar: "சோளம்",
        bajra: "கம்பு", tur: "துவரை"
      },
      soil: {
        sandy: "மணல் மண்", clay: "களிமண்",
        silty: "வண்டல் மண்", loamy: "கலப்பு மண்",
        peaty: "கரிம மண்", chalksy: "சுண்ணாம்பு மண்"
      },
      stages: {
        germination: "முளைத்தல்",
        vegetative: "தாவர வளர்ச்சி",
        flowering: "பூக்கும் நிலை",
        pegging: "காய் பிடிக்கும் நிலை",
        "pod development": "காய் வளர்ச்சி",
        maturity: "முதிர்ச்சி"
      }
    }
  };

  const tr = TEXT[LANG] || TEXT.en;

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

  function title(value) {
    return String(value || "")
      .replace(/\b\w/g, char => char.toUpperCase());
  }

  function optionLabel(value, type) {
    const key = String(value).toLowerCase();
    return tr[type]?.[key] || title(value);
  }

  cropSelect.innerHTML = meta.crops
    .map(c => `<option value="${escapeHtml(c)}">${escapeHtml(optionLabel(c, "crop"))}</option>`)
    .join("");

  soilSelect.innerHTML = meta.soil_types
    .map(s => `<option value="${escapeHtml(s)}">${escapeHtml(optionLabel(s, "soil"))}</option>`)
    .join("");

  function updateStages() {
    const crop = cropSelect.value;
    const stages = meta.crop_stages[crop] || [];
    const criticals = meta.critical_stages[crop] || [];

    stageSelect.innerHTML = stages.map(st => `
      <option value="${escapeHtml(st)}">
        ${escapeHtml(tr.stages?.[String(st).toLowerCase()] || title(st))}${criticals.includes(st) ? " " + escapeHtml(tr.critical) : ""}
      </option>
    `).join("");

    updateCriticalBadge();
  }

  function updateCriticalBadge() {
    if (!criticalHint) return;

    const criticals = meta.critical_stages[cropSelect.value] || [];

    if (criticals.includes(stageSelect.value)) {
      criticalHint.textContent = tr.criticalStage;
      criticalHint.style.color = "#b45309";
    } else {
      criticalHint.textContent = "";
    }
  }

  cropSelect.addEventListener("change", updateStages);
  stageSelect.addEventListener("change", updateCriticalBadge);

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
    if (!tile) return;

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
      document.getElementById("hint-moisture").textContent = tr.espLive;

      setTile(
        "tile-moisture", "val-moisture", "src-moisture",
        "bar-moisture", reading.moisture, "%",
        tr.liveCloud, "live", reading.moisture
      );
    }

    if (reading.temperature != null && !state.manual_override.temperature) {
      tInput.value = reading.temperature;
      state.temperature_source = "DHT11 via ESP32 (cloud)";
      document.getElementById("hint-temp").textContent = tr.dhtLive;

      setTile(
        "tile-temp", "val-temp", "src-temp",
        "bar-temp", reading.temperature, "°C",
        tr.liveDht, "live", (reading.temperature / 50) * 100
      );
    }

    if (reading.humidity != null && !state.manual_override.humidity) {
      hInput.value = reading.humidity;
      state.humidity_source = "DHT11 via ESP32 (cloud)";
      document.getElementById("hint-humidity").textContent = tr.dhtLive;

      setTile(
        "tile-humidity", "val-humidity", "src-humidity",
        "bar-humidity", reading.humidity, "%",
        tr.liveDht, "live", reading.humidity
      );
    }

    if (reading.raw_value != null) {
      state.raw_sensor_value = reading.raw_value;
      document.getElementById("val-raw").textContent = reading.raw_value;
      document.getElementById("src-raw").textContent = tr.rawReading;
      document.getElementById("tile-raw").classList.add("live");
    }

    const samples = [
      `M:${reading.moisture_samples ?? 1}`,
      `T:${reading.temp_samples ?? 1}`,
      `H:${reading.humidity_samples ?? 1}`
    ];

    document.getElementById("sample-meta").textContent =
      samples.join(" · ") + " " + tr.samples;

    if (statusBox) {
      statusBox.className = "callout callout-green mb-2";
      statusBox.textContent = tr.connected;
    }
  }

  async function fetchCloudReading(showMessage = false) {
    try {
      const { ok, data } = await apiFetch("/api/sensors/latest");

      if (!ok || !data.success || !data.reading) {
        if (showMessage && statusBox) {
          statusBox.className = "callout callout-amber mb-2";
          statusBox.textContent = tr.noReading;
        }
        return;
      }

      applyCloudReading(data.reading);

      if (showMessage) showToast(tr.cloudLoaded);
    } catch (error) {
      if (showMessage && statusBox) {
        statusBox.className = "callout callout-amber mb-2";
        statusBox.textContent = tr.cloudError;
      }
    }
  }

  mInput.addEventListener("input", () => {
    state.manual_override.moisture = true;
    state.moisture_source = "Manual input";
    document.getElementById("hint-moisture").textContent = tr.manual;

    if (mInput.value !== "") {
      setTile(
        "tile-moisture", "val-moisture", "src-moisture",
        "bar-moisture", mInput.value, "%",
        tr.manualFallback, "manual", Number(mInput.value)
      );
    }
  });

  tInput.addEventListener("input", () => {
    state.manual_override.temperature = true;
    state.temperature_source = "Manual input";
    document.getElementById("hint-temp").textContent = tr.manual;

    if (tInput.value !== "") {
      setTile(
        "tile-temp", "val-temp", "src-temp",
        "bar-temp", tInput.value, "°C",
        tr.manualFallback, "manual", (Number(tInput.value) / 50) * 100
      );
    }
  });

  hInput.addEventListener("input", () => {
    state.manual_override.humidity = true;
    state.humidity_source = "Manual input";
    document.getElementById("hint-humidity").textContent = tr.manual;

    if (hInput.value !== "") {
      setTile(
        "tile-humidity", "val-humidity", "src-humidity",
        "bar-humidity", hInput.value, "%",
        tr.manualFallback, "manual", Number(hInput.value)
      );
    }
  });

  if (readButton) {
    readButton.addEventListener("click", async () => {
      readButton.disabled = true;
      readButton.textContent = tr.loading;

      await fetchCloudReading(true);

      readButton.disabled = false;
      readButton.textContent = tr.readLive;
    });
  }

  const refreshPortsButton = document.getElementById("refresh-ports-btn");

  if (refreshPortsButton) {
    refreshPortsButton.addEventListener("click", () => {
      showToast(tr.serialWarning, "warning");
    });
  }

  // Load sensor readings immediately
fetchCloudReading(false);

// Automatically refresh live ESP32 readings every 5 seconds
setInterval(() => {
  fetchCloudReading(false);
}, 5000);
  setInterval(() => fetchCloudReading(false), 5000);

  document.getElementById("irrigation-form").addEventListener("submit", async (e) => {
    e.preventDefault();

    const errorBox = document.getElementById("irr-error");
    errorBox.style.display = "none";

    const btn = document.getElementById("irr-submit");
    btn.disabled = true;
    btn.textContent = tr.analyzing;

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

    try {
      const { ok, data } = await apiFetch("/api/irrigation/analyze", {
        method: "POST",
        body: JSON.stringify(payload)
      });

      btn.disabled = false;
      btn.textContent = tr.generate;

      if (!ok || !data.success) {
        errorBox.style.display = "flex";
        errorBox.textContent = data.error || tr.analysisFailed;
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
        `${tr.moisture}: ${r.moisture}% (${r.moisture_source}) · ` +
        `${tr.temperature}: ${
          r.temperature != null ? r.temperature + "°C" : "—"
        } · ${tr.humidity}: ${
          r.humidity != null ? r.humidity + "%" : "—"
        } · ${tr.rain}: ${r.rainfall} mm`;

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
        (r.recommendation_steps || [])
          .map(s => `<li>${escapeHtml(s)}</li>`)
          .join("");

      showToast(tr.reportGenerated);

    } catch (error) {
      btn.disabled = false;
      btn.textContent = tr.generate;
      errorBox.style.display = "flex";
      errorBox.textContent = tr.connectionError;
    }
  });
});
