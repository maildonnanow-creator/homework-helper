
const questionForm = document.getElementById("question-form");
const questionInput = document.getElementById("question");
const askButton = document.getElementById("ask-button");
const statusBox = document.getElementById("status");
const answerPanel = document.getElementById("answer-panel");
const answerBox = document.getElementById("answer");
const imageUpload = document.getElementById("image-upload");
const screenButton = document.getElementById("screen-button");
const copyButton = document.getElementById("copy-button");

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
    return;
  }

  askButton.disabled = true;
  askButton.textContent = "Thinking...";
  answerPanel.hidden = true;
  setStatus("Homework Helper is preparing your answer. Please wait.");

  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ question })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Something went wrong. Please try again.");
    }

    showAnswer(data.answer);
    setStatus("Your answer is ready!");
  } catch (error) {
    setStatus(error.message || "We couldn't connect. Please try again.");
  } finally {
    askButton.disabled = false;
    askButton.innerHTML = 'Ask Homework Helper <span>→</span>';
  }
});

async function readImage(file) {
  if (!file || !file.type.startsWith("image/")) {
    setStatus("Please choose an image file.");
    return;
  }

  setStatus("Reading your homework image. This may take a moment.");

  try {
    if (!window.Tesseract) {
      throw new Error("The image-reading tool could not load. Please try again.");
    }

    const result = await Tesseract.recognize(file, "eng", {
      logger: (message) => {
        if (message.status === "recognizing text") {
          setStatus(
            "Reading image: " + Math.round(message.progress * 100) + "%"
          );
        }
      }
    });

    const extractedText = result.data.text.trim();

    if (!extractedText) {
      throw new Error("I couldn't read any text in that image. Try a clearer photo.");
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
  if (file) {
    await readImage(file);
  }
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
    setStatus("Screen sharing isn't supported in this browser. Please upload a screenshot instead.");
    return;
  }

  try {
    setStatus("Choose the screen or window you want to share.");

    const stream = await navigator.mediaDevices.getDisplayMedia({
      video: true,
      audio: false
    });

    activeScreenStream = stream;
    screenButton.textContent = "Stop screen sharing";

    const video = document.createElement("video");
    video.srcObject = stream;
    video.muted = true;

    await video.play();

    const capture = document.createElement("canvas");
    capture.width = video.videoWidth;
    capture.height = video.videoHeight;

    const context = capture.getContext("2d");
    context.drawImage(video, 0, 0, capture.width, capture.height);

    const imageBlob = await new Promise((resolve) => {
      capture.toBlob(resolve, "image/png");
    });

    if (!imageBlob) {
      throw new Error("I couldn't capture the selected screen.");
    }

    setStatus("Reading the text on your selected screen.");

    await readImage(imageBlob);

    stopScreenSharing();
  } catch (error) {
    stopScreenSharing();

    if (error.name === "NotAllowedError") {
      setStatus("Screen sharing was cancelled or permission wasn't granted.");
    } else {
      setStatus(error.message || "Screen sharing couldn't be completed.");
    }
  }
});

copyButton.addEventListener("click", async () => {
  const text = answerBox.textContent;

  try {
    await navigator.clipboard.writeText(text);
    copyButton.textContent = "Copied!";
    setTimeout(() => {
      copyButton.textContent = "Copy answer";
    }, 2000);
  } catch {
    setStatus("Copying wasn't available. You can select the answer and copy it manually.");
  }
});

window.addEventListener("beforeunload", stopScreenSharing);
