console.log("Chat Loaded");

let currentSessionId = null;
let isSending = false;

const messages = document.getElementById("messages");
const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");
const uploadBtn = document.getElementById("uploadBtn");
const uploadSection = document.getElementById("uploadSection");
const suggestionsBar = document.getElementById("suggestions");
const messageInput = document.getElementById("message");
const sendBtn = document.getElementById("sendBtn");
const chatForm = document.getElementById("chatForm");
const welcomeTitle = document.getElementById("welcomeTitle");

const JD_SUGGESTIONS = [
    "💰 Salary",
    "📋 Responsibilities",
    "🧠 Required Skills",
    "📍 Location",
    "🎁 Benefits",
    "✅ Apply Now",
];

function renderSuggestions(chips) {
    if (!chips || chips.length === 0) {
        suggestionsBar.innerHTML = "";
        suggestionsBar.style.display = "none";
        return;
    }
    suggestionsBar.style.display = "flex";
    suggestionsBar.innerHTML = chips
        .map((c) => `<button type="button" class="chip">${c}</button>`)
        .join("");

    suggestionsBar.querySelectorAll(".chip").forEach((btn) => {
        btn.addEventListener("click", () => {
            const label = btn.innerText.trim();

            if (label.includes("Upload my resume")) {
                uploadSection.style.display = "block";
                fileInput.click();
                return;
            }

            const text = label.replace(/^[^\w]+/, "").trim();
            messageInput.value = text.toLowerCase() === "apply now" ? "Apply" : text;
            sendChatMessage();
        });
    });
}

function suggestionsForBotMessage(text, showUpload) {
    if (showUpload) return ["📎 Upload my resume"];
    if (!text) return [];

    const lower = text.toLowerCase();

    if (/question\s+\d+\s+of\s+\d+/i.test(text)) return [];

    if (
        lower.includes("application has been submitted") ||
        lower.includes("application is now complete") ||
        lower.includes("not qualified") ||
        lower.includes("already applied")
    ) return [];

    return JD_SUGGESTIONS;
}

function appendUserMessage(text) {
    messages.innerHTML += `<div class="user-msg">${escapeHtml(text)}</div>`;
    scrollBottom();
}

function appendBotMessage(text) {
    messages.innerHTML += `<div class="bot-msg">${text.replace(/\n/g, "<br>")}</div>`;
    scrollBottom();
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.innerText = str;
    return div.innerHTML;
}

function showTypingIndicator() {
    const el = document.createElement("div");
    el.className = "bot-msg typing-indicator";
    el.id = "typingIndicator";
    el.innerHTML = `<span></span><span></span><span></span>`;
    messages.appendChild(el);
    scrollBottom();
}

function hideTypingIndicator() {
    const el = document.getElementById("typingIndicator");
    if (el) el.remove();
}

function setSending(state) {
    isSending = state;
    sendBtn.disabled = state;
    messageInput.disabled = state;
}

async function sendChatMessage() {
    if (isSending) return;

    const message = messageInput.value.trim();
    if (message === "") return;

    appendUserMessage(message);
    messageInput.value = "";
    renderSuggestions([]);
    setSending(true);
    showTypingIndicator();

    try {
        const response = await fetch("/candidate/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message }),
        });
        const data = await response.json();

        hideTypingIndicator();
        appendBotMessage(data.answer);

        uploadSection.style.display = data.show_upload ? "block" : "none";
        renderSuggestions(suggestionsForBotMessage(data.answer, data.show_upload));
    } catch (error) {
        console.log(error);
        hideTypingIndicator();
        appendBotMessage("Something went wrong. Please try again.");
    } finally {
        setSending(false);
        messageInput.focus();
    }
}

function scrollBottom() {
    messages.scrollTo({ top: messages.scrollHeight, behavior: "smooth" });
}

fileInput.addEventListener("change", () => {
    fileName.innerText = fileInput.files.length > 0 ? fileInput.files[0].name : "";
});

uploadBtn.addEventListener("click", async () => {
    if (fileInput.files.length === 0) {
        alert("Please choose a resume.");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    uploadBtn.disabled = true;
    uploadBtn.innerText = "Uploading...";
    showTypingIndicator();

    try {
        const response = await fetch("/upload-resume", {
            method: "POST",
            body: formData,
        });
        const result = await response.json();

        hideTypingIndicator();
        appendBotMessage(result.message);
        uploadSection.style.display = result.show_upload ? "block" : "none";
        fileInput.value = "";
        fileName.innerText = "";

        renderSuggestions(suggestionsForBotMessage(result.message, result.show_upload));
    } catch (error) {
        console.log(error);
        hideTypingIndicator();
        alert("Upload Failed. Please try again.");
    } finally {
        uploadBtn.disabled = false;
        uploadBtn.innerText = "Upload";
    }
});

window.addEventListener("DOMContentLoaded", async () => {
    try {
        const response = await fetch("/chat/greeting");
        const data = await response.json();

        if (data.session_id) currentSessionId = data.session_id;

        if (data.history && data.history.length > 0) {
            for (const msg of data.history) {
                if (msg.role === "user") appendUserMessage(msg.content);
                else appendBotMessage(msg.content);
            }
            const lastBot = [...data.history].reverse().find((m) => m.role === "bot");
            renderSuggestions(suggestionsForBotMessage(lastBot ? lastBot.content : "", data.show_upload));
        } else if (data.message) {
            appendBotMessage(data.message);
            renderSuggestions(suggestionsForBotMessage(data.message, data.show_upload));
        }

        if (data.message) {
            const titleMatch = data.message.match(/applying for \*\*(.*?)\*\*/);
            if (titleMatch && welcomeTitle) {
                welcomeTitle.innerText = `Applying for ${titleMatch[1]}`;
            }
        }

        if (data.show_upload) uploadSection.style.display = "block";
    } catch (error) {
        console.log("Greeting error:", error);
    }
});

chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    sendChatMessage();
});


// Select the logout button
const logoutBtn = document.querySelector('.logout-btn');

// Add a click event to trigger the redirect
if (logoutBtn) {
    logoutBtn.addEventListener('click', () => {
        // If you need to clear a session on the backend first, you can do a fetch call here:
        // await fetch('/logout', { method: 'POST' });

        // Redirect to your login page
        window.location.href = '/login'; // Update this to match your actual login route (e.g., 'login.html')
    });
}