const API_BASE = window.location.origin;

const elements = {
  sidebar: document.getElementById("sidebar"),
  backdrop: document.getElementById("sidebarBackdrop"),
  openSidebar: document.getElementById("openSidebar"),
  closeSidebar: document.getElementById("closeSidebar"),
  newChat: document.getElementById("newChat"),
  clearChat: document.getElementById("clearChat"),
  welcome: document.getElementById("welcomeScreen"),
  messages: document.getElementById("messages"),
  chatScroll: document.getElementById("chatScroll"),
  input: document.getElementById("questionInput"),
  send: document.getElementById("sendButton"),
  attach: document.getElementById("attachButton"),
  uploadPanel: document.getElementById("uploadPanel"),
  closeUpload: document.getElementById("closeUpload"),
  pdfInput: document.getElementById("pdfInput"),
  browseLabel: document.getElementById("browseLabel"),
  uploadTitle: document.getElementById("uploadTitle"),
  uploadDescription: document.getElementById("uploadDescription"),
  documentName: document.getElementById("documentName"),
  documentStatus: document.getElementById("documentStatus"),
  documentDot: document.getElementById("documentDot"),
  typing: document.getElementById("typingIndicator"),
  toast: document.getElementById("toast"),
  history: document.getElementById("historyList")
};

let topicId = localStorage.getItem("studyai_topic_id") || null;
let uploadedFilename = localStorage.getItem("studyai_filename") || null;
let isBusy = false;
let toastTimeout;

function showToast(message) {
  elements.toast.textContent = message;
  elements.toast.classList.add("show");
  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => {
    elements.toast.classList.remove("show");
  }, 2800);
}

function setBusy(busy) {
  isBusy = busy;
  elements.send.disabled = busy || !elements.input.value.trim();
  elements.input.disabled = busy;
  elements.attach.disabled = busy;
  elements.typing.classList.toggle("hidden", !busy);
  if (busy) scrollToBottom();
}

function scrollToBottom() {
  requestAnimationFrame(() => {
    elements.chatScroll.scrollTop = elements.chatScroll.scrollHeight;
  });
}

function updateDocumentStatus(filename) {
  if (filename) {
    elements.documentName.textContent = filename;
    elements.documentStatus.textContent = "Chapter ready to study";
    elements.documentDot.classList.add("active");
  } else {
    elements.documentName.textContent = "No document yet";
    elements.documentStatus.textContent = "Upload a chapter to begin";
    elements.documentDot.classList.remove("active");
  }
}

function addMessage(role, content, isError = false) {
  elements.welcome.classList.add("hidden");

  const message = document.createElement("div");
  message.className = `message ${role}${isError ? " message-error" : ""}`;

  if (role === "user") {
    const bubble = document.createElement("div");
    bubble.className = "message-body";
    bubble.textContent = content;
    message.appendChild(bubble);
  } else {
    const avatar = document.createElement("div");
    avatar.className = "assistant-avatar";
    avatar.textContent = "✦";

    const body = document.createElement("div");
    body.className = "message-body";

    const heading = document.createElement("div");
    heading.className = "message-heading";
    heading.textContent = isError ? "Something went wrong" : "StudyAI";

    const text = document.createElement("div");
    text.className = "message-text";
    text.textContent = content;

    body.append(heading, text);
    message.append(avatar, body);
  }

  elements.messages.appendChild(message);
  scrollToBottom();
}

function clearMessages() {
  elements.messages.innerHTML = "";
  elements.welcome.classList.remove("hidden");
  elements.input.value = "";
  resizeInput();
  updateSendButton();
}

function updateSendButton() {
  elements.send.disabled = isBusy || !elements.input.value.trim();
}

function resizeInput() {
  elements.input.style.height = "auto";
  elements.input.style.height = Math.min(elements.input.scrollHeight, 150) + "px";
}

function toggleUploadPanel(show) {
  elements.uploadPanel.classList.toggle("hidden", !show);
}

function openSidebar() {
  elements.sidebar.classList.add("open");
  elements.backdrop.classList.add("show");
}

function closeSidebar() {
  elements.sidebar.classList.remove("open");
  elements.backdrop.classList.remove("show");
}

function saveHistory(question) {
  let history = JSON.parse(localStorage.getItem("studyai_history") || "[]");
  history.unshift({
    title: question.slice(0, 42) + (question.length > 42 ? "…" : ""),
    time: Date.now()
  });
  history = history.slice(0, 8);
  localStorage.setItem("studyai_history", JSON.stringify(history));
  renderHistory();
}

function renderHistory() {
  const history = JSON.parse(localStorage.getItem("studyai_history") || "[]");
  elements.history.innerHTML = "";

  if (!history.length) {
    const empty = document.createElement("p");
    empty.className = "empty-history";
    empty.textContent = "Your conversations will appear here.";
    elements.history.appendChild(empty);
    return;
  }

  history.forEach(item => {
    const row = document.createElement("div");
    row.className = "history-item";
    row.textContent = item.title;
    row.title = item.title;
    row.addEventListener("click", () => {
      clearMessages();
      closeSidebar();
      showToast("Start a new conversation with your uploaded chapter.");
    });
    elements.history.appendChild(row);
  });
}

async function uploadPDF(file) {
  if (!file) return;

  if (!file.name.toLowerCase().endsWith(".pdf")) {
    showToast("Please select a PDF file.");
    return;
  }

  if (file.size > 10 * 1024 * 1024) {
    showToast("The PDF must be smaller than 10 MB.");
    return;
  }

  if (file.size === 0) {
    showToast("The selected file is empty.");
    return;
  }

  elements.uploadTitle.textContent = "Uploading and processing...";
  elements.uploadDescription.textContent = "Extracting text and creating embeddings";
  elements.browseLabel.textContent = "Please wait";
  elements.browseLabel.style.pointerEvents = "none";
  elements.pdfInput.disabled = true;
  elements.attach.disabled = true;

  const formData = new FormData();
  formData.append("file", file);

  try {
    const response = await fetch(`${API_BASE}/upload`, {
      method: "POST",
      body: formData
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to process this PDF.");
    }

    if (!data.topic_id) {
      throw new Error("Upload succeeded, but the server did not return a topic ID.");
    }

    topicId = data.topic_id;
    uploadedFilename = file.name;

    localStorage.setItem("studyai_topic_id", topicId);
    localStorage.setItem("studyai_filename", uploadedFilename);

    updateDocumentStatus(uploadedFilename);
    elements.uploadTitle.textContent = "Your chapter is ready!";
    elements.uploadDescription.textContent = `${uploadedFilename} is ready for questions.`;
    elements.browseLabel.textContent = "Upload another";
    elements.browseLabel.style.pointerEvents = "auto";

    showToast("PDF uploaded successfully!");
    clearMessages();
    addMessage("assistant", `I've processed "${uploadedFilename}" and I'm ready to help you study. Ask me anything about this chapter.`);
  } catch (error) {
    showToast(error.message || "Upload failed. Please try again.");
    elements.uploadTitle.textContent = "Upload your chapter";
    elements.uploadDescription.textContent = error.message || "Choose a text-based PDF · Max 10 MB";
    elements.browseLabel.textContent = "Try again";
    elements.browseLabel.style.pointerEvents = "auto";
  } finally {
    elements.pdfInput.disabled = false;
    elements.attach.disabled = false;
    elements.pdfInput.value = "";
  }
}

async function sendMessage() {
  const question = elements.input.value.trim();

  if (!question || isBusy) return;

  if (!topicId) {
    showToast("Upload a PDF chapter before asking questions.");
    toggleUploadPanel(true);
    return;
  }

  addMessage("user", question);
  elements.input.value = "";
  resizeInput();
  updateSendButton();
  setBusy(true);

  try {
    const response = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        topic_id: topicId,
        question: question
      })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to get an answer.");
    }

    if (typeof data.answer !== "string") {
      throw new Error("The server returned an unexpected response.");
    }

    addMessage("assistant", data.answer);
    saveHistory(question);
  } catch (error) {
    addMessage("assistant", error.message || "Something went wrong. Please try again.", true);
  } finally {
    setBusy(false);
    updateSendButton();
    elements.input.focus();
  }
}

// Event listeners
elements.send.addEventListener("click", sendMessage);

elements.input.addEventListener("input", () => {
  resizeInput();
  updateSendButton();
});

elements.input.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }
});

elements.attach.addEventListener("click", () => {
  toggleUploadPanel(elements.uploadPanel.classList.contains("hidden"));
});

elements.closeUpload.addEventListener("click", () => toggleUploadPanel(false));

elements.pdfInput.addEventListener("change", event => {
  uploadPDF(event.target.files[0]);
});

elements.newChat.addEventListener("click", () => {
  clearMessages();
  closeSidebar();
  elements.input.focus();
});

elements.clearChat.addEventListener("click", () => {
  clearMessages();
  showToast("Conversation cleared.");
});

elements.openSidebar.addEventListener("click", openSidebar);
elements.closeSidebar.addEventListener("click", closeSidebar);
elements.backdrop.addEventListener("click", closeSidebar);

document.querySelectorAll(".suggestion-card").forEach(button => {
  button.addEventListener("click", () => {
    elements.input.value = button.dataset.question;
    resizeInput();
    updateSendButton();
    elements.input.focus();
  });
});

document.addEventListener("keydown", event => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    clearMessages();
    elements.input.focus();
  }
  if (event.key === "Escape") closeSidebar();
});

// Restore the previously uploaded document on page refresh.
updateDocumentStatus(uploadedFilename);
renderHistory();
updateSendButton();
