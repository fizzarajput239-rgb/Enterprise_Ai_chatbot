(() => {
  const messagesEl = document.getElementById("messages");
  const form = document.getElementById("chat-form");
  const input = document.getElementById("user-input");
  const sendBtn = document.getElementById("send-btn");
  const errorEl = document.getElementById("error-banner");
  const suggestionsEl = document.getElementById("suggestions");
  const clearBtn = document.getElementById("clear-btn");
  const GREETING = "Hello! 👋 I'm your customer support assistant. How can I help you today?";

  // Conversation memory: kept in the browser and sent with every request.
  let history = [];
  let busy = false;

  function addMessage(role, text) {
    const wrap = document.createElement("div");
    wrap.className = "msg " + (role === "user" ? "user" : "bot");
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text; // textContent prevents HTML injection
    wrap.appendChild(bubble);
    messagesEl.appendChild(wrap);
    scrollDown();
    return wrap;
  }

  function showTyping() {
    const wrap = document.createElement("div");
    wrap.className = "msg bot typing";
    wrap.innerHTML = '<div class="bubble"><span></span><span></span><span></span></div>';
    messagesEl.appendChild(wrap);
    scrollDown();
    return wrap;
  }

  function scrollDown() { messagesEl.scrollTop = messagesEl.scrollHeight; }
  function showError(msg) { errorEl.textContent = msg; errorEl.hidden = false; }
  function hideError() { errorEl.hidden = true; }

  function autoGrow() {
    input.style.height = "auto";
    input.style.height = Math.min(input.scrollHeight, 120) + "px";
  }

  async function sendMessage(text) {
    text = text.trim();
    if (busy) return;
    if (!text) { showError("Please type a message before sending."); return; }
    hideError();
    busy = true; sendBtn.disabled = true;
    suggestionsEl.hidden = true;

    addMessage("user", text);
    input.value = ""; autoGrow();
    const typing = showTyping();

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, history }),
      });
      let data = {};
      try { data = await res.json(); } catch (_) { /* non-JSON response */ }
      typing.remove();

      if (!res.ok || !data.reply) {
        showError(data.error || "Something went wrong. Please try again.");
      } else {
        addMessage("bot", data.reply);
        history.push({ role: "user", content: text }, { role: "assistant", content: data.reply });
        history = history.slice(-20);
      }
    } catch (_) {
      typing.remove();
      showError("Network error. Please check your connection and try again.");
    } finally {
      busy = false; sendBtn.disabled = false; input.focus();
    }
  }

  form.addEventListener("submit", (e) => { e.preventDefault(); sendMessage(input.value); });
  input.addEventListener("input", autoGrow);
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(input.value); }
  });
  suggestionsEl.addEventListener("click", (e) => {
    if (e.target.classList.contains("chip")) sendMessage(e.target.textContent);
  });
  clearBtn.addEventListener("click", () => {
    history = []; messagesEl.innerHTML = ""; hideError();
    addMessage("bot", GREETING); suggestionsEl.hidden = false; input.focus();
  });
})();
