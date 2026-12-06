(() => {
  "use strict";

  const questionForm = document.getElementById("question-form");
  const questionInput = document.getElementById("question");
  const studyModeInput = document.getElementById("study-mode");
  const askButton = document.getElementById("ask-button");
  const statusBox = document.getElementById("status");
  const answerPanel = document.getElementById("answer-panel");
  const answerBox = document.getElementById("answer");
  const imageUpload = document.getElementById("image-upload");
  const screenButton = document.getElementById("screen-button");
  const copyButton = document.getElementById("copy-button");
  const serviceStatus = document.getElementById("service-status");
  const serviceStatusBadge = document.querySelector(".online-status");
  const API_BASE = (window.HOMEWORK_HELPER_API_BASE || "").replace(/\/+$/, "");


  const SAFETY_VERSION = "2026-12-06-v1";
  const safetyGate = document.getElementById("safety-gate");
  const safetyCheckbox = document.getElementById("safety-agree-checkbox");
  const safetyAgreeButton = document.getElementById("safety-agree-button");

  function showSafetyGate() {
    let accepted = false;
    try { accepted = localStorage.getItem("homework-helper-safety-accepted") === SAFETY_VERSION; } catch { /* Ask again when storage is unavailable. */ }
    if (!accepted) {
      safetyGate.hidden = false;
      document.body.classList.add("safety-gate-open");
      document.querySelectorAll("body > header, body > main, body > footer").forEach((element) => { element.inert = true; });
      safetyCheckbox.focus();
    }
  }

  safetyCheckbox.addEventListener("change", () => {
    safetyAgreeButton.disabled = !safetyCheckbox.checked;
  });
  safetyAgreeButton.addEventListener("click", () => {
    if (!safetyCheckbox.checked) return;
    try { localStorage.setItem("homework-helper-safety-accepted", SAFETY_VERSION); } catch { /* Agreement applies for this open session only. */ }
    safetyGate.hidden = true;
    document.body.classList.remove("safety-gate-open");
    document.querySelectorAll("body > header, body > main, body > footer").forEach((element) => { element.inert = false; });
    questionInput.focus();
  });
  safetyGate.addEventListener("keydown", (event) => {
    if (event.key !== "Tab") return;
    const focusable = Array.from(safetyGate.querySelectorAll('a[href], input:not([disabled]), button:not([disabled])'));
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });
  showSafetyGate();

  async function checkServiceStatus() {
    try {
      const response = await fetch(`${API_BASE}/api/health`, { cache: "no-store" });
      if (!response.ok) throw new Error("Health check failed");
      const data = await response.json();
      if (data && data.gemini_configured === true) {
        serviceStatus.textContent = "Ready to help";
        serviceStatusBadge.classList.remove("unavailable", "setup-needed");
      } else {
        serviceStatus.textContent = "AI setup needed";
        serviceStatusBadge.classList.remove("unavailable");
        serviceStatusBadge.classList.add("setup-needed");
      }
    } catch {
      serviceStatus.textContent = "Connection unavailable";
      serviceStatusBadge.classList.remove("setup-needed");
      serviceStatusBadge.classList.add("unavailable");
    }
  }

  checkServiceStatus();

  function setStatus(message) {
    statusBox.textContent = message;
  }

  function showAnswer(text) {
    answerBox.textContent = text;
    answerPanel.hidden = false;
    answerPanel.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  questionForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const question = questionInput.value.trim();

    if (!question) {
      setStatus("Please type a homework question first.");
      questionInput.focus();
      return;
    }

    askButton.disabled = true;
    askButton.textContent = "Thinking...";
    answerPanel.hidden = true;
    setStatus("Homework Helper is preparing your answer. Please wait.");

    try {
      const response = await fetch(`${API_BASE}/api/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, mode: studyModeInput.value }),
      });

      let data;
      try {
        data = await response.json();
      } catch {
        throw new Error("The server returned an unexpected response. Please try again.");
      }

      if (!data || typeof data !== "object" || Array.isArray(data)) {
        throw new Error("The server returned an unexpected response. Please try again.");
      }
      if (!response.ok) {
        const message = typeof data.detail === "string" ? data.detail : "Something went wrong. Please try again.";
        throw new Error(message);
      }
      if (typeof data.answer !== "string" || !data.answer.trim()) {
        throw new Error("The AI returned an empty answer. Please try again.");
      }

      showAnswer(data.answer.trim());
      setStatus("Your answer is ready!");
    } catch (error) {
      setStatus(error.message || "We couldn't connect. Please try again.");
    } finally {
      askButton.disabled = false;
      askButton.innerHTML = 'Ask Homework Helper <span aria-hidden="true">→</span>';
    }
  });

  async function readImage(file) {
    if (!file || !file.type.startsWith("image/")) {
      setStatus("Please choose an image file.");
      return;
    }
    if (file.size > 12 * 1024 * 1024) {
      setStatus("That image is larger than 12 MB. Please choose a smaller image.");
      return;
    }
    if (!window.Tesseract) {
      setStatus("The image-reading tool could not load. Check your internet connection or type the question instead.");
      return;
    }

    setStatus("Reading your homework image. This may take a moment.");
    try {
      const result = await window.Tesseract.recognize(file, "eng", {
        logger: (message) => {
          if (message.status === "recognizing text") {
            setStatus("Reading image: " + Math.round(message.progress * 100) + "%");
          }
        },
      });

      const extractedText = (result.data.text || "").trim();
      if (!extractedText) {
        throw new Error("I couldn't read any text in that image. Try a clearer, well-lit photo.");
      }

      questionInput.value = extractedText;
      questionInput.focus();
      setStatus("I've added the text I could read. Check it, then click Ask Homework Helper.");
    } catch (error) {
      setStatus(error.message || "There was a problem reading that image.");
    }
  }

  imageUpload.addEventListener("change", async () => {
    const file = imageUpload.files && imageUpload.files[0];
    if (file) await readImage(file);
  });

  let activeScreenStream = null;

  function stopScreenSharing() {
    if (activeScreenStream) {
      activeScreenStream.getTracks().forEach((track) => track.stop());
      activeScreenStream = null;
    }
    screenButton.textContent = "Share screen";
  }

  screenButton.addEventListener("click", async () => {
    if (activeScreenStream) {
      stopScreenSharing();
      setStatus("Screen sharing has stopped.");
      return;
    }

    if (!navigator.mediaDevices || !navigator.mediaDevices.getDisplayMedia) {
      setStatus("Screen sharing isn't supported here. Upload a screenshot instead.");
      return;
    }

    let stream;
    try {
      setStatus("Choose the screen, tab or window you want to share.");
      stream = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: false });
      activeScreenStream = stream;
      screenButton.textContent = "Stop screen sharing";

      const video = document.createElement("video");
      video.srcObject = stream;
      video.muted = true;
      video.playsInline = true;
      await video.play();

      if (!video.videoWidth || !video.videoHeight) {
        throw new Error("The selected screen could not be captured. Please try again.");
      }

      const canvas = document.createElement("canvas");
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const context = canvas.getContext("2d");
      if (!context) throw new Error("Screen capture is unavailable in this browser.");

      context.drawImage(video, 0, 0, canvas.width, canvas.height);
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/png"));
      if (!blob) throw new Error("I couldn't capture the selected screen.");

      // Release the shared screen immediately after taking the single frame.
      stopScreenSharing();
      setStatus("Reading text from the screen image you selected.");
      await readImage(blob);
    } catch (error) {
      if (error.name === "NotAllowedError") {
        setStatus("Screen sharing was cancelled or permission wasn't granted.");
      } else {
        setStatus(error.message || "Screen sharing couldn't be completed.");
      }
    } finally {
      stopScreenSharing();
    }
  });

  // The browser ends sharing when the user presses its own Stop sharing control.
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden" && activeScreenStream) {
      // Keep the stream alive while the browser's picker/permission flow is active.
    }
  });
  window.addEventListener("beforeunload", stopScreenSharing);

  if ("serviceWorker" in navigator && window.location.protocol !== "file:") {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("/sw.js").catch(() => {
        // The app remains fully usable if offline caching is unavailable.
      });
    });
  }

  copyButton.addEventListener("click", async () => {
    const text = answerBox.textContent || "";
    try {
      if (!navigator.clipboard || !navigator.clipboard.writeText) {
        throw new Error("Clipboard access is unavailable.");
      }
      await navigator.clipboard.writeText(text);
      copyButton.textContent = "Copied!";
      window.setTimeout(() => { copyButton.textContent = "Copy answer"; }, 2000);
    } catch {
      setStatus("Copying isn't available here. Select the answer and copy it manually.");
    }
  });
})();
