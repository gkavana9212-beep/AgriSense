/* Multilingual AI Farmer Assistant UI (Honest Local Guide — No AI API Connected) */

document.addEventListener("DOMContentLoaded", () => {
  const UI_STRINGS = {
    en: {
      welcome:
        "Hello! I am the AgriSense Assistant UI running in offline preview mode (no external AI API connected). Ask me about crop recommendation, smart irrigation, marketplace, or price prediction.",
      placeholder: "Ask about crops, irrigation, marketplace, or prices...",
      banner:
        "Preview Mode: No external AI API is connected yet. Responses come strictly from local AgriSense project info.",
      prompts: [
        "How does crop recommendation work?",
        "How does smart irrigation use ESP32?",
        "Is price prediction active?",
        "How do I sell crops on the marketplace?",
      ],
    },
    kn: {
      welcome:
        "ನಮಸ್ಕಾರ! ನಾನು AgriSense ಸಹಾಯಕ UI (ಆಫ್‌ಲೈನ್ ಪೂರ್ವವೀಕ್ಷಣೆ — ಯಾವುದೇ ಬಾಹ್ಯ AI API ಸಂಪರ್ಕವಾಗಿಲ್ಲ). ಬೆಳೆ ಶಿಫಾರಸು, ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ, ಮಾರುಕಟ್ಟೆ ಅಥವಾ ಬೆಲೆ ಮುನ್ಸೂಚನೆ ಬಗ್ಗೆ ಕೇಳಿ.",
      placeholder: "ಬೆಳೆ, ನೀರಾವರಿ, ಮಾರುಕಟ್ಟೆ ಅಥವಾ ಬೆಲೆ ಬಗ್ಗೆ ಕೇಳಿ...",
      banner:
        "ಪೂರ್ವವೀಕ್ಷಣೆ ಮೋಡ್: ಬಾಹ್ಯ AI API ಇನ್ನೂ ಸಂಪರ್ಕಗೊಂಡಿಲ್ಲ. ಉತ್ತರಗಳು ಸ್ಥಳೀಯ AgriSense ಮಾಹಿತಿಯಿಂದ ಮಾತ್ರ.",
      prompts: [
        "ಬೆಳೆ ಶಿಫಾರಸು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ?",
        "ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ ESP32 ಮಾಹಿತಿ",
        "ಬೆಲೆ ಮುನ್ಸೂಚನೆ ಲಭ್ಯವಿದೆಯೇ?",
        "ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಬೆಳೆ ಮಾರುವುದು ಹೇಗೆ?",
      ],
    },
    hi: {
      welcome:
        "नमस्ते! मैं AgriSense असिस्टेंट UI हूँ (ऑफ़लाइन प्रीव्यू मोड — कोई बाहरी AI API नहीं जुड़ा है)। फसल सिफ़ारिश, स्मार्ट सिंचाई, किसान बाज़ार या मूल्य पूर्वानुमान के बारे में पूछें।",
      placeholder: "फसल, सिंचाई, बाज़ार या कीमत के बारे में पूछें...",
      banner:
        "प्रीव्यू मोड: अभी कोई बाहरी AI API कनेक्ट नहीं है। उत्तर केवल स्थानीय AgriSense जानकारी पर आधारित हैं।",
      prompts: [
        "फसल सिफ़ारिश कैसे काम करती है?",
        "स्मार्ट सिंचाई ESP32 जानकारी",
        "क्या फसल मूल्य पूर्वानुमान सक्रिय है?",
        "बाज़ार में फसल कैसे बेचें?",
      ],
    },
    te: {
      welcome:
        "నమస్కారం! నేను AgriSense అసిస్టెంట్ UI (ఆఫ్‌లైన్ ప్రివ్యూ మోడ్ — బాహ్య AI API కనెక్ట్ కాలేదు). పంట సూచన, స్మార్ట్ నీటిపారుదల, మార్కెట్ లేదా ధర అంచనా గురించి అడగండి.",
      placeholder: "పంట, నీటిపారుదల, మార్కెట్ లేదా ధర గురించి అడగండి...",
      banner:
        "ప్రివ్యూ మోడ్: బాహ్య AI API ఇంకా కనెక్ట్ చేయబడలేదు. సమాధానాలు స్థానిక AgriSense సమాచారం మాత్రమే.",
      prompts: [
        "పంట సూచన ఎలా పనిచేస్తుంది?",
        "స్మార్ట్ నీటిపారుదల ESP32 వివరాలు",
        "ధర అంచనా అందుబాటులో ఉందా?",
        "మార్కెట్‌లో పంటలు ఎలా అమ్మాలి?",
      ],
    },
    ta: {
      welcome:
        "வணக்கம்! நான் AgriSense உதவியாளர் UI (ஆஃப்லைன் முன்னோட்டம் — வெளிப்புற AI API இணைக்கப்படவில்லை). பயிர் பரிந்துரை, ஸ்மார்ட் நீர்ப்பாசனம், சந்தை அல்லது விலை கணிப்பு பற்றி கேளுங்கள்.",
      placeholder: "பயிர், நீர்ப்பாசனம், சந்தை அல்லது விலை பற்றி கேளுங்கள்...",
      banner:
        "முன்னோட்ட நிலை: வெளிப்புற AI API இன்னும் இணைக்கப்படவில்லை. பதில்கள் உள்ளூர் AgriSense தகவல் மட்டுமே.",
      prompts: [
        "பயிர் பரிந்துரை எப்படி செயல்படுகிறது?",
        "ஸ்மார்ட் நீர்ப்பாசனம் ESP32 தகவல்",
        "விலை கணிப்பு செயல்படுகிறதா?",
        "சந்தையில் பயிர்களை விற்பது எப்படி?",
      ],
    },
  };

  let currentLang = "en";
  const messagesEl = document.getElementById("chat-messages");
  const inputEl = document.getElementById("chat-input");
  const bannerEl = document.getElementById("assistant-banner-text");
  const promptsEl = document.getElementById("prompt-chips");

  function addMessage(role, text, meta = "") {
    const bubble = document.createElement("div");
    bubble.className = `chat-bubble ${role}`;
    bubble.innerHTML = `<div>${escapeHtml(text)}</div>${
      meta ? `<div class="chat-meta">${escapeHtml(meta)}</div>` : ""
    }`;
    messagesEl.appendChild(bubble);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function renderLanguage(lang) {
    currentLang = lang;
    const pack = UI_STRINGS[lang] || UI_STRINGS.en;
    inputEl.placeholder = pack.placeholder;
    bannerEl.innerHTML = `<strong>${escapeHtml(pack.banner)}</strong>`;

    document.querySelectorAll("#lang-chips .chip").forEach((c) => {
      c.classList.toggle("active", c.dataset.lang === lang);
    });

    promptsEl.innerHTML = pack.prompts
      .map((p) => `<button type="button" class="chip prompt-chip">${escapeHtml(p)}</button>`)
      .join("");

    promptsEl.querySelectorAll(".prompt-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        inputEl.value = btn.textContent;
        sendMessage(btn.textContent);
      });
    });

    messagesEl.innerHTML = "";
    addMessage("bot", pack.welcome, `Local Guide · ${lang.toUpperCase()} · No AI API Connected`);
  }

  async function sendMessage(text) {
    const clean = text.trim();
    if (!clean) return;
    addMessage("user", clean);
    inputEl.value = "";

    const sendBtn = document.getElementById("chat-send");
    sendBtn.disabled = true;

    const { ok, data } = await apiFetch("/api/assistant/reply", {
      method: "POST",
      body: JSON.stringify({ message: clean, language: currentLang }),
    });

    sendBtn.disabled = false;
    if (ok && data.success) {
      addMessage(
        "bot",
        data.reply,
        "Local AgriSense Guide · External AI API not connected"
      );
    } else {
      addMessage("bot", "Could not reach the local backend.", "Error");
    }
  }

  document.querySelectorAll("#lang-chips .chip").forEach((chip) => {
    chip.addEventListener("click", () => renderLanguage(chip.dataset.lang));
  });

  document.getElementById("chat-form").addEventListener("submit", (e) => {
    e.preventDefault();
    sendMessage(inputEl.value);
  });

  renderLanguage("en");
});
