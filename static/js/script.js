"use strict";

// =========================================================
// DOM Elements
// =========================================================

const chatBox = document.getElementById("chat-box");
const input = document.getElementById("user-input");
const sendButton = document.getElementById("send-btn");

// =========================================================
// Conversation History
// =========================================================

let conversation = [];

// =========================================================
// Current Time
// =========================================================

function currentTime() {

    const now = new Date();

    return now.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });

}

// =========================================================
// Auto Scroll
// =========================================================

function scrollBottom() {

    chatBox.scrollTo({
        top: chatBox.scrollHeight,
        behavior: "smooth"
    });

}

// =========================================================
// Escape HTML
// =========================================================

function escapeHTML(text) {

    if (!text) return "";

    const div = document.createElement("div");

    div.textContent = text;

    return div.innerHTML;

}

// =========================================================
// Save Message
// =========================================================

function saveMessage(role, message) {

    conversation.push({

        role: role,

        message: message,

        time: currentTime()

    });

}

// =========================================================
// Create Message Container
// =========================================================

function createMessage(role, content) {

    const message = document.createElement("div");

    message.className = `message ${role}`;

    const avatar = role === "user"
        ? "👤"
        : "🏦";

    const sender = role === "user"
        ? "You"
        : "SmartBank Assistant";

    message.innerHTML = `
        <div class="avatar">
            ${avatar}
        </div>

        <div class="bubble">

            <div class="sender">
                ${sender}
            </div>

            <div class="content">
                ${content}
            </div>

            <div class="time">
                ${currentTime()}
            </div>

        </div>
    `;

    return message;

}

// =========================================================
// Add User Message
// =========================================================

function addUserMessage(text) {

    saveMessage("user", text);

    const message = createMessage(
        "user",
        escapeHTML(text)
    );

    chatBox.appendChild(message);

    scrollBottom();

}

// =========================================================
// Add Bot Message
// =========================================================

function addBotMessage(html) {

    saveMessage("assistant", html);

    const message = createMessage(
        "bot",
        html
    );

    chatBox.appendChild(message);

    scrollBottom();

}

// =========================================================
// Clear Chat
// =========================================================

function clearChat() {

    chatBox.innerHTML = "";

    conversation = [];

}

// =========================================================
// Reset Chat (New Chat)
// =========================================================

function resetChat() {

    clearChat();
    showWelcome();
    input.value = "";
    input.focus();

}

// =========================================================
// Welcome Message
// =========================================================

function showWelcome() {

    addBotMessage(`

        👋 <strong>Welcome to SmartBank!</strong>

        <br><br>

        I can help you with:

        <ul>

            <li>🏦 Bank Accounts</li>

            <li>💳 Debit & Credit Cards</li>

            <li>💰 Loans</li>

            <li>🌍 International Transfers</li>

            <li>💻 Online Banking</li>

            <li>🔐 Fraud & Security</li>

        </ul>

        Ask me any banking question.

    `);

}

// =========================================================
// Typing Indicator
// =========================================================

function showTyping() {

    hideTyping();

    const typing = document.createElement("div");

    typing.id = "typing";

    typing.className = "message bot";

    typing.innerHTML = `

        <div class="avatar">
            🏦
        </div>

        <div class="bubble">

            <div class="sender">

                SmartBank Assistant

            </div>

            <div class="typing">

                <span></span>

                <span></span>

                <span></span>

            </div>

        </div>

    `;

    chatBox.appendChild(typing);

    scrollBottom();

}

// =========================================================
// Hide Typing
// =========================================================

function hideTyping() {

    const typing = document.getElementById("typing");

    if (typing) {

        typing.remove();

    }

}

// =========================================================
// Enable / Disable Input
// =========================================================

function setLoading(state) {

    sendButton.disabled = state;

    input.disabled = state;

    if (state) {

        sendButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';

    } else {

        sendButton.innerHTML = '<i class="fas fa-paper-plane"></i> Send';

    }

}

// =========================================================
// Enter Key
// =========================================================

input.addEventListener("keypress", function(event) {

    if (event.key === "Enter") {

        event.preventDefault();

        sendMessage();

    }

});

// =========================================================
// Button Click
// =========================================================

sendButton.addEventListener("click", sendMessage);

// =========================================================
// Quick Question (from sidebar)
// =========================================================

function quickQuestion(question) {

    input.value = question;

    input.focus();

    sendMessage();

}

// =========================================================
// Send Message
// =========================================================

async function sendMessage() {

    const question = input.value.trim();

    if (question === "") {
        return;
    }

    // Disable input during processing
    addUserMessage(question);

    input.value = "";

    input.style.height = "auto";

    input.focus();

    setLoading(true);

    showTyping();

    try {

        const response = await fetch("/ask", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });

        if (!response.ok) {

            let errorMessage = "Server Error";

            try {

                const errorData = await response.json();

                if (errorData.answer) {

                    errorMessage = errorData.answer;

                }

            } catch (e) {

                // Use default error message

            }

            throw new Error(errorMessage);

        }

        const result = await response.json();

        hideTyping();

        // Build the bot response
        const html = buildBotAnswer(result);

        addBotMessage(html);

    }

    catch (error) {

        console.error("Error:", error);

        hideTyping();

        addBotMessage(`

            ❌ <strong>Error</strong>

            <br><br>

            ${escapeHTML(error.message || "Unable to connect to the SmartBank server. Please try again.")}

        `);

    }

    finally {

        setLoading(false);

        input.focus();

    }

}

// =========================================================
// Build Complete Bot Answer
// =========================================================

function buildBotAnswer(result) {

    let html = "";

    // Main answer
    html += formatAnswer(result.answer);

    // Information card
    html += buildInformationCard(result);

    // Related questions
    html += buildRelatedQuestions(result.related_questions);

    return html;

}

// =========================================================
// Format Answer
// =========================================================

function formatAnswer(answer) {

    if (!answer) {

        return "<p>No answer available.</p>";

    }

    // Convert newlines to <br> and escape HTML
    return `<p>${escapeHTML(answer).replace(/\n/g, "<br>")}</p>`;

}

// =========================================================
// Information Card
// =========================================================

function buildInformationCard(result) {

    let similarity = 0;

    if (result.similarity !== undefined && result.similarity !== null) {

        similarity = (result.similarity * 100).toFixed(1);

    }

    let source = "FAQ";

    if (result.source === "gemini") {

        source = "🤖 Gemini AI";

    } else if (result.source === "fallback") {

        source = "📝 Fallback";

    } else if (result.source === "system") {

        source = "⚙️ System";

    } else {

        source = "📚 FAQ";

    }

    // Only show info card if we have useful information
    if (result.source === "system" || (similarity === 0 && !result.category && !result.matched_question)) {
        return "";
    }

    let html = `

        <div class="info-card">

            <h4>📋 Answer Information</h4>

    `;

    if (source) {

        html += `

            <div class="info-row">

                <span class="info-label">Source</span>

                <span class="info-value">${source}</span>

            </div>

        `;

    }

    if (similarity > 0) {

        const badgeClass = similarity >= 80 ? "badge-success" :
                          similarity >= 60 ? "badge-warning" :
                          "badge-danger";

        html += `

            <div class="info-row">

                <span class="info-label">Similarity</span>

                <span class="badge ${badgeClass}">${similarity}%</span>

            </div>

        `;

    }

    if (result.category && result.category !== "") {

        html += `

            <div class="info-row">

                <span class="info-label">Category</span>

                <span class="info-value">${escapeHTML(result.category)}</span>

            </div>

        `;

    }

    if (result.matched_question && result.matched_question !== "") {

        html += `

            <div class="info-row">

                <span class="info-label">Matched FAQ</span>

                <span class="info-value">${escapeHTML(result.matched_question)}</span>

            </div>

        `;

    }

    html += `

        </div>

    `;

    return html;

}

// =========================================================
// Build Related Questions
// =========================================================

function buildRelatedQuestions(list) {

    if (!list || list.length === 0) {

        return "";

    }

    let html = `

        <div class="related">

            <div class="related-title">💡 Related Questions</div>

    `;

    list.forEach(question => {

        // Escape single quotes for onclick
        const escapedQuestion = question.replace(/'/g, "\\'");

        html += `

            <div
                class="related-item"
                onclick="quickQuestion('${escapedQuestion}')">

                ${escapeHTML(question)}

            </div>

        `;

    });

    html += "</div>";

    return html;

}

// =========================================================
// Show Welcome on Load
// =========================================================

window.addEventListener("load", () => {

    showWelcome();

    input.focus();

    // Check server health (optional)
    checkHealth();

});

// =========================================================
// Auto Resize Input
// =========================================================

input.addEventListener("input", () => {

    input.style.height = "auto";

    input.style.height =

        Math.min(input.scrollHeight, 120) + "px";

});

// =========================================================
// Health Check
// =========================================================

async function checkHealth() {

    try {

        const response = await fetch("/health");

        if (response.ok) {

            const data = await response.json();

            console.log("✅ SmartBank Status:", data);

        }

    } catch (error) {

        console.warn("⚠️ Health check failed:", error.message);

    }

}

// =========================================================
// Keyboard Shortcuts
// =========================================================

document.addEventListener("keydown", function(event) {

    // Ctrl + N = New Chat
    if (event.ctrlKey && event.key === "n") {

        event.preventDefault();

        resetChat();

    }

    // Ctrl + Shift + R = Reset (reload FAQ)
    if (event.ctrlKey && event.shiftKey && event.key === "R") {

        event.preventDefault();

        reloadFAQ();

    }

});

// =========================================================
// Reload FAQ
// =========================================================

async function reloadFAQ() {

    try {

        const response = await fetch("/reload", {

            method: "POST"

        });

        const data = await response.json();

        if (data.status === "success") {

            addBotMessage(`

                ✅ <strong>FAQ Reloaded</strong>

                <br><br>

                The knowledge base has been updated successfully.

            `);

        } else {

            addBotMessage(`

                ⚠️ <strong>Reload Failed</strong>

                <br><br>

                ${escapeHTML(data.message || "Unable to reload FAQ.")}

            `);

        }

    }

    catch (error) {

        console.error(error);

        addBotMessage(`

            ❌ <strong>Error</strong>

            <br><br>

            Unable to reload the FAQ database.

        `);

    }

}