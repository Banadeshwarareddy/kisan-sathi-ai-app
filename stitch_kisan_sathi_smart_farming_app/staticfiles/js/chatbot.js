const CHAT_API_URL = "/api/v1/chatbot/message/";
const STATUS_API_URL = "/api/v1/chatbot/status/";

class KisanChatbot {
    constructor() {
        this.input = document.getElementById("chat-input");
        this.sendBtn = document.getElementById("send-btn");
        this.messagesBox = document.getElementById("chat-messages");
        this.typingEl = document.getElementById("typing-indicator");

        this.sessionId = sessionStorage.getItem("chat_sid") || this.newSessionId();
        this.isWaiting = false;

        this.bindEvents();
        this.showWelcome();
        this.checkAIStatus();
    }

    async checkAIStatus() {
        try {
            const res = await fetch(STATUS_API_URL, {
                headers: {
                    Authorization: "Bearer " + (localStorage.getItem("access_token") || ""),
                },
            });
            const data = await res.json();
            const indicator = document.getElementById("ai-status-badge");
            if (indicator) {
                indicator.textContent = data.status === "online" ? "🟢 AI Online" : "🟡 Basic Mode";
                indicator.title = data.message || "";
            }
        } catch (err) {
            const indicator = document.getElementById("ai-status-badge");
            if (indicator) {
                indicator.textContent = "Status Unknown";
                indicator.title = "Status check skipped";
            }
        }
    }

    newSessionId() {
        const sid = "sid_" + Date.now();
        sessionStorage.setItem("chat_sid", sid);
        return sid;
    }

    bindEvents() {
        this.sendBtn?.addEventListener("click", () => this.send());
        this.input?.addEventListener("keydown", (e) => {
            if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                this.send();
            }
        });
        document.querySelectorAll(".suggestion-chip").forEach((chip) => {
            chip.addEventListener("click", () => {
                this.input.value = chip.dataset.message || chip.textContent;
                this.send();
            });
        });
    }

    showWelcome() {
        this.addBubble(
            "assistant",
            "🌾 Namaskar! I am Kisan Sathi AI. Ask me anything about farming - crops, soil, diseases, weather, or government schemes!"
        );
    }

    async send() {
        const message = this.input?.value.trim();
        if (!message || this.isWaiting) return;

        this.addBubble("user", message);
        this.input.value = "";
        this.isWaiting = true;
        if (this.sendBtn) this.sendBtn.disabled = true;
        this.showTyping();

        try {
            const response = await fetch(CHAT_API_URL, {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": this.getCSRF(),
                    Authorization: "Bearer " + (localStorage.getItem("access_token") || ""),
                },
                body: JSON.stringify({
                    message: message,
                    session_id: this.sessionId,
                }),
            });
            let data = {};
            try {
                data = await response.json();
            } catch (parseError) {
                data = { error: "Unexpected server response. Please refresh and try again." };
            }
            this.hideTyping();

            if (response.ok) {
                this.addBubble("assistant", data.response);
            } else {
                this.addBubble("assistant", "❌ " + (data.error || "Something went wrong."));
            }
        } catch (err) {
            this.hideTyping();
            this.addBubble("assistant", "🌾 Connection error. Please try again.");
        } finally {
            this.isWaiting = false;
            if (this.sendBtn) this.sendBtn.disabled = false;
        }
    }

    addBubble(role, text) {
        const isUser = role === "user";
        const wrapper = document.createElement("div");
        wrapper.className = `flex gap-3 ${isUser ? "justify-end" : ""}`;

        const avatar = document.createElement("div");
        avatar.className = `w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${isUser ? "bg-green-600 order-2" : "bg-purple-600"}`;
        avatar.innerHTML = `<span class="material-symbols-outlined text-white">${isUser ? "person" : "smart_toy"}</span>`;

        const bubble = document.createElement("div");
        bubble.className = `${isUser ? "bg-purple-600 text-white" : "bg-white"} p-4 rounded-lg shadow max-w-md`;
        bubble.innerHTML = `<p>${this.format(text)}</p>`;

        wrapper.appendChild(avatar);
        wrapper.appendChild(bubble);
        this.messagesBox?.appendChild(wrapper);
        this.messagesBox?.scrollTo({ top: this.messagesBox.scrollHeight, behavior: "smooth" });
    }

    format(text) {
        return text
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/\n/g, "<br>")
            .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
    }

    showTyping() {
        if (this.typingEl) {
            this.typingEl.classList.remove("hidden");
        }
        this.messagesBox?.scrollTo({ top: this.messagesBox.scrollHeight, behavior: "smooth" });
    }

    hideTyping() {
        if (this.typingEl) this.typingEl.classList.add("hidden");
    }

    getCSRF() {
        return (
            document.querySelector("[name=csrfmiddlewaretoken]")?.value ||
            document.cookie.match(/csrftoken=([^;]+)/)?.[1] ||
            ""
        );
    }
}

document.addEventListener("DOMContentLoaded", () => {
    window.chat = new KisanChatbot();
});
