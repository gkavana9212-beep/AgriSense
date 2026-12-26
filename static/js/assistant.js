
/* AgriSense - Multilingual AI Farmer Assistant
   Gemini AI + Five Languages + Voice Input + Slow Voice Output
*/

document.addEventListener("DOMContentLoaded", () => {

  const UI_STRINGS = {
    en: {
      welcome: "Hello! Welcome to AgriSense. Ask me about farming, crops, irrigation, soil, prices or the marketplace.",
      placeholder: "Ask about crops, irrigation, marketplace or prices...",
      banner: "AgriSense AI Farmer Assistant",
      mic: "🎤 Speak",
      stop: "⏹ Stop",
      voiceOn: "🔊 Voice ON",
      voiceOff: "🔇 Voice OFF",
      listening: "Listening... Speak now.",
      notSupported: "Voice recognition is not supported in this browser. Please use Chrome.",
      micError: "Microphone error. Please allow microphone access.",
      error: "Could not reach the AgriSense server."
    },
    kn: {
      welcome: "ನಮಸ್ಕಾರ ರೈತ ಬಂಧುಗಳೇ! ನಾನು AgriSense AI ಸಹಾಯಕ. ಕೃಷಿ, ಬೆಳೆ, ನೀರಾವರಿ, ಮಣ್ಣು ಮತ್ತು ಮಾರುಕಟ್ಟೆ ಬಗ್ಗೆ ಕೇಳಿ.",
      placeholder: "ಕೃಷಿ ಅಥವಾ ಬೆಳೆ ಬಗ್ಗೆ ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಕೇಳಿ...",
      banner: "AgriSense AI ರೈತ ಸಹಾಯಕ",
      mic: "🎤 ಮಾತನಾಡಿ",
      stop: "⏹ ನಿಲ್ಲಿಸಿ",
      voiceOn: "🔊 ಧ್ವನಿ ON",
      voiceOff: "🔇 ಧ್ವನಿ OFF",
      listening: "ಕೇಳುತ್ತಿದ್ದೇನೆ... ಮಾತನಾಡಿ.",
      notSupported: "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆ ಲಭ್ಯವಿಲ್ಲ. Chrome ಬಳಸಿ.",
      micError: "ಮೈಕ್ರೋಫೋನ್ ಅನುಮತಿ ನೀಡಿ.",
      error: "AgriSense ಸರ್ವರ್ ಸಂಪರ್ಕಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ."
    },
    hi: {
      welcome: "नमस्ते किसान भाइयों! मैं AgriSense AI सहायक हूँ। खेती, फसल, सिंचाई, मिट्टी और बाजार के बारे में पूछें।",
      placeholder: "खेती या फसल के बारे में पूछें...",
      banner: "AgriSense AI किसान सहायक",
      mic: "🎤 बोलें",
      stop: "⏹ रोकें",
      voiceOn: "🔊 आवाज ON",
      voiceOff: "🔇 आवाज OFF",
      listening: "सुन रहा हूँ... बोलिए।",
      notSupported: "इस ब्राउज़र में आवाज पहचान उपलब्ध नहीं है। Chrome का उपयोग करें।",
      micError: "कृपया माइक्रोफ़ोन की अनुमति दें।",
      error: "AgriSense सर्वर से संपर्क नहीं हो पाया।"
    },
    te: {
      welcome: "నమస్కారం రైతు సోదరులారా! నేను AgriSense AI సహాయకుడిని. వ్యవసాయం, పంటలు, నీటిపారుదల, నేల మరియు మార్కెట్ గురించి అడగండి.",
      placeholder: "వ్యవసాయం లేదా పంట గురించి అడగండి...",
      banner: "AgriSense AI రైతు సహాయకుడు",
      mic: "🎤 మాట్లాడండి",
      stop: "⏹ ఆపండి",
      voiceOn: "🔊 వాయిస్ ON",
      voiceOff: "🔇 వాయిస్ OFF",
      listening: "వింటున్నాను... మాట్లాడండి.",
      notSupported: "ఈ బ్రౌజర్‌లో వాయిస్ గుర్తింపు అందుబాటులో లేదు. Chrome ఉపయోగించండి.",
      micError: "దయచేసి మైక్రోఫోన్ అనుమతి ఇవ్వండి.",
      error: "AgriSense సర్వర్‌ను సంప్రదించలేకపోయాము."
    },
    ta: {
      welcome: "வணக்கம் விவசாய நண்பர்களே! நான் AgriSense AI உதவியாளர். விவசாயம், பயிர்கள், நீர்ப்பாசனம், மண் மற்றும் சந்தை பற்றி கேளுங்கள்.",
      placeholder: "விவசாயம் அல்லது பயிர் பற்றி கேளுங்கள்...",
      banner: "AgriSense AI விவசாய உதவியாளர்",
      mic: "🎤 பேசுங்கள்",
      stop: "⏹ நிறுத்து",
      voiceOn: "🔊 குரல் ON",
      voiceOff: "🔇 குரல் OFF",
      listening: "கேட்கிறேன்... பேசுங்கள்.",
      notSupported: "இந்த உலாவியில் குரல் அங்கீகாரம் இல்லை. Chrome பயன்படுத்தவும்.",
      micError: "மைக்ரோஃபோன் அனுமதி வழங்கவும்.",
      error: "AgriSense சேவையகத்தை அணுக முடியவில்லை."
    }
  };

  const SPEECH_LANGUAGES = {
    en: "en-IN",
    kn: "kn-IN",
    hi: "hi-IN",
    te: "te-IN",
    ta: "ta-IN"
  };

  const SpeechRecognitionAPI =
    window.SpeechRecognition || window.webkitSpeechRecognition;

  let currentLang = "en";
  let isSending = false;
  let isListening = false;
  let voiceEnabled = false;
  let recognition = null;

  const messagesEl = document.getElementById("chat-messages");
  const inputEl = document.getElementById("chat-input");
  const bannerEl = document.getElementById("assistant-banner-text");
  const promptsEl = document.getElementById("prompt-chips");
  const sendBtn = document.getElementById("chat-send");
  const chatForm = document.getElementById("chat-form");

  if (!messagesEl || !inputEl || !chatForm || !sendBtn) {
    console.error("AgriSense assistant HTML elements are missing.");
    return;
  }

  function addMessage(role, text, meta = "") {
    const bubble = document.createElement("div");
    bubble.className = `chat-bubble ${role}`;

    const messageText = document.createElement("div");
    messageText.textContent = String(text);
    bubble.appendChild(messageText);

    if (meta) {
      const metadata = document.createElement("div");
      metadata.className = "chat-meta";
      metadata.textContent = meta;
      bubble.appendChild(metadata);
    }

    messagesEl.appendChild(bubble);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  // STOP SPEAKING

  function stopSpeaking() {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
  }

  // SLOW AND CLEAR VOICE OUTPUT

  function speakText(text) {
    if (!voiceEnabled || !("speechSynthesis" in window)) return;

    stopSpeaking();

    const utterance = new SpeechSynthesisUtterance(String(text));

    utterance.lang = SPEECH_LANGUAGES[currentLang] || "en-IN";
    utterance.rate = 0.75;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    const voices = window.speechSynthesis.getVoices();

    const matchingVoice =
      voices.find(voice =>
        voice.lang.toLowerCase() === utterance.lang.toLowerCase()
      ) ||
      voices.find(voice =>
        voice.lang.toLowerCase().startsWith(currentLang)
      );

    if (matchingVoice) {
      utterance.voice = matchingVoice;
    }

    window.speechSynthesis.speak(utterance);
  }

  // VOICE RECOGNITION SETUP

  function setupVoiceRecognition() {
    if (!SpeechRecognitionAPI) return;

    recognition = new SpeechRecognitionAPI();

    recognition.lang = SPEECH_LANGUAGES[currentLang] || "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      isListening = true;
      addMessage("bot", UI_STRINGS[currentLang].listening, "Voice input");
    };

    recognition.onresult = event => {
      const transcript = event.results[0][0].transcript;

      if (transcript && transcript.trim()) {
        inputEl.value = transcript.trim();
        sendMessage(transcript.trim());
      }
    };

    recognition.onerror = event => {
      console.error("Voice recognition error:", event.error);

      if (event.error !== "no-speech" && event.error !== "aborted") {
        addMessage(
          "bot",
          UI_STRINGS[currentLang].micError,
          "Voice input"
        );
      }
    };

    recognition.onend = () => {
      isListening = false;
    };
  }

  // CREATE VOICE BUTTONS

  const voiceControls = document.createElement("div");
  voiceControls.id = "agrisense-voice-controls";
  voiceControls.style.cssText =
    "display:flex;gap:8px;flex-wrap:wrap;margin:10px 0;align-items:center;";

  const micBtn = document.createElement("button");
  micBtn.type = "button";
  micBtn.textContent = UI_STRINGS.en.mic;
  micBtn.className = "chip";

  const voiceBtn = document.createElement("button");
  voiceBtn.type = "button";
  voiceBtn.textContent = UI_STRINGS.en.voiceOff;
  voiceBtn.className = "chip";

  const stopBtn = document.createElement("button");
  stopBtn.type = "button";
  stopBtn.textContent = UI_STRINGS.en.stop;
  stopBtn.className = "chip";

  voiceControls.append(micBtn, voiceBtn, stopBtn);
  chatForm.insertAdjacentElement("beforebegin", voiceControls);

  // MICROPHONE BUTTON

  micBtn.addEventListener("click", () => {
    if (!SpeechRecognitionAPI) {
      addMessage(
        "bot",
        UI_STRINGS[currentLang].notSupported,
        "Voice input"
      );
      return;
    }

    if (isListening) {
      recognition.stop();
      return;
    }

    stopSpeaking();

    if (!recognition) {
      setupVoiceRecognition();
    }

    recognition.lang = SPEECH_LANGUAGES[currentLang] || "en-IN";

    try {
      recognition.start();
    } catch (error) {
      console.error(error);
      addMessage("bot", UI_STRINGS[currentLang].micError, "Voice input");
    }
  });

  // VOICE ON/OFF BUTTON

  voiceBtn.addEventListener("click", () => {
    voiceEnabled = !voiceEnabled;

    voiceBtn.textContent = voiceEnabled
      ? UI_STRINGS[currentLang].voiceOn
      : UI_STRINGS[currentLang].voiceOff;

    if (!voiceEnabled) {
      stopSpeaking();
    }
  });

  // STOP BUTTON

  stopBtn.addEventListener("click", () => {
    stopSpeaking();

    if (recognition && isListening) {
      recognition.stop();
    }
  });

  // LANGUAGE SELECTION

  function renderLanguage(lang) {
    currentLang = UI_STRINGS[lang] ? lang : "en";

    const pack = UI_STRINGS[currentLang];

    stopSpeaking();

    if (recognition && isListening) {
      recognition.stop();
    }

    inputEl.placeholder = pack.placeholder;

    if (bannerEl) {
      bannerEl.textContent = pack.banner;
    }

    document.querySelectorAll("#lang-chips .chip").forEach(chip => {
      chip.classList.toggle(
        "active",
        chip.dataset.lang === currentLang
      );
    });

    micBtn.textContent = pack.mic;
    voiceBtn.textContent = voiceEnabled ? pack.voiceOn : pack.voiceOff;
    stopBtn.textContent = pack.stop;

    if (promptsEl) {
      promptsEl.innerHTML = "";

      const prompts = {
        en: [
          "How does crop recommendation work?",
          "How does smart irrigation use ESP32?",
          "Is price prediction active?",
          "How do I sell crops on the marketplace?"
        ],
        kn: [
          "ಬೆಳೆ ಶಿಫಾರಸು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ?",
          "ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ ESP32 ಮಾಹಿತಿ",
          "ಬೆಲೆ ಮುನ್ಸೂಚನೆ ಲಭ್ಯವಿದೆಯೇ?",
          "ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಬೆಳೆ ಮಾರುವುದು ಹೇಗೆ?"
        ],
        hi: [
          "फसल सिफ़ारिश कैसे काम करती है?",
          "स्मार्ट सिंचाई ESP32 जानकारी",
          "क्या फसल मूल्य पूर्वानुमान सक्रिय है?",
          "बाज़ार में फसल कैसे बेचें?"
        ],
        te: [
          "పంట సూచన ఎలా పనిచేస్తుంది?",
          "స్మార్ట్ నీటిపారుదల ESP32 వివరాలు",
          "ధర అంచనా అందుబాటులో ఉందా?",
          "మార్కెట్‌లో పంటలు ఎలా అమ్మాలి?"
        ],
        ta: [
          "பயிர் பரிந்துரை எப்படி செயல்படுகிறது?",
          "ஸ்மார்ட் நீர்ப்பாசனம் ESP32 தகவல்",
          "விலை கணிப்பு செயல்படுகிறதா?",
          "சந்தையில் பயிர்களை எப்படி விற்பது?"
        ]
      };

      prompts[currentLang].forEach(prompt => {
        const button = document.createElement("button");

        button.type = "button";
        button.className = "chip prompt-chip";
        button.textContent = prompt;

        button.addEventListener("click", () => {
          inputEl.value = prompt;
          sendMessage(prompt);
        });

        promptsEl.appendChild(button);
      });
    }

    messagesEl.innerHTML = "";

    addMessage(
      "bot",
      pack.welcome,
      `AgriSense · ${currentLang.toUpperCase()}`
    );
  }

  // SEND MESSAGE TO GEMINI

  async function sendMessage(text) {
    const clean = String(text || "").trim();

    if (!clean || isSending) return;

    addMessage("user", clean);
    inputEl.value = "";

    isSending = true;
    sendBtn.disabled = true;

    try {
      const { ok, data } = await apiFetch(
        "/api/assistant/reply",
        {
          method: "POST",
          body: JSON.stringify({
            message: clean,
            language: currentLang
          })
        }
      );

      if (ok && data && data.success && data.reply) {

        const footer = data.api_connected === true
          ? `${data.provider || "Google Gemini"} AI · ${currentLang.toUpperCase()}`
          : `Local AgriSense Guide · ${currentLang.toUpperCase()} · AI unavailable`;

        addMessage("bot", data.reply, footer);

        speakText(data.reply);

      } else {
        addMessage(
          "bot",
          data && data.reply
            ? data.reply
            : UI_STRINGS[currentLang].error,
          "AgriSense"
        );
      }

    } catch (error) {
      console.error("AgriSense assistant error:", error);

      addMessage(
        "bot",
        UI_STRINGS[currentLang].error,
        "Error"
      );

    } finally {
      isSending = false;
      sendBtn.disabled = false;
    }
  }

  // EVENT LISTENERS

  document.querySelectorAll("#lang-chips .chip").forEach(chip => {
    chip.addEventListener("click", () => {
      renderLanguage(chip.dataset.lang);
    });
  });

  chatForm.addEventListener("submit", event => {
    event.preventDefault();
    sendMessage(inputEl.value);
  });

  // LOAD AVAILABLE BROWSER VOICES

  if ("speechSynthesis" in window) {
    window.speechSynthesis.getVoices();

    window.speechSynthesis.onvoiceschanged = () => {
      window.speechSynthesis.getVoices();
    };
  }

  // START ASSISTANT

  renderLanguage("en");

});
