/**
 * Voyager — AI Travel Desk (client-side logic)
 *
 * Talks to the FastAPI backend at /api/v1/agent/chat and /api/v1/sessions,
 * persists the current session id in localStorage so a page refresh keeps
 * the conversation's memory intact, and renders replies + tool-call badges
 * in the boarding-pass styled chat log.
 */

(() => {
  "use strict";

  const SESSION_STORAGE_KEY = "travel_agent_session_id";

  const chatLog = document.getElementById("chatLog");
  const composerForm = document.getElementById("composerForm");
  const messageInput = document.getElementById("messageInput");
  const sendBtn = document.getElementById("sendBtn");
  const typingIndicator = document.getElementById("typingIndicator");
  const sessionIdLabel = document.getElementById("sessionIdLabel");
  const newSessionBtn = document.getElementById("newSessionBtn");
  const configBanner = document.getElementById("configBanner");

  let sessionId = window.localStorage.getItem(SESSION_STORAGE_KEY) || null;
  let isSending = false;

  updateSessionLabel();
  checkHealth();

  composerForm.addEventListener("submit", onSubmit);
  newSessionBtn.addEventListener("click", onNewSession);
  messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      composerForm.requestSubmit();
    }
  });

  async function checkHealth() {
    try {
      const response = await fetch("/health");
      if (!response.ok) return;
      const data = await response.json();
      configBanner.hidden = Boolean(data.openai_configured);
    } catch (err) {
      console.warn("Health check failed:", err);
    }
  }

  async function onSubmit(event) {
    event.preventDefault();
    if (isSending) return;

    const message = messageInput.value.trim();
    if (!message) return;

    appendMessage("user", message);
    messageInput.value = "";
    setSending(true);

    try {
      const response = await fetch("/api/v1/agent/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, session_id: sessionId }),
      });

      const payload = await response.json().catch(() => null);

      if (!response.ok) {
        const detail = payload && payload.detail ? payload.detail : `Request failed (${response.status}).`;
        appendMessage("error", detail);
        return;
      }

      sessionId = payload.session_id;
      window.localStorage.setItem(SESSION_STORAGE_KEY, sessionId);
      updateSessionLabel();

      appendMessage("assistant", payload.reply, payload.tool_calls || []);
    } catch (err) {
      console.error(err);
      appendMessage("error", "Could not reach the server. Is the FastAPI app running?");
    } finally {
      setSending(false);
    }
  }

  function onNewSession() {
    sessionId = null;
    window.localStorage.removeItem(SESSION_STORAGE_KEY);
    updateSessionLabel();
    chatLog.innerHTML = "";
    appendMessage(
      "assistant",
      "New trip started. Where are we headed this time?"
    );
    messageInput.focus();
  }

  function setSending(sending) {
    isSending = sending;
    sendBtn.disabled = sending;
    typingIndicator.hidden = !sending;
    if (sending) {
      chatLog.scrollTop = chatLog.scrollHeight;
    }
  }

  function updateSessionLabel() {
    sessionIdLabel.textContent = sessionId ? sessionId.slice(0, 8).toUpperCase() : "NEW";
  }

  function appendMessage(role, text, toolCalls) {
    const wrapper = document.createElement("div");
    wrapper.className = `stamp-message ${role}`;

    const roleLabel = document.createElement("div");
    roleLabel.className = "stamp-role";
    roleLabel.textContent = role === "user" ? "YOU" : role === "error" ? "SYSTEM" : "VOYAGER";
    wrapper.appendChild(roleLabel);

    const body = document.createElement("div");
    body.className = "stamp-body";
    body.textContent = text;
    wrapper.appendChild(body);

    if (toolCalls && toolCalls.length) {
      const tagRow = document.createElement("div");
      tagRow.className = "tool-tags";
      const seen = new Set();
      for (const call of toolCalls) {
        if (seen.has(call.tool_name)) continue;
        seen.add(call.tool_name);
        const tag = document.createElement("span");
        tag.className = "tool-tag";
        tag.textContent = formatToolName(call.tool_name);
        tagRow.appendChild(tag);
      }
      wrapper.appendChild(tagRow);
    }

    chatLog.appendChild(wrapper);
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  function formatToolName(name) {
    return name.replace(/_/g, " ");
  }
})();
